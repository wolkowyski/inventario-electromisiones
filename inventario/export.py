"""The files a run leaves: the PDF to print, the spreadsheet and the list of changes."""

import csv
import os
import time
import unicodedata

from inventario.catalog import Change
from inventario.parsing import product

PDF_FILE = "inventario_electromisiones.pdf"
CSV_FILE = "inventario_electromisiones.csv"
CHANGES_FILE = "cambios_inventario.csv"
NO_CODE = "S/REF"

ROWS_PER_PAGE = 53
CHANGES_HEADER = ["cambio", "referencia", "nombre", "referencia_anterior", "nombre_anterior", "url"]


def open_elsewhere(folder):
    """Names of the files that another program has open: Windows would not let us replace them."""
    blocked = []
    for name in (PDF_FILE, CSV_FILE, CHANGES_FILE):
        try:
            with open(os.path.join(folder, name), "r+b"):
                pass
        except FileNotFoundError:
            pass
        except OSError:
            blocked.append(name)
    return blocked


# ── Spreadsheets ──


def _write_csv(path, rows):
    # utf-8-sig and ";": that is how Excel in Spanish opens it with the accents and columns right
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows(rows)


def write_csv(products, path):
    _write_csv(path, [["referencia", "nombre", "url"], *([p["codigo"], p["nombre"], p["url"]] for p in products)])


def write_changes(changes, path):
    rows = []
    for c in changes:
        old = c.before if c.kind == "modificado" else product("")
        rows.append([c.kind, c.product["codigo"], c.product["nombre"], old["codigo"], old["nombre"], c.product["url"]])
    _write_csv(path, [CHANGES_HEADER, *rows])


def read_changes(path):
    """The changes of the last run, to show them again when the program opens."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f, delimiter=";"))
        changes = []
        for r in rows:
            now = product(r["url"], r["nombre"], r["referencia"])
            old = product(r["url"], r["nombre_anterior"], r["referencia_anterior"])
            before = {"alta": None, "baja": now, "modificado": old}[r["cambio"]]
            changes.append(Change(r["cambio"], before, None if r["cambio"] == "baja" else now))
        return changes
    except (OSError, KeyError, ValueError):
        return []


# ── PDF ──

# The built-in PDF fonts only have Latin-1. These are the symbols of an electrical catalogue that it lacks
SYMBOLS = str.maketrans(
    {"–": "-", "—": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "″": '"', "′": "'", "Ω": "Ohm", "μ": "µ"}
    | {"⌀": "Ø", "…": "...", "•": "-", "≥": ">=", "≤": "<=", "™": "", "€": "EUR", "\u00a0": " "}
)


def to_latin1(text):
    composed = unicodedata.normalize("NFC", text)  # "a" + accent, as a Mac writes it, becomes one letter
    return composed.translate(SYMBOLS).encode("latin-1", "replace").decode("latin-1")


def _fit(pdf, text, width):
    if pdf.get_string_width(text) <= width:
        return text
    while text and pdf.get_string_width(text + "...") > width:
        text = text[:-1]
    return text + "..."


def _range(first, last):
    """From which article to which: the letters that are needed to tell them apart."""
    letters = min(24, max(4, len(os.path.commonprefix([first, last])) + 3))
    return f"{first[:letters].strip()} - {last[:letters].strip()}"


def write_pdf(products, path, on_page=lambda page, pages: None):
    """A table from A to Z. Each page says which articles it goes from and to, like a dictionary."""
    from fpdf import FPDF  # it takes longer to load than the rest of the program together

    pdf = FPDF()
    pdf.set_margins(10, 9)
    pdf.set_auto_page_break(False)
    pdf.set_title("Inventario Electro Misiones")
    pdf.set_draw_color(205)
    pdf.set_line_width(0.15)
    chunks = [products[i : i + ROWS_PER_PAGE] for i in range(0, len(products), ROWS_PER_PAGE)] or [[]]
    today, letters = time.strftime("%d/%m/%Y"), set()

    for page, rows in enumerate(chunks, 1):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(60, 7, "Inventario Electro Misiones")
        if rows:
            pdf.set_font_size(9)
            pdf.cell(130, 7, _range(*(to_latin1(p["nombre"]) for p in (rows[0], rows[-1]))), align="R")
        pdf.ln(7)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_fill_color(255, 205, 0)
        pdf.cell(27, 5.5, " Referencia", fill=True)
        pdf.cell(163, 5.5, "Artículo", fill=True, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 7.5)
        for p in rows:
            name = to_latin1(p["nombre"])
            if (letter := name[:1].upper()).isalpha() and letter not in letters:
                letters.add(letter)
                pdf.start_section(letter)  # index in the side panel of the PDF reader
            pdf.cell(27, 4.95, " " + _fit(pdf, to_latin1(p["codigo"] or NO_CODE), 25), border="B")
            pdf.cell(163, 4.95, _fit(pdf, name, 161), border="B", link=p["url"], new_x="LMARGIN", new_y="NEXT")

        pdf.set_y(-10)
        pdf.set_font("Helvetica", "", 7)
        pdf.cell(130, 5, f"{len(products)} artículos al {today}. En pantalla, Ctrl + F busca por nombre o referencia.")
        pdf.cell(60, 5, f"{page} de {len(chunks)}", align="R")
        on_page(page, len(chunks))

    pdf.output(path)
    return len(chunks)
