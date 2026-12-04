import csv

from conftest import core

ANTERIOR = {
    "1": {"url": "u1", "nombre": "Cable", "codigo": "CAB-1"},
    "2": {"url": "u2", "nombre": "Llave", "codigo": "LT-1"},
    "3": {"url": "u3", "nombre": "Discontinuado", "codigo": "D-1"},
}
ACTUAL = {
    "1": {"url": "u1", "nombre": "Cable", "codigo": "CAB-1"},
    "2": {"url": "u2", "nombre": "Llave térmica", "codigo": "LT-2"},
    "4": {"url": "u4", "nombre": "Nuevo", "codigo": "N-1"},
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, delimiter=";"))


def test_first_run_has_no_previous_inventory():
    diff = core.calcular_diferencias({}, ACTUAL)
    assert diff == {"nuevos": 3, "bajas": 0, "modificados": 0, "hay_anterior": False, "detalle": []}


def test_differences_count_and_list_every_change():
    diff = core.calcular_diferencias(ANTERIOR, ACTUAL)
    assert (diff["nuevos"], diff["bajas"], diff["modificados"]) == (1, 1, 1)
    assert {(d["tipo"], d["id"]) for d in diff["detalle"]} == {("alta", "4"), ("baja", "3"), ("modificado", "2")}


def test_change_report_csv(tmp_path):
    path = tmp_path / "cambios.csv"
    core.generar_reporte_cambios(core.calcular_diferencias(ANTERIOR, ACTUAL)["detalle"], str(path))
    assert read_csv(path) == [
        ["cambio", "referencia", "nombre", "referencia_anterior", "nombre_anterior", "url"],
        ["alta", "N-1", "Nuevo", "", "", "u4"],
        ["baja", "D-1", "Discontinuado", "", "", "u3"],
        ["modificado", "LT-2", "Llave térmica", "LT-1", "Llave", "u2"],
    ]


def test_inventory_csv_opens_in_excel(tmp_path):
    path = tmp_path / "inventario.csv"
    core.generar_csv([{"codigo": "LT-2", "nombre": "Llave térmica", "url": "u2"}], str(path))
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")  # BOM: Excel reads the accents correctly
    assert read_csv(path) == [["referencia", "nombre", "url"], ["LT-2", "Llave térmica", "u2"]]


def test_pdf_handles_symbols_and_paginates(tmp_path):
    rows = [{"codigo": f"R-{i}", "nombre": f"Resistencia {i} Ω – 1/4 W “metal film”", "url": ""} for i in range(120)]
    rows.append({"codigo": "", "nombre": "Sin referencia", "url": ""})
    calls = []
    pages = core.generar_pdf(rows, str(tmp_path / "inv.pdf"), progreso=lambda *a: calls.append(a))
    assert pages >= 2
    assert (tmp_path / "inv.pdf").read_bytes().startswith(b"%PDF")
    assert calls[-1][:2] == (121, 121)


def test_progress_file_survives_reload(tmp_path):
    path = str(tmp_path / "progreso.json")
    core.guardar(ACTUAL, path)
    assert core.cargar(path) == ACTUAL
    assert core.cargar(str(tmp_path / "no-existe.json")) == {}
