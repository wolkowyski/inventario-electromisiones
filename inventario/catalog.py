"""The products of a run: saving them, picking them up again and comparing them with the previous ones.

A catalogue is a dictionary {id: {"url", "nombre", "codigo"}}, which is also how it is saved.
"""

import json
import os
import time
import unicodedata
from dataclasses import dataclass, field

from inventario.parsing import host_of, product

PROGRESS_FILE = "progreso_inventario.json"
PREVIOUS_FILE = "inventario_anterior.json"


def fold(text):
    """Without accents or capitals, to sort and search: "Árbol" goes with the A and is found by typing "arbol"."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).lower()


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(data, path):
    # Written aside and swapped in: a power cut leaves the old file or the new one, never half
    aside = path + ".tmp"
    with open(aside, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    for tries_left in range(20, -1, -1):
        try:
            return os.replace(aside, path)
        except PermissionError:  # in Windows, an antivirus or OneDrive may be reading it for a moment
            if not tries_left:
                raise
            time.sleep(0.1)


def of_store(products, url):
    """Only what belongs to that store: a folder may have files from another one, or something else altogether."""
    whole = {pid: p for pid, p in products.items() if isinstance(p, dict) and p.keys() >= {"url", "nombre", "codigo"}}
    return {pid: p for pid, p in whole.items() if host_of(p["url"]) == host_of(url)}


def merge(products, new):
    """Adds what is new and fills in what was missing, without touching what is already known."""
    for pid, found in new.items():
        known = products.setdefault(pid, product(found["url"]))
        for key in ("nombre", "codigo"):
            known[key] = known[key] or found.get(key, "")


@dataclass
class Previous:
    """The last complete inventory of a folder."""

    products: dict
    date: float

    @classmethod
    def load(cls, folder, url):
        path = os.path.join(folder, PREVIOUS_FILE)
        products = of_store(load(path), url)
        return cls(products, os.path.getmtime(path) if products else 0.0)


@dataclass
class Progress:
    """What an unfinished run left: its products and which pages of each listing it had read."""

    folder: str
    products: dict = field(default_factory=dict)
    pages: dict = field(default_factory=dict)  # {listing: [how many it has, [the ones read]]}
    date: float = 0.0
    _saved: float = 0.0

    @property
    def path(self):
        return os.path.join(self.folder, PROGRESS_FILE)

    @classmethod
    def load(cls, folder, url):
        progress = cls(folder)
        data = load(progress.path)
        if "products" not in data:  # up to v1.1.0 the file held only the products
            data = {"products": {} if _finished(folder) else data, "pages": {}}
        progress.products = of_store(data["products"], url)
        if progress.products:
            progress.pages, progress.date = data.get("pages", {}), os.path.getmtime(progress.path)
        return progress

    def save(self, every=0):
        """`every`: at most once in that many seconds."""
        if time.monotonic() - self._saved >= every:
            save({"products": self.products, "pages": self.pages}, self.path)
            self._saved = time.monotonic()

    def delete(self):
        if os.path.exists(self.path):
            os.remove(self.path)


def _finished(folder):
    """Up to v1.1.0 the progress stayed there after finishing. If the inventory is newer, it has nothing to pick up."""
    try:
        previous, progress = (os.path.getmtime(os.path.join(folder, f)) for f in (PREVIOUS_FILE, PROGRESS_FILE))
    except OSError:
        return False
    return previous >= progress


@dataclass
class Change:
    kind: str  # "alta", "baja" or "modificado", as they go to the file
    before: dict | None
    after: dict | None

    @property
    def product(self):
        return self.after or self.before


KINDS = ("alta", "baja", "modificado")


def compare(before, after, complete=True):
    """What changed, sorted by type and name. If the run was not complete, what is missing does not count as removed."""
    changes = []
    for pid, new in after.items():
        old = before.get(pid)
        if old is None:
            changes.append(Change("alta", None, new))
        elif (old["codigo"], old["nombre"]) != (new["codigo"], new["nombre"]):
            changes.append(Change("modificado", old, new))
    if complete:
        changes += [Change("baja", old, None) for pid, old in before.items() if pid not in after]
    return sorted(changes, key=lambda c: (KINDS.index(c.kind), fold(c.product["nombre"])))
