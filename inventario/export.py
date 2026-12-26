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
NAME = "Inventario Electro Misiones"

ROWS_PER_PAGE = 53
CHANGES_HEADER = ["cambio", "referencia", "nombre", "referencia_anterior", "nombre_anterior", "url"]


def number(n):
    return f"{n:,}".replace(",", ".")


def plural(n, one, many):
    return f"{number(n)} {one if n == 1 else many}"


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


# What each page says. The window shows these same sheets before anybody opens the PDF


def sheets(products):
    return [products[i : i + ROWS_PER_PAGE] for i in range(0, len(products), ROWS_PER_PAGE)] or [[]]


def title(count):
    return f"{NAME} - {plural(count, 'artículo', 'artículos')}"


def first_to_last(names):
    """From which article to which: the letters that are needed to tell them apart."""
    if not names:
        return ""
    first, last = names[0], names[-1]
    letters = min(24, max(4, len(os.path.commonprefix([first, last])) + 3))
    return f"{first[:letters].strip()} - {last[:letters].strip()}"


def write_pdf(products, path, on_page=lambda page, pages, rows: None):
    """A table from A to Z. Each page says which articles it goes from and to, like a dictionary."""
    from fpdf import FPDF  # it takes longer to load than the rest of the program together

    pdf = FPDF()
    pdf.set_margins(10, 9)
    pdf.set_auto_page_break(False)
    pdf.set_title(NAME)
    pdf.set_draw_color(140)
    pdf.set_line_width(0.15)
    pages = sheets(products)
    today, letters = time.strftime("%d/%m/%Y"), set()

    for page, rows in enumerate(pages, 1):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(110, 7, title(len(products)))
        pdf.set_font_size(9)
        pdf.cell(80, 7, first_to_last([to_latin1(p["nombre"]) for p in rows]), align="R")
        pdf.ln(7)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_fill_color(255, 205, 0)
        pdf.cell(27, 5.5, " Referencia", border=1, fill=True)
        pdf.cell(163, 5.5, " Nombre del artículo", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 7.5)
        for p in rows:
            name = to_latin1(p["nombre"])
            if (letter := name[:1].upper()).isalpha() and letter not in letters:
                letters.add(letter)
                pdf.start_section(letter)  # index in the side panel of the PDF reader
            pdf.cell(27, 4.95, " " + _fit(pdf, to_latin1(p["codigo"] or NO_CODE), 25), border=1)
            pdf.cell(163, 4.95, " " + _fit(pdf, name, 160), border=1, link=p["url"], new_x="LMARGIN", new_y="NEXT")

        pdf.set_y(-10)
        pdf.set_font("Helvetica", "", 7)
        count = plural(len(products), "artículo", "artículos")
        pdf.cell(130, 5, f"{count} al {today}. En pantalla, Ctrl + F busca por nombre o referencia.")
        pdf.cell(60, 5, f"Página {page} de {len(pages)}", align="R")
        on_page(page, len(pages), rows)

    pdf.output(path)
    return len(pages)
