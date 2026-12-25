"""A table of products that can be searched, sorted, copied and opened in the store."""

import webbrowser
from tkinter import Menu, ttk

from inventario.catalog import fold
from inventario.ui import theme
from inventario.ui.theme import colors, px


class Table(ttk.Frame):
    """`columns`: {id: (title, width)}. A width below 1 is a share of the space that the others leave."""

    def __init__(self, master, columns, with_icons=False):
        super().__init__(master, style="Surface.TFrame")
        self.rows = []  # (values, address, icon)
        self.words = []  # what is being searched
        self.sorted_by, self.descending = None, False
        self.empty_text = ""
        self.on_count = lambda: None

        self.tree = ttk.Treeview(self, columns=list(columns), show="tree headings" if with_icons else "headings")
        self.fixed = px(130) if with_icons else 0
        self.tree.column("#0", width=self.fixed, stretch=False)
        self.shares = {}
        for name, (title, width) in columns.items():
            self.tree.heading(name, text=title, anchor="w", command=lambda n=name: self.sort(n))
            if width < 1:
                self.shares[name] = width
            else:
                self.fixed += px(width)
                self.tree.column(name, width=px(width), stretch=False)
        self.tree.bind("<Configure>", self._share_width)
        bar = ttk.Scrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y", pady=(px(2), px(4)), padx=(0, px(3)))
        self.tree.pack(side="left", fill="both", expand=True, padx=(px(10), 0), pady=(px(2), px(6)))
        self.message = ttk.Label(self, style="Surface.TLabel", justify="center", wraplength=px(380))

        self.menu = Menu(self, tearoff=False)
        self.menu.add_command(label="Abrir en la tienda", command=self.open)
        self.menu.add_command(label="Copiar", command=self.copy, accelerator="Ctrl+C")
        self.tree.bind("<Double-1>", lambda e: self.open() if self.tree.identify_row(e.y) else None)
        self.tree.bind("<Return>", lambda e: self.open())
        self.tree.bind("<Control-c>", lambda e: self.copy())
        self.tree.bind("<Control-a>", lambda e: self.tree.selection_set(self.tree.get_children()))
        self.tree.bind("<Button-3>", self._show_menu)
        self.bind("<<ThemeChanged>>", lambda e: self._paint())
        self._paint()

    def _paint(self):
        self.tree.tag_configure("odd", background=colors.stripe)
        self.menu.configure(
            bg=colors.raised,
            fg=colors.ink,
            activebackground=colors.selected,
            activeforeground=colors.ink,
            font=theme.fonts.body,
        )
        if self.rows:
            self.refresh()
        self._mark_order()

    def _share_width(self, event):
        for name, share in self.shares.items():
            self.tree.column(name, width=int((event.width - self.fixed) * share))

    # ── content ──

    def show(self, rows, empty_text=""):
        """`rows`: (values, address of the product, icon or None)."""
        self.rows, self.empty_text = rows, empty_text
        self.sorted_by, self.descending = None, False
        self._mark_order()
        self.refresh()

    def add_on_top(self, rows):
        """While the run goes on, what was just found goes first."""
        self.rows[:0] = rows
        for row in reversed(rows):
            if self._matches(row):
                self._insert(row, 0, len(self.rows))
        self._tell()

    def search(self, text):
        self.words = fold(text).split()
        self.refresh()

    @property
    def shown(self):
        return len(self.tree.get_children())

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(r for r in self.rows if self._matches(r)):
            self._insert(row, "end", i)
        self._tell()

    def _matches(self, row):
        if not self.words:
            return True
        text = fold(" ".join(row[0]))
        return all(word in text for word in self.words)

    def _insert(self, row, where, i):
        values, url, kind = row
        look = {}
        if kind:
            color = {"alta": colors.ok, "baja": colors.err, "modificado": colors.info}[kind]
            look = {"text": f"  {kind.capitalize()}", "image": theme.image(kind, 15, color)}
        self.tree.insert("", where, values=values, tags=("odd" if i % 2 else "even", url), **look)

    def _tell(self):
        self.on_count()
        if self.shown:
            self.message.place_forget()
        else:
            text = "Ningún artículo coincide con la búsqueda." if self.rows else self.empty_text
            self.message.configure(text=text)
            self.message.place(relx=0.5, rely=0.45, anchor="center")

    # ── order ──

    def sort(self, name):
        self.descending = name == self.sorted_by and not self.descending
        self.sorted_by = name
        index = list(self.tree["columns"]).index(name)
        self.rows.sort(key=lambda row: _natural(row[0][index]), reverse=self.descending)
        self._mark_order()
        self.refresh()

    def _mark_order(self):
        for name in self.tree["columns"]:
            arrow = theme.image("down" if self.descending else "up", 12, colors.muted) if name == self.sorted_by else ""
            self.tree.heading(name, image=arrow)

    # ── what can be done with a row ──

    def open(self):
        for item in self.tree.selection()[:5]:  # more would fill the browser with tabs
            webbrowser.open(self.tree.item(item, "tags")[1])

    def copy(self):
        """As a spreadsheet pastes it: a row per line and tabs between the columns."""
        lines = ["\t".join(map(str, self.tree.item(item, "values"))) for item in self.tree.selection()]
        if lines:
            self.clipboard_clear()
            self.clipboard_append("\n".join(lines))

    def _show_menu(self, event):
        if row := self.tree.identify_row(event.y):
            if row not in self.tree.selection():
                self.tree.selection_set(row)
            self.menu.tk_popup(event.x_root, event.y_root)


def _natural(text):
    """References that are numbers go by their value: 900 before 1000."""
    text = str(text)
    return (0, int(text), "") if text.isdecimal() else (1, 0, fold(text))
