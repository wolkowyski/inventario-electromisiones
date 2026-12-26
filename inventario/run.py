"""A whole run: categories, listings, product pages and files.

The window and the console use this same code. It tells how it is going with tuples in `events`, which is anything
with a put() method:

    ("stage", index)                          one of STAGES starts
    ("stage_done", index, text)               and this is what it got
    ("progress", done, total, products, errors, new products)      in the last stage, the ones of the page of the PDF
    ("log", level, text)                      level: info, ok, warn or err
    ("done", Result)  ("cancelled", products saved)  ("error", text)      how it ended
"""

import os
import queue
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from inventario import catalog, export, parsing
from inventario.export import number, plural
from inventario.store import Cancelled, Store, StoreDown

STAGES = ("Categorías", "Listados", "Fichas", "Archivos")
TAKES = (0.03, 0.75, 0.14, 0.08)  # which part of a run each stage usually is
MAX_PAGES = 150  # only for listings that do not say how many pages they have
SAVE_EVERY = 5  # seconds


@dataclass
class Result:
    products: list  # sorted from A to Z
    changes: list
    compared: bool  # there was a previous inventory
    complete: bool  # every page could be read
    errors: list
    folder: str
    seconds: float


class Problem(Exception):
    """Something the person can solve. Its text is shown as is."""


def in_parallel(work, items, workers, stop, on_result):
    """Runs work(item) in several threads. on_result(item, result) runs in this one and may return more items."""
    results = queue.SimpleQueue()
    executor = ThreadPoolExecutor(workers)
    pending = 0

    def submit(more):
        nonlocal pending
        for item in more:
            pending += 1
            executor.submit(work, item).add_done_callback(lambda future, item=item: results.put((item, future)))

    try:
        submit(items)
        while pending:
            try:
                item, future = results.get(timeout=0.1)
            except queue.Empty:
                future = None
            if stop.is_set():
                raise Cancelled
            if future:
                pending -= 1
                submit(on_result(item, future.result()) or ())
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


class Run:
    def __init__(self, folder, url, events, workers=8, resume=False, stop=None):
        self.folder, self.workers, self.events = folder, workers, events
        self.stop = stop or threading.Event()
        self.store = Store(url, workers, self.stop, self._paused)
        self.previous = catalog.Previous.load(folder, url).products
        self.progress = catalog.Progress.load(folder, url) if resume else catalog.Progress(folder)
        self.products = self.progress.products
        self._new = [p for p in self.products.values() if p["nombre"]]  # what was not told yet
        self._told = 0.0  # when it last told something
        self._at = None  # how far the stage has got

    def start(self):
        """Whatever happens, it ends with a "done", "cancelled" or "error" event."""
        try:
            try:
                self.events.put(("done", self._everything()))
            except Cancelled:
                self._keep_what_was_read()
                self.events.put(("cancelled", len(self.products)))
            except StoreDown as e:
                self._keep_what_was_read()
                raise Problem(
                    f"La tienda dejó de responder ({e}). Quedaron guardados {number(len(self.products))} artículos: "
                    "probá más tarde y retomá desde ahí."
                ) from e
        except Problem as e:
            self.events.put(("error", str(e)))
        except PermissionError as e:
            name = os.path.basename(e.filename or "")
            text = f"No pude guardar {name}. Si está abierto en otro programa, cerralo y retomá desde donde quedó."
            self.events.put(("error", text))
        except Exception as e:
            self.events.put(("error", f"{type(e).__name__}: {e}"))

    def _everything(self):
        started = time.monotonic()
        self._check_folder()
        if self.products:
            self._log("info", f"Retomando con {number(len(self.products))} artículos ya leídos")
        self._read_listings(self._read_categories())
        self._read_sitemap()
        complete = not self.store.errors
        self._read_product_pages()
        return self._write_files(complete, started)

    # ── stages ──

    def _read_categories(self):
        self._start_stage(0)
        categories = self._wait_for(self.store.categories) or {}
        if len(categories) <= 1:
            raise Problem("No pude leer el menú de la tienda. Revisá la conexión y la dirección en Configuración.")
        self.events.put(("stage_done", 0, f"{len(categories)} categorías"))
        return categories

    def _read_listings(self, categories):
        self._start_stage(1)
        read = self.progress.pages
        todo = []
        for url in categories.values():
            pages, done = read.get(url, (1, ()))
            todo += [(url, n) for n in range(1, pages + 1) if n not in done]
        seen = {url: set() for url in categories.values()}
        count, total = 0, len(todo)

        def on_page(item, answer):
            nonlocal count, total
            url, page = item
            count += 1
            more = []
            if answer is not None:
                found, pages = answer
                self._add(found)
                if pages:
                    if page == 1 and url not in read:
                        more = [(url, n) for n in range(2, pages + 1)]
                    read.setdefault(url, [pages, []])[1].append(page)
                elif found.keys() - seen[url] and page < MAX_PAGES:  # goes on while there is something new
                    seen[url] |= found.keys()
                    more = [(url, page + 1)]
            total += len(more)
            self._tell(count, total)
            self.progress.save(every=SAVE_EVERY)
            return more

        in_parallel(lambda item: self.store.listing(*item), todo, self.workers, self.stop, on_page)
        self.progress.save()
        self.events.put(("stage_done", 1, f"{number(len(self.products))} artículos"))

    def _read_sitemap(self):
        self._start_stage(2)
        known = len(self.products)
        self._add({pid: parsing.product(url) for pid, url in self._wait_for(self.store.sitemap).items()})
        if extra := len(self.products) - known:
            self._log("info", f"Aparecieron {extra} artículos más en el mapa del sitio, que no están en ningún listado")

    def _read_product_pages(self):
        todo = [pid for pid, p in self.products.items() if not (p["codigo"] and p["nombre"])]
        unread = count = 0

        def on_product(pid, found):
            nonlocal unread, count
            count += 1
            if found is None:
                # Without an answer there is no news about it: the previous inventory is the best there is
                unread += 1
                found = self.previous.get(pid, {})
            product = self.products[pid]
            nameless = not product["nombre"]
            catalog.merge(self.products, {pid: {**found, "url": product["url"]}})
            if nameless:
                self._new.append(product)
            self._tell(count, len(todo))
            self.progress.save(every=SAVE_EVERY)

        in_parallel(
            lambda pid: self.store.product_page(self.products[pid]["url"]), todo, self.workers, self.stop, on_product
        )
        self.progress.save()
        if unread:
            self._log(
                "warn", f"{unread} fichas no respondieron: quedan con los datos de la corrida anterior, si los había"
            )
        self.events.put(
            ("stage_done", 2, plural(len(todo), "ficha leída", "fichas leídas") if todo else "No hicieron falta")
        )

    def _write_files(self, complete, started):
        self._start_stage(3)
        for p in self.products.values():
            p["nombre"] = p["nombre"] or parsing.name_from_url(p["url"])
        products = sorted(self.products.values(), key=lambda p: catalog.fold(p["nombre"]))

        def on_page(page, pages, rows):
            if self.stop.is_set():
                raise Cancelled
            self._new = rows
            self._tell(page, pages)

        pages = export.write_pdf(products, os.path.join(self.folder, export.PDF_FILE), on_page)
        export.write_csv(products, os.path.join(self.folder, export.CSV_FILE))
        changes = []
        if self.previous:
            changes = catalog.compare(self.previous, self.products, complete)
            export.write_changes(changes, os.path.join(self.folder, export.CHANGES_FILE))
        if not complete:
            self._log(
                "warn", "Hubo páginas que no se pudieron leer: puede faltar algún artículo, y no se informan bajas"
            )
        # What was not seen in an incomplete run is kept, so that the next one compares against everything
        catalog.save(
            self.products if complete else {**self.previous, **self.products}, self._path(catalog.PREVIOUS_FILE)
        )
        self.progress.delete()
        self.events.put(("stage_done", 3, f"PDF de {plural(pages, 'página', 'páginas')} y planilla"))
        return Result(
            products=products,
            changes=changes,
            compared=bool(self.previous),
            complete=complete,
            errors=self.store.errors,
            folder=self.folder,
            seconds=time.monotonic() - started,
        )

    # ── helpers ──

    def _wait_for(self, work):
        """A single long request, in another thread so that cancelling does not have to wait for it."""
        answer = []
        in_parallel(lambda _: work(), [None], 1, self.stop, lambda _, result: answer.append(result))
        return answer[0]

    def _path(self, name):
        return os.path.join(self.folder, name)

    def _check_folder(self):
        if not os.path.isdir(self.folder):
            raise Problem(f"La carpeta {self.folder} no existe. Elegí otra.")
        if blocked := export.open_elsewhere(self.folder):
            raise Problem(f"Cerrá {' y '.join(blocked)}: está abierto en otro programa y no lo puedo reemplazar.")

    def _start_stage(self, index):
        self._at = None
        self.events.put(("stage", index))

    def _keep_what_was_read(self):
        if self._at:  # the last pages and errors, which may be waiting for their turn
            self._told = 0.0
            self._tell(*self._at)
        if self.products:  # with nothing read, what an earlier run left is still worth more
            self.progress.save()

    def _add(self, found):
        # The ones without a name wait: there is nothing to show until their page is read
        self._new += [p for pid, p in found.items() if pid not in self.products and p["nombre"]]
        catalog.merge(self.products, found)

    def _tell(self, count, total):
        """At most ten times a second: the window could not draw more."""
        now, self._at = time.monotonic(), (count, total)
        if now - self._told > 0.1 or count == total:
            self.events.put(("progress", count, total, len(self.products), len(self.store.errors), self._new))
            self._new, self._told = [], now

    def _log(self, level, text):
        self.events.put(("log", level, text))

    def _paused(self, seconds):
        self._log("warn", f"La tienda pidió ir más despacio: sigo en {seconds:.0f} s")
