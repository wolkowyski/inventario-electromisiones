"""The window for real, with its thread and its queue. It needs a screen: on Linux without one, `xvfb-run -a`."""

import json
import time
import tkinter as tk

import pytest

from inventario import catalog
from inventario.ui import app as app_module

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
