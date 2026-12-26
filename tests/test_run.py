"""Whole runs, as the window and the console start them."""

import threading
from types import SimpleNamespace

from conftest import CABLES
from test_files import read_csv

from inventario import catalog, cli, export
from inventario.run import Run


def test_a_run_reads_everything_and_leaves_its_files(run, store, tmp_path):
    events = run()
    r = events.result
    assert len(r.products) == len(store.products) == 44
    assert (r.errors, r.complete, r.compared) == ([], True, False)
    codes = {p["nombre"]: p["codigo"] for p in r.products}
    assert codes["Lámpara LED 9 W"] == "LED-9"  # from its page
    assert codes["Árbol de luces"] == "ARB-1"  # from a listing in HTML and its page
    assert codes["Solo en el sitemap"] == "SM-5"
    assert codes["REFLECTOR LED 50 W"] == ""  # there is none, and it is not invented
    assert r.products[0]["nombre"] == "Árbol de luces"
    assert [row[1] for row in read_csv(tmp_path / export.CSV_FILE)[1:]] == [p["nombre"] for p in r.products]
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        catalog.PREVIOUS_FILE,
        export.CSV_FILE,
        export.PDF_FILE,
    ]
    assert [i for (i,) in events.of("stage")] == [i for i, _ in events.of("stage_done")] == [0, 1, 2, 3]
    writing = events.index(("stage", 3))
    assert sum(len(e[-1]) for e in events[:writing] if e[0] == "progress") == 44
    assert [e[1:3] + e[-1:] for e in events[writing:] if e[0] == "progress"] == [(1, 1, r.products)]


def test_the_second_run_says_what_changed(run, store, tmp_path):
    run()
    store.products[0].reference = "CAB-1B"
    del store.products[1]
    store.products.append(type(store.products[0])(90, "Cable nuevo", "CAB-90", (CABLES,)))
    changes = run(resume=True).result.changes  # nothing to resume: the previous one finished
    assert [(c.kind, c.product["codigo"]) for c in changes] == [
        ("alta", "CAB-90"),
        ("baja", "CAB-2"),
        ("modificado", "CAB-1B"),
    ]
    assert export.read_changes(tmp_path / export.CHANGES_FILE) == changes


def test_a_page_that_fails_does_not_invent_removals(run, store):
    run()
    store.fault = lambda path, page: (403, {}) if page == 2 and "cables" in path else None
    r = run().result
    assert not r.complete
    assert r.changes == []
    assert len(r.errors) == 1
    store.fault = None
    assert run().result.changes == []  # and the next comparison is still against everything


def test_a_product_page_that_fails_keeps_what_was_known(run, store):
    run()
    store.fault = lambda path, page: (403, {}) if "lampara" in path else None
    r = run().result
    assert r.changes == []
    assert "LED-9" in {p["codigo"] for p in r.products}


def test_a_store_that_goes_down_halfway_keeps_the_previous_files(run, store, tmp_path):
    run()
    before = (tmp_path / catalog.PREVIOUS_FILE).read_bytes()
    store.fault = lambda path, page: None if path in ("/", "/3-cables") else (403, {})
    store.categories |= {n: f"Rubro {n}" for n in range(20, 40)}
    events = run(workers=1)  # one at a time, so that the cables are read before the failures
    assert "dejó de responder" in events.of("error")[0][0]
    assert (tmp_path / catalog.PREVIOUS_FILE).read_bytes() == before

    store.fault, store.requests[:] = None, []
    assert len(run(resume=True).result.products) == 44
    assert "/3-cables?resultsPerPage=36" not in store.requests  # it was already read


def test_cancel_saves_and_the_next_one_goes_on(run, store):
    stop = threading.Event()

    def cancel_on_page_2(path, page):
        if page == 2:
            stop.set()

    store.fault = cancel_on_page_2
    saved = run(stop=stop, workers=1).of("cancelled")[0][0]
    assert saved >= 36
    store.fault = None
    events = run(resume=True)
    assert f"Retomando con {saved} artículos" in events.of("log")[0][1]
    assert len(events.result.products) == 44


def test_cancelling_before_reading_keeps_the_earlier_progress(run, store, tmp_path):
    stop = threading.Event()
    store.fault = lambda path, page: stop.set() if page == 2 else None
    saved = run(stop=stop, workers=1).of("cancelled")[0][0]
    stop.set()
    assert run(stop=stop).of("cancelled") == [(0,)]
    assert len(catalog.Progress.load(str(tmp_path), store.url).products) == saved


def test_a_folder_that_is_gone(store, tmp_path):
    events = []
    Run(str(tmp_path / "usb"), store.url, SimpleNamespace(put=events.append)).start()
    assert "no existe" in events[-1][1]


def test_a_store_that_does_not_answer(run, store):
    store.fault = lambda path, page: (0, {})
    assert "No pude leer el menú" in run().of("error")[0][0]


def test_a_store_with_a_limit_loses_nothing(run, store):
    store.limit = 20
    r = run(workers=8).result
    assert (len(r.products), r.errors) == (44, [])


# ── console ──


def test_console_run_and_exit_codes(store, tmp_path, capsys):
    folder = tmp_path / "salida"
    assert cli.main(["--url", store.url, "--carpeta", str(folder), "--workers", "2", "--reiniciar"]) == 0
    assert (folder / export.PDF_FILE).exists()
    assert "Listo: 44 artículos" in capsys.readouterr().out

    store.fault = lambda path, page: (403, {})
    assert cli.main(["--url", store.url, "--carpeta", str(folder)]) == 1
    assert cli.main(["--url", store.url, "--probar"]) == 1


def test_console_probe_writes_nothing(store, tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert cli.main(["--url", store.url, "--probar"]) == 0
    out = capsys.readouterr().out
    assert "4 categorías, 36 artículos" in out
    assert "CAB-1" in out
    assert list(tmp_path.iterdir()) == []
