"""Saved files: the ones of a run, the ones of an older version and the ones somebody else has open."""

import csv
import json
import os
import re
import threading
import zlib

import pytest

from inventario import catalog, export
from inventario.parsing import product

URL = "https://tienda.test"


def item(n, name, code):
    return product(f"{URL}/{n}-x.html", name, code)


BEFORE = {"1": item(1, "Cable", "CAB-1"), "2": item(2, "Llave", "LT-1"), "3": item(3, "Discontinuado", "D-1")}
AFTER = {"1": item(1, "Cable", "CAB-1"), "2": item(2, "Llave térmica", "LT-2"), "4": item(4, "Nuevo", "N-1")}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, delimiter=";"))


def test_changes_are_written_and_read_back(tmp_path):
    path = tmp_path / "cambios.csv"
    changes = catalog.compare(BEFORE, AFTER)
    export.write_changes(changes, path)
    assert read_csv(path) == [
        ["cambio", "referencia", "nombre", "referencia_anterior", "nombre_anterior", "url"],
        ["alta", "N-1", "Nuevo", "", "", f"{URL}/4-x.html"],
        ["baja", "D-1", "Discontinuado", "", "", f"{URL}/3-x.html"],
        ["modificado", "LT-2", "Llave térmica", "LT-1", "Llave", f"{URL}/2-x.html"],
    ]
    assert export.read_changes(path) == changes


@pytest.mark.parametrize("content", ["", "otra;cosa\n1;2\n", "cambio;referencia\nraro;1\n"])
def test_a_file_of_changes_that_is_not_ours_is_ignored(tmp_path, content):
    (tmp_path / "cambios.csv").write_text(content, encoding="utf-8")
    assert export.read_changes(tmp_path / "cambios.csv") == []


def test_what_is_missing_from_an_incomplete_run_is_not_removed():
    assert [c.kind for c in catalog.compare(BEFORE, AFTER, complete=False)] == ["alta", "modificado"]


def test_spreadsheet_opens_in_excel(tmp_path):
    path = tmp_path / "inventario.csv"
    export.write_csv([item(2, "Llave térmica; 2x16", "LT-2")], path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")  # without this mark Excel breaks the accents
    assert read_csv(path)[1] == ["LT-2", "Llave térmica; 2x16", f"{URL}/2-x.html"]


def test_pdf_has_every_page_and_the_symbols_of_the_trade(tmp_path):
    products = [item(n, f"Capacitor {n} μF – 1/4 W “film”", f"R-{n}") for n in range(120)] + [item(9, "x" * 400, "")]
    calls = []
    pages = export.write_pdf(products, tmp_path / "i.pdf", lambda *a: calls.append(a))
    assert calls == [(n, 3, rows) for n, rows in enumerate(export.sheets(products), 1)]
    assert pages == 3
    content = (tmp_path / "i.pdf").read_bytes()
    assert content.startswith(b"%PDF")
    first = zlib.decompress(re.search(rb"stream\n(.+?)\nendstream", content, re.DOTALL)[1])
    assert "Inventario Electro Misiones - 121 artículos".encode("latin-1") in first
    assert export.to_latin1("10 μF ≥ 5 Ω, e\u0301") == "10 µF >= 5 Ohm, é"


def test_accents_do_not_change_the_order():
    names = ["Zapatilla", "Árbol", "cable", "Ñandú", "ámbar"]
    assert sorted(names, key=catalog.fold) == ["ámbar", "Árbol", "cable", "Ñandú", "Zapatilla"]


# ── files of v1.1.0, which people already have ──


def old_files(folder, progress, previous=None, finished=False):
    (folder / catalog.PROGRESS_FILE).write_text(json.dumps(progress), encoding="utf-8")
    os.utime(folder / catalog.PROGRESS_FILE, (1000, 1000))
    if previous is not None:
        (folder / catalog.PREVIOUS_FILE).write_text(json.dumps(previous), encoding="utf-8")
        when = 2000 if finished else 500
        os.utime(folder / catalog.PREVIOUS_FILE, (when, when))


def test_an_unfinished_run_of_the_old_version_is_resumed(tmp_path):
    old_files(tmp_path, BEFORE, AFTER)
    assert catalog.Progress.load(str(tmp_path), URL).products == BEFORE
    assert catalog.Previous.load(str(tmp_path), URL).products == AFTER


def test_a_finished_run_of_the_old_version_is_not(tmp_path):
    old_files(tmp_path, BEFORE, BEFORE, finished=True)
    assert catalog.Progress.load(str(tmp_path), URL).products == {}


def test_files_of_another_store_are_not_mixed(tmp_path):
    old_files(tmp_path, BEFORE, AFTER)
    assert catalog.Progress.load(str(tmp_path), "https://otra.test").products == {}
    assert catalog.Previous.load(str(tmp_path), "https://otra.test").products == {}


@pytest.mark.parametrize("content", ["", "[1, 2]", '{"1": {"url"', '{"1": 5, "2": {"url": "x"}}'])
def test_a_damaged_file_counts_as_none(tmp_path, content):
    (tmp_path / catalog.PREVIOUS_FILE).write_text(content, encoding="utf-8")
    assert catalog.Previous.load(str(tmp_path), URL).products == {}


windows_only = pytest.mark.skipif(os.name != "nt", reason="only Windows blocks an open file")


def hold(path):
    """Opens the file as Excel does: others can read it, but not write or replace it. Returns how to let it go."""
    import ctypes

    kernel = ctypes.windll.kernel32
    kernel.CreateFileW.restype = ctypes.c_void_p
    handle = kernel.CreateFileW(str(path), 0x80000000, 1, None, 3, 0, None)
    return lambda: kernel.CloseHandle(ctypes.c_void_p(handle))


@windows_only
def test_a_file_open_in_excel_is_noticed(tmp_path):
    path = tmp_path / export.CSV_FILE
    path.write_text("x")
    assert export.open_elsewhere(tmp_path) == []
    release = hold(path)
    try:
        assert export.open_elsewhere(tmp_path) == [export.CSV_FILE]
    finally:
        release()


@windows_only
def test_saving_waits_for_an_antivirus_or_onedrive(tmp_path):
    path = tmp_path / catalog.PROGRESS_FILE
    path.write_text("{}")
    threading.Timer(0.3, hold(path)).start()
    catalog.save({"products": BEFORE}, str(path))
    assert catalog.load(path) == {"products": BEFORE}
