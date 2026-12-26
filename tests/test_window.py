"""The window for real, with its thread and its queue. It needs a screen: on Linux without one, `xvfb-run -a`."""

import json
import time
import tkinter as tk

import demo_store
import pytest

from inventario import catalog
from inventario.ui import app as app_module
from inventario.ui.meters import Speed
from inventario.ui.theme import px

try:
    tk.Tk().destroy()
except tk.TclError:
    pytest.skip("there is no screen", allow_module_level=True)


@pytest.fixture()
def config(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "CONFIG", str(tmp_path / "config.json"))
    return tmp_path / "config.json"


@pytest.fixture()
def window(store, config, tmp_path):
    folder = tmp_path / "salida"
    folder.mkdir()
    config.write_text(json.dumps({"tema": "claro", "carpeta": str(folder), "url": store.url}), encoding="utf-8")
    window = app_module.App()
    yield window
    window.stop.set()
    window.destroy()


def wait(window, until, seconds=10):
    limit = time.monotonic() + seconds
    while not until():
        assert time.monotonic() < limit, window.log.get("1.0", "end")
        window.update()
        time.sleep(0.01)


def names(table):
    return [table.tree.item(i, "values")[1] for i in table.tree.get_children()]


def test_from_an_empty_folder_to_the_changes(window, store):
    assert window.b_main.cget("text") == "Generar inventario"
    window.start()
    wait(window, lambda: not window.running)
    assert window.heading.cget("text") == "44 artículos"
    assert names(window.products)[0] == "Árbol de luces"
    wait(window, lambda: marks(window)[0] == "44" and window.circuit.total_shown == 1)
    assert marks(window)[2:] == ["0:00", "0"]

    window.products.search("ARBOL luces")
    assert names(window.products) == ["Árbol de luces"]
    window.products.search("")
    window.products.sort("name")
    window.products.sort("name")
    assert names(window.products)[0] == "Solo en el sitemap"

    store.products[0].name = "Cable unipolar reforzado"
    window.start()
    wait(window, lambda: not window.running)
    assert names(window.changes) == ["Cable unipolar reforzado"]

    window._load_folder()  # what somebody sees when they open the program another day
    assert len(names(window.products)) == 44
    assert names(window.changes) == ["Cable unipolar reforzado"]


def marks(window):
    return [meter.l_value.cget("text") for meter in window.meters.all]


def test_the_preview_fills_up_and_then_shows_every_page(window, store):
    assert window.tabs.index("current") == window.tabs.index(window.preview)
    seen = []
    draw = window.preview.draw
    window.preview.draw = lambda: (draw(), seen.append((window.preview.caption, len(window.preview.live))))
    store.delay = 0.1
    window.start()
    wait(window, lambda: not window.running)
    window.update()
    assert any(caption.startswith("En vivo") and rows for caption, rows in seen)
    assert window.preview.caption.startswith("Página 1 de 1.")

    store.products += [demo_store.Product(100 + n, f"Tubo {n:03}", f"T-{n}", (3,)) for n in range(100)]
    window.start()
    wait(window, lambda: not window.running)
    window.preview.go(2)
    window.update()
    assert window.preview.caption.startswith("Página 3 de 3.")
    window.query.set("tubo 07")
    wait(window, lambda: "coinciden" in window.preview.caption)
    assert window.preview.caption.startswith("11 de 144")


def test_the_clock_goes_on_and_the_settings_open_while_the_store_asks_for_a_pause(window, store):
    store.fault = lambda path, page: (429, {"Retry-After": "60"}) if page == 2 else None
    window.start()
    wait(window, lambda: "más despacio" in window.log.get("1.0", "end"))
    wait(window, lambda: marks(window)[2] == "0:02")

    window.b_settings.invoke()
    settings = window.settings
    assert settings.locked and settings.field.instate(["disabled"])
    settings.choices[1].invoke()
    assert window.theme == "oscuro"
    assert json.loads(open(app_module.CONFIG, encoding="utf-8").read())["tema"] == "oscuro"

    window.cancel()
    wait(window, lambda: not window.running)
    assert not settings.locked and settings.field.instate(["!disabled"])
    assert 0 < window.circuit.total < 1
    settings.destroy()


def test_the_speed_goes_down_in_a_pause():
    speed = Speed(100.0)
    speed.add(101.0, 20)
    speed.add(102.0, 40)
    assert speed.at(102.0) == 20
    assert speed.at(104.0) == 10
    assert speed.at(110.0) == 0


@pytest.mark.parametrize("size", [(920, 560), (920, 810), (1140, 810)])
def test_nothing_is_cut(window, store, size):
    """In the smallest window and in the usual one, with the most that each part has to say."""
    store.fault = lambda path, page: (403, {}) if page == 2 else None
    window.geometry("{}x{}".format(*map(px, size)))
    window.start()
    wait(window, lambda: not window.running)
    window._say("Quedó una lectura sin terminar", "La tienda dejó de responder. " * 4)
    window._buttons("Retomar", window.start, "Empezar de cero", window.start)
    window._read_meters([{"codigo": "", "nombre": "x"}] * 12345, 0, 9999, finished=True)
    window.meters.time.text("166:39", "A esta etapa le falta 12:34")
    wait(window, lambda: marks(window)[0] == "12.345")
    window.update()

    def visible(widget):
        for child in widget.winfo_children():
            if child.winfo_viewable():
                yield child
                yield from visible(child)

    for w in visible(window):
        if w.winfo_class() in ("TLabel", "TButton"):
            text = w.cget("text")
            assert w.winfo_width() >= w.winfo_reqwidth() and w.winfo_height() >= w.winfo_reqheight(), text
            assert w.winfo_rooty() + w.winfo_height() <= window.winfo_rooty() + window.winfo_height(), text
    last, files = window.b_other, window.b_change
    assert last.winfo_rooty() + last.winfo_height() <= files.winfo_rooty()
    search = window.l_search.winfo_rootx() - window.tabs.winfo_rootx()
    assert window.tabs.identify(search - 1, px(12)) == "", "the search covers a tab"


def test_closing_in_the_middle_keeps_what_was_read(window, store, monkeypatch):
    closed = []
    monkeypatch.setattr(app_module.os, "_exit", closed.append)
    store.fault = lambda path, page: (429, {"Retry-After": "60"}) if page == 2 else None
    window.start()
    wait(window, lambda: "más despacio" in window.log.get("1.0", "end"))
    window.close()
    assert closed == [0]
    wait(window, lambda: not window.running)
    assert window.b_main.cget("text") == "Retomar"
    assert catalog.Progress.load(window.folder, store.url).products

    store.fault = None
    window.b_main.invoke()
    wait(window, lambda: not window.running)
    assert window.heading.cget("text") == "44 artículos"


def test_an_error_says_what_to_do_and_lets_try_again(window, store):
    store.fault = lambda path, page: (403, {})
    window.start()
    wait(window, lambda: not window.running)
    assert "No pude leer el menú" in window.detail.cget("text")
    assert window.circuit.cut
    assert not window.b_main.instate(["disabled"])


@pytest.mark.parametrize(
    ("saved", "url", "workers"),
    [
        (
            # the one of v1.1.0
            '{"tema": "claro", "carpeta": "Z:/no", "workers": 4, "reiniciar": true, "url": "https://otra.com.ar"}',
            "https://otra.com.ar",
            4,
        ),
        ('{"tema": 5, "carpeta": null, "workers": "ocho", "url": "nada"}', app_module.DEFAULT_URL, 8),
        ("[1", app_module.DEFAULT_URL, 8),
    ],
)
def test_saved_settings_never_stop_it_from_opening(config, monkeypatch, tmp_path, saved, url, workers):
    config.write_text(saved, encoding="utf-8")
    monkeypatch.setattr(app_module, "default_folder", lambda: str(tmp_path))
    window = app_module.App()
    assert (window.url, window.workers, window.folder) == (url, workers, str(tmp_path))
    window.destroy()
