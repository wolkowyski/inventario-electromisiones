"""The tests run against the invented store of tools/demo_store.py, over real HTTP on this computer."""

import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import demo_store  # noqa: E402
from demo_store import DETAILS, LABEL, NONE, Product  # noqa: E402

from inventario import store as store_module  # noqa: E402
from inventario.run import Run  # noqa: E402

CABLES, LIGHTS, SOCKETS = 3, 4, 5


def small_store():
    """Two pages of cables, a category that only answers HTML and one product that only the sitemap knows."""
    products = [
        *(Product(10 + n, f"Cable unipolar {n} mm²", f"CAB-{n}", (CABLES,)) for n in range(1, 41)),
        Product(60, "Lámpara LED 9 W", "LED-9", (LIGHTS,), DETAILS),
        Product(61, "REFLECTOR LED 50 W", "", (LIGHTS,), NONE),
        Product(70, "Árbol de luces", "ARB-1", (SOCKETS,)),
        Product(80, "Solo en el sitemap", "SM-5", (), LABEL),
    ]
    categories = {CABLES: "Cables", LIGHTS: "Iluminación", SOCKETS: "Tomas"}
    return demo_store.Store(categories, products, html_only={SOCKETS})


@pytest.fixture()
def store(monkeypatch):
    monkeypatch.setattr(store_module, "BACKOFF", 0.01)
    demo = small_store().start()
    yield demo
    demo.stop()


class Events(list):
    put = list.append

    def of(self, kind):
        return [e[1:] for e in self if e[0] == kind]

    @property
    def result(self):
        assert self.of("done"), self.of("error") or self.of("cancelled")
        return self.of("done")[0][0]


@pytest.fixture()
def run(store, tmp_path):
    def start(resume=False, stop=None, url=None, workers=4):
        events = Events()
        Run(str(tmp_path), url or store.url, events, workers, resume, stop or threading.Event()).start()
        return events

    return start
