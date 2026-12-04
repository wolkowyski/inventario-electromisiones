"""End-to-end runs of the engine against the fake store, as the GUI and the CLI use it."""

import threading

from conftest import BASE, Events, core
from test_outputs import read_csv


def run(folder, reiniciar=True, stop=None):
    events = Events()
    core.ejecutar(str(folder), 2, reiniciar, events, stop or threading.Event())
    return events


def test_full_run_writes_pdf_csv_and_history(store, tmp_path):
    events = run(tmp_path)

    fin = events.of("fin")
    assert fin, events.of("error")
    _, total, sin_ref, errores, pdf, _, paginas, filas, diff = fin[0]
    assert total == 5  # 3 from JSON, 1 from the HTML fallback, 1 only in the sitemap
    assert sin_ref == 0  # product pages filled in the missing references
    assert errores == 0
    assert paginas == 1
    assert diff["hay_anterior"] is False
    assert ("LED-9", "Lámpara LED 9 W") in filas
    assert ("SM-5", "Solo en sitemap") in filas

    rows = read_csv(tmp_path / core.CSV_OUT)
    assert [r[1] for r in rows[1:]] == sorted((r[1] for r in rows[1:]), key=str.lower)  # A-Z
    assert (tmp_path / core.PDF_OUT).exists()
    assert (tmp_path / core.HISTORICO).exists()
    assert not (tmp_path / core.CAMBIOS_OUT).exists()  # nothing to compare on the first run
    assert [e[1] for e in events.of("paso")] == [0, 1, 2, 2, 3]


def test_second_run_reports_what_changed(store, tmp_path):
    run(tmp_path)
    store.products["3"][0][1] = dict(store.products["3"][0][1], reference="LT-216B")  # code changed
    del store.products["3"][1]  # product 3 discontinued
    store.fichas.pop("/lamparas/3-lampara-led.html")

    diff = run(tmp_path).of("fin")[0][-1]
    assert (diff["nuevos"], diff["bajas"], diff["modificados"]) == (0, 1, 1)
    cambios = read_csv(tmp_path / core.CAMBIOS_OUT)
    assert ["baja", "LED-9", "Lámpara LED 9 W", "", "", f"{BASE}/lamparas/3-lampara-led.html"] in cambios
    assert cambios[-1][:5] == ["modificado", "LT-216B", "Llave térmica 2x16 A", "LT-216", "Llave térmica 2x16 A"]


def test_cancel_saves_progress(store, tmp_path):
    stop = threading.Event()
    stop.set()
    events = run(tmp_path, stop=stop)
    assert events.of("cancelado")
    assert not (tmp_path / core.PDF_OUT).exists()


def test_unreachable_store_reports_an_error(store, tmp_path):
    store.down = True
    events = run(tmp_path)
    assert events.of("error")
    assert "No pude leer el menú" in events.of("error")[0][1]


def test_resume_uses_saved_progress(store, tmp_path):
    core.guardar(
        {"99": {"url": f"{BASE}/x/99-guardado.html", "nombre": "Guardado", "codigo": "G-99"}},
        str(tmp_path / core.PROGRESO),
    )
    events = run(tmp_path, reiniciar=False)
    assert ("G-99", "Guardado") in events.of("fin")[0][7]
    assert any("Retomando con 1" in e[2] for e in events.of("log"))


def test_cli_run_and_probe(store, tmp_path, capsys):
    assert core.main(["--url", BASE, "--carpeta", str(tmp_path), "--workers", "2", "--reiniciar"]) == 0
    assert (tmp_path / core.PDF_OUT).exists()
    assert "Listo: 5 artículos" in capsys.readouterr().out

    assert core.main(["--url", BASE, "--probar"]) == 0
    out = capsys.readouterr().out
    assert "3 categorías" in out
    assert "CAB-25" in out


def test_cli_fails_when_store_is_down(store, tmp_path):
    store.down = True
    assert core.main(["--url", BASE, "--carpeta", str(tmp_path)]) == 1
