"""The PDF before opening it: how it fills while the store is read, each page as it is written, and then all of them.

It is drawn from the same sheets that export.py prints. Only what is seen is drawn, so thousands of articles weigh
the same as ten.
"""

import tkinter as tk
from collections import deque
from tkinter import ttk

from inventario import export
from inventario.catalog import fold
from inventario.export import number
from inventario.ui.theme import colors, fonts, px

# The paper is white with any theme
PAPER, INK, GRID, HEADING, LAST, BLANK = "#FFFFFF", "#17201F", "#B4BDBA", "#FFCD00", "#FFF1B8", "#E9EDEC"
WIDTHS = (0.62, 0.85, 0.48, 0.74, 0.9, 0.55, 0.7, 0.41, 0.8, 0.6)  # of the lines of a sheet with nothing yet
TITLE, ROW, FOOT, GAP = 28, 17, 24, 16  # heights
CODE_PART = 27 / 190  # the first column, as in the PDF


class Preview(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="Surface.TFrame")
        self.canvas = tk.Canvas(self, highlightthickness=px(2), takefocus=True)
        self.bar = ttk.Scrollbar(self, command=self._scroll)
        self.bar.pack(side="right", fill="y", pady=(px(2), px(4)), padx=(0, px(3)))
        self.canvas.pack(side="left", fill="both", expand=True)
        self.on_change = lambda: None
        self._fitted, self._drawing, self.words = {}, None, []
        self.empty()

        for event in ("<Configure>", "<Map>"):
            self.canvas.bind(event, lambda e: self._later())
        self.canvas.bind("<Button-1>", lambda e: self.canvas.focus_set())
        self.canvas.bind("<MouseWheel>", lambda e: self._move(-e.delta / 120 * px(ROW) * 3))
        self.canvas.bind("<Button-4>", lambda e: self._move(-px(ROW) * 3))  # the wheel, on Linux
        self.canvas.bind("<Button-5>", lambda e: self._move(px(ROW) * 3))
        for key, rows in (("Up", -1), ("Down", 1)):
            self.canvas.bind(f"<{key}>", lambda e, r=rows: self._move(px(ROW) * r))
        for key, pages in (("Prior", -1), ("Next", 1), ("Home", -(10**6)), ("End", 10**6)):
            self.canvas.bind(f"<{key}>", lambda e, p=pages: self.go(self.page + p))
        self.bind("<<ThemeChanged>>", lambda e: self._later())

    # ── what it shows ──

    def empty(self, text=""):
        self._show(text)

    def reading(self, products, count):
        """While the store is read: what was found last goes at the end, marked."""
        live = self.live
        self._show(f"En vivo: {export.plural(count, 'artículo encontrado', 'artículos encontrados')}.", count)
        self.live = live
        self.live.extend(products)

    def writing(self, page, pages, rows, count):
        self._show(f"Escribiendo el PDF, página {number(page)} de {number(pages)}.", count, (page, pages))
        self.live.extend(rows)

    def ready(self, products):
        """Every page, from the first one."""
        self._show("", len(products))
        self.products = products
        self._find()

    def _show(self, text, count=0, page=None):
        self.text, self.count, self.write_page = text, count, page
        self.products, self.sheets, self.top = [], [[]], 0
        self.live = deque(maxlen=export.ROWS_PER_PAGE)
        self._later()

    def search(self, text):
        """Leaves only the articles that match."""
        self.words = fold(text).split()
        self._find()

    def _find(self):
        found = [p for p in self.products if self._matches(p)] if self.words else self.products
        self.sheets, self.found, self.top = export.sheets(found), len(found), 0
        self._later()

    def _matches(self, product):
        text = fold(f"{product['codigo']} {product['nombre']}")
        return all(word in text for word in self.words)

    @property
    def caption(self):
        if self.words and self.products:
            return f"{number(self.found)} de {number(self.count)} coinciden con la búsqueda. Esc la borra."
        if self.products:
            return (
                f"Página {number(self.page + 1)} de {number(len(self.sheets))}. Se recorre con la rueda o el teclado."
            )
        return self.text

    # ── moving along the pages ──

    @property
    def _sheet_height(self):
        return px(TITLE) + px(ROW) * (export.ROWS_PER_PAGE + 1) + px(FOOT)

    @property
    def _length(self):
        """Of all the sheets, one after the other."""
        if not self.products:
            return 1
        rows = len(self.sheets[-1])
        last = px(TITLE) + px(ROW) * (rows + 1) + px(FOOT)
        return (len(self.sheets) - 1) * (self._sheet_height + px(GAP)) + last + 2 * px(GAP)

    @property
    def page(self):
        """The one that takes up the middle of the window, from 0."""
        middle = self.top + min(self.canvas.winfo_height(), self._length) / 2
        return min(len(self.sheets) - 1, int(middle // (self._sheet_height + px(GAP))))

    def go(self, page):
        self.top = 0
        self._move(max(0, min(page, len(self.sheets) - 1)) * (self._sheet_height + px(GAP)))

    def _move(self, distance):
        self.top = round(max(0, min(self.top + distance, self._length - self.canvas.winfo_height())))
        self._later()

    def _scroll(self, how, amount, unit=""):
        if how == "moveto":
            self.top = 0
            self._move(float(amount) * self._length)
        else:
            self._move(int(amount) * (px(ROW) * 3 if unit == "units" else self.canvas.winfo_height()))

    # ── drawing ──

    def _later(self):
        """A run tells much more than can be seen: it draws once for all of it."""
        if self._drawing is None:
            self._drawing = self.after_idle(self.draw)

    def draw(self):
        self._drawing = None
        if not self.canvas.winfo_viewable():
            return  # it is in another tab
        self.canvas.delete("all")
        self.canvas.configure(bg=colors.desk, highlightbackground=colors.desk, highlightcolor=colors.muted)
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if width < px(120) or height < px(60):
            return
        self.paper = min(width - px(40), px(760))
        self.left = (width - self.paper) // 2
        if self.products:
            step = self._sheet_height + px(GAP)
            for i in range(self.top // step, min(len(self.sheets), (self.top + height) // step + 1)):
                self._sheet(px(GAP) + i * step - self.top, i, self.sheets[i], height)
            length = self._length
            self.bar.set(self.top / length, min(1, (self.top + height) / length))
        else:
            self._filling(height)
            self.bar.set(0, 1)
        self.on_change()

    def _sheet(self, y, i, rows, height):
        end = y + px(TITLE) + px(ROW) * (len(rows) + 1)
        corner = export.first_to_last([p["nombre"] for p in rows])
        self._head(y, end + px(FOOT), corner)
        top = y + px(TITLE) + px(ROW)
        first = max(0, -top // px(ROW))
        last = min(len(rows), (height - top) // px(ROW) + 1)
        for n in range(first, last):
            self._row(top + n * px(ROW), rows[n])
        self._lines(top, len(rows))
        if not self.words:
            text = f"Página {number(i + 1)} de {number(len(self.sheets))}"
            self._text(self.left + self.paper - px(8), end + px(FOOT) / 2, text, anchor="e")

    def _filling(self, height):
        """A sheet that goes on below the window, with the last article in sight."""
        y = px(GAP)
        room = max(1, (height - y - px(TITLE) - px(ROW) - px(6)) // px(ROW))
        corner = "Página {} de {}".format(*map(number, self.write_page)) if self.write_page else ""
        self._head(y, height + px(20), corner)
        top, rows = y + px(TITLE) + px(ROW), [p for p in self.live if self._matches(p)][-room:]
        for n, product in enumerate(rows):
            self._row(top + n * px(ROW), product, last=n == len(rows) - 1)
        if not rows:
            for n in range(room):
                self._blank(top + n * px(ROW), n)
        self._lines(top, len(rows) or room)

    @property
    def _column(self):
        return self.left + max(px(92), round(self.paper * CODE_PART))

    def _head(self, y, end, corner):
        c, left, right = self.canvas, self.left, self.left + self.paper
        c.create_rectangle(left + px(3), y + px(4), right + px(3), end + px(4), fill=colors.shade, outline="")
        c.create_rectangle(left, y, right, end, fill=PAPER, outline=GRID)
        self._text(
            left + px(8), y + px(TITLE) / 2, export.title(self.count) if self.count else export.NAME, fonts.paper_strong
        )
        self._text(right - px(8), y + px(TITLE) / 2, corner, fonts.paper_strong, "e")
        y += px(TITLE)
        c.create_rectangle(left, y, right, y + px(ROW), fill=HEADING, outline=GRID)
        self._text(left + px(8), y + px(ROW) / 2, "Referencia", fonts.paper_strong)
        self._text(self._column + px(8), y + px(ROW) / 2, "Nombre del artículo", fonts.paper_strong)

    def _row(self, y, product, last=False):
        if last:
            self.canvas.create_rectangle(self.left, y, self.left + self.paper, y + px(ROW), fill=LAST, outline="")
            self.canvas.create_rectangle(self.left, y, self.left + px(4), y + px(ROW), fill=HEADING, outline="")
        code = product["codigo"] or (export.NO_CODE if self.products or self.write_page else "…")
        middle, right = y + px(ROW) / 2, self.left + self.paper
        self._text(self.left + px(8), middle, self._cut(code, self._column - self.left - px(14)))
        self._text(self._column + px(8), middle, self._cut(product["nombre"], right - self._column - px(14)))

    def _blank(self, y, n):
        a, b = y + px(6), y + px(ROW) - px(5)
        first, second = self.left + px(8), self._column + px(8)
        room = self.left + self.paper - second - px(14)
        self.canvas.create_rectangle(first, a, first + (self._column - first) * 0.6, b, fill=BLANK, outline="")
        self.canvas.create_rectangle(second, a, second + room * WIDTHS[n % len(WIDTHS)], b, fill=BLANK, outline="")

    def _lines(self, top, rows):
        end = top + rows * px(ROW)
        for n in range(1, rows + 1):
            y = top + n * px(ROW)
            self.canvas.create_line(self.left, y, self.left + self.paper, y, fill=GRID)
        self.canvas.create_line(self._column, top - px(ROW), self._column, end, fill=GRID)

    def _text(self, x, y, text, font=None, anchor="w"):
        self.canvas.create_text(x, y, text=text, anchor=anchor, font=font or fonts.paper, fill=INK)

    def _cut(self, text, room):
        """Measuring is slow, and while the store is read the same rows are drawn many times."""
        key = text, room
        if key not in self._fitted:
            if len(self._fitted) > 5000:
                self._fitted.clear()
            cut = text
            while cut and fonts.paper.measure(cut + ("…" if cut != text else "")) > room:
                cut = cut[:-1]
            self._fitted[key] = cut if cut == text else cut + "…"
        return self._fitted[key]
