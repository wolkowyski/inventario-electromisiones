"""The window. It starts the run in another thread and draws what the run says in a queue."""

import ctypes
import json
import os
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import ImageTk

from inventario import catalog, export
from inventario.run import Run, number, plural
from inventario.store import DEFAULT_URL, normalize_url
from inventario.ui import icons, theme
from inventario.ui.circuit import Circuit
from inventario.ui.settings import DEFAULT_WORKERS, MAX_WORKERS, Settings
from inventario.ui.table import Table
from inventario.ui.theme import colors, px

CONFIG = os.path.join(os.path.expanduser("~"), ".inventario_electromisiones.json")
WHAT_IS_COUNTED = ("", "páginas", "fichas", "páginas")


def duration(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes}:{seconds:02d}"


def default_folder():
    home = os.path.expanduser("~")
    options = [os.path.join(home, name) for name in ("Desktop", "Escritorio", "Documents")]
    return next((path for path in options if os.path.isdir(path)), home)


class App(tk.Tk):
    def __init__(self):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
        super().__init__()
        self.withdraw()
        self._read_config()
        theme.setup(self)
        theme.use(self, self.theme)
        self.title("Inventario Electro Misiones")
        self._icon = [ImageTk.PhotoImage(icons.logo(size)) for size in (64, 32, 16)]
        self.iconphoto(True, *self._icon)

        self.events, self.stop, self.thread = queue.SimpleQueue(), threading.Event(), None
        self._build()
        self._place()
        self._load_folder()
        self.bind("<Control-f>", lambda e: self.search.focus_set())
        self.bind_class("TButton", "<Return>", lambda e: e.widget.invoke())  # by itself only the space bar works
        self.bind("<<ThemeChanged>>", lambda e: self._repaint() if e.widget is self else None)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.deiconify()
        self._poll()

    @property
    def running(self):
        return self.thread is not None

    # ── what the program remembers ──

    def _read_config(self):
        saved = catalog.load(CONFIG)
        self.theme = saved.get("tema")
        if self.theme not in theme.PALETTES:
            self.theme = "oscuro" if theme.prefers_dark() else "claro"
        self.url = normalize_url(str(saved.get("url") or "")) or DEFAULT_URL
        workers = saved.get("workers")
        self.workers = min(MAX_WORKERS, max(1, workers)) if isinstance(workers, int) else DEFAULT_WORKERS
        folder = str(saved.get("carpeta") or "")
        self.folder = folder if os.path.isdir(folder) else default_folder()

    def _save_config(self):
        data = {"tema": self.theme, "carpeta": self.folder, "workers": self.workers, "url": self.url}
        try:
            with open(CONFIG, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except OSError:
            pass  # it is only a convenience

    # ── layout ──

    def _place(self):
        """In the middle, and never bigger than the screen: with the zoom of a laptop there is little left."""
        width = min(px(1140), self.winfo_screenwidth() - px(40))
        height = min(px(760), self.winfo_screenheight() - px(90))
        x, y = (self.winfo_screenwidth() - width) // 2, (self.winfo_screenheight() - px(60) - height) // 2
        self.geometry(f"{width}x{height}+{x}+{max(0, y)}")
        self.minsize(min(width, px(920)), min(height, px(560)))

    def _build(self):
        header = ttk.Frame(self, padding=(px(24), px(16), px(16), px(10)))
        header.pack(fill="x")
        self._logo = ImageTk.PhotoImage(icons.logo(px(34)))
        ttk.Label(header, image=self._logo).pack(side="left")
        ttk.Label(header, text="Inventario Electro Misiones", style="Title.TLabel").pack(side="left", padx=px(12))
        self.b_settings = ttk.Button(header, text="Configuración", style="Quiet.TButton", command=self.open_settings)
        self.b_settings.pack(side="right")
        self.b_theme = ttk.Button(header, style="Quiet.TButton", command=self.toggle_theme)
        self.b_theme.pack(side="right")

        self.circuit = Circuit(self)
        self.circuit.pack(fill="x", padx=px(24), pady=(px(6), px(8)))

        body = ttk.Frame(self, padding=(px(24), px(8), px(24), px(20)))
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self._build_side(body).grid(row=0, column=0, sticky="nsew", padx=(0, px(24)))
        self._build_tabs(body).grid(row=0, column=1, sticky="nsew")
        self._repaint()

    def _build_side(self, master):
        side = ttk.Frame(master, width=px(248))
        side.pack_propagate(False)
        self.heading = ttk.Label(side, style="Title.TLabel", wraplength=px(246))
        self.heading.pack(anchor="w", pady=(px(6), 0))
        self.detail = ttk.Label(side, wraplength=px(246))
        self.detail.pack(anchor="w", pady=(px(6), px(18)))
        self.b_main = ttk.Button(side, style="Primary.TButton", command=self.start)
        self.b_main.pack(fill="x")
        self.b_other = ttk.Button(side, style="Secondary.TButton")

        files = ttk.Frame(side)
        files.pack(side="bottom", fill="x")
        ttk.Label(files, text="Carpeta", style="Strong.TLabel").grid(row=0, column=0, sticky="w")
        self.b_change = ttk.Button(files, text="Cambiar", style="Quiet.TButton", command=self.choose_folder)
        self.b_change.grid(row=0, column=1, sticky="e")
        self.l_folder = ttk.Label(files, style="Small.TLabel")
        self.l_folder.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, px(8)))
        files.columnconfigure(0, weight=1)
        self.b_files = {}
        for i, (icon, text, name) in enumerate(
            (
                ("pdf", "Abrir el PDF", export.PDF_FILE),
                ("sheet", "Abrir la planilla", export.CSV_FILE),
                ("changes", "Abrir los cambios", export.CHANGES_FILE),
                ("folder", "Abrir la carpeta", ""),
            )
        ):
            button = ttk.Button(
                files,
                text=f"  {text}",
                style="Quiet.TButton",
                compound="left",
                command=lambda n=name: self.open_file(n),
            )
            button.grid(row=2 + i, column=0, columnspan=2, sticky="ew")
            self.b_files[icon] = (button, name)
        return side

    def _build_tabs(self, master):
        area = ttk.Frame(master)
        self.hint = ttk.Label(area, style="Small.TLabel")
        self.hint.pack(side="bottom", anchor="w", pady=(px(8), 0))
        self.tabs = ttk.Notebook(area)
        self.tabs.pack(fill="both", expand=True)
        self.products = Table(self.tabs, {"code": ("Referencia", 130), "name": ("Artículo", 0.99)})
        self.changes = Table(
            self.tabs,
            {"code": ("Referencia", 100), "name": ("Artículo", 0.58), "before": ("Antes", 0.42)},
            with_icons=True,
        )
        log = ttk.Frame(self.tabs, style="Surface.TFrame", padding=(px(16), px(12), px(4), px(12)))
        self.log = tk.Text(
            log, bd=0, highlightthickness=0, wrap="word", state="disabled", font=theme.fonts.body, height=4
        )
        bar = ttk.Scrollbar(log, command=self.log.yview)
        self.log.configure(yscrollcommand=bar.set, spacing1=px(3), spacing3=px(3))
        bar.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)
        for tab, text in ((self.products, "Artículos"), (self.changes, "Cambios"), (log, "Registro")):
            self.tabs.add(tab, text=text)
        self.products.on_count = self.changes.on_count = self._tell_counts
        self.tabs.bind("<<NotebookTabChanged>>", lambda e: self._tell_counts())

        finder = ttk.Frame(area)
        finder.place(relx=1.0, y=0, anchor="ne")
        self.l_search = ttk.Label(finder, text="Buscar", style="Muted.TLabel", compound="left")
        self.l_search.pack(side="left", padx=(0, px(8)))
        self.query = tk.StringVar()
        self.query.trace_add("write", lambda *_: self._search_soon())
        self.search = ttk.Entry(finder, textvariable=self.query, width=22, font=theme.fonts.body)
        self.search.pack(side="left")
        self.search.bind("<Escape>", lambda e: self.query.set(""))
        self._searching = None
        return area

    def _repaint(self):
        """The icons and the widgets that are not ttk."""
        self.b_theme.configure(
            image=theme.button_image("moon" if self.theme == "claro" else "sun"),
            text="Tema oscuro" if self.theme == "claro" else "Tema claro",
            compound="left",
        )
        self.b_settings.configure(image=theme.button_image("settings"), compound="left")
        self.l_search.configure(image=theme.image("search", 16, colors.muted))
        self.log.configure(
            bg=colors.surface, fg=colors.ink, selectbackground=colors.selected, selectforeground=colors.ink
        )
        for tag in ("ok", "warn", "err", "muted"):
            self.log.tag_configure(tag, foreground=getattr(colors, tag))
        self._refresh_files()

    # ── what is in the folder ──

    def _load_folder(self):
        """Opens with the last inventory of the folder, ready to search in it."""
        self.l_folder.configure(text=self._short(self.folder))
        self.circuit.reset()
        previous = catalog.Previous.load(self.folder, self.url)
        unfinished = catalog.Progress.load(self.folder, self.url)
        known = previous.products or unfinished.products
        products = sorted(known.values(), key=lambda p: catalog.fold(p["nombre"]))
        self._show_products(products)
        changes = export.read_changes(os.path.join(self.folder, export.CHANGES_FILE)) if previous.products else []
        self._show_changes(changes)

        date = time.strftime("%d/%m/%Y", time.localtime(previous.date))
        if unfinished.products:
            when = time.strftime("%d/%m a las %H:%M", time.localtime(unfinished.date))
            self._say(
                "Quedó una lectura sin terminar",
                f"Es del {when} y tiene {number(len(unfinished.products))} artículos. Podés seguir desde ahí.",
            )
            self._buttons("Retomar", lambda: self.start(resume=True), "Empezar de cero", self.start)
        elif products:
            self._say_inventory(products, changes, f"Son del {date}.")
            self._buttons("Actualizar inventario", self.start)
        else:
            self._say(
                "Todavía no hay un inventario acá",
                "Se lee el catálogo de la tienda y quedan un PDF para imprimir y una planilla para Excel.",
            )
            self._buttons("Generar inventario", self.start)
        self._refresh_files()

    def _say_inventory(self, products, changes, text, state="Muted"):
        if missing := sum(not p["codigo"] for p in products):
            text += f" Hay {number(missing)} sin referencia."
        if changes:
            kinds = [c.kind for c in changes]
            text += (
                f"\n{plural(kinds.count('alta'), 'alta', 'altas')}, {plural(kinds.count('baja'), 'baja', 'bajas')} y "
                f"{plural(kinds.count('modificado'), 'modificado', 'modificados')}."
            )
        self._say(plural(len(products), "artículo", "artículos"), text, state)

    def _show_products(self, products):
        rows = [((p["codigo"] or export.NO_CODE, p["nombre"]), p["url"], None) for p in products]
        self.products.show(rows, "Acá van a aparecer los artículos, para buscarlos y ordenarlos.")

    def _show_changes(self, changes):
        rows = []
        for c in changes:
            p, before = c.product, ""
            if c.kind == "modificado":
                old, new = c.before, c.after
                before = ", ".join(old[key] or export.NO_CODE for key in ("codigo", "nombre") if old[key] != new[key])
            rows.append(((p["codigo"] or export.NO_CODE, p["nombre"], before), p["url"], c.kind))
        empty = (
            "No cambió nada desde el inventario anterior."
            if os.path.exists(os.path.join(self.folder, export.CHANGES_FILE))
            else "A partir del segundo inventario de esta carpeta, acá vas a ver qué entró, qué salió y qué cambió."
        )
        self.changes.show(rows, empty)

    def _refresh_files(self):
        for icon, (button, name) in self.b_files.items():
            there = os.path.exists(os.path.join(self.folder, name)) and not (self.running and name)
            button.configure(image=theme.button_image(icon))
            button.state(["!disabled" if there else "disabled"])

    # ── texts and buttons ──

    def _say(self, heading, detail, state="Muted"):
        self.heading.configure(text=heading)
        self.detail.configure(text=detail, style=f"{state}.TLabel")

    def _buttons(self, text, command, other=None, other_command=None, style="Primary"):
        self.b_main.configure(text=text, command=command, style=f"{style}.TButton")
        self.b_main.state(["!disabled"])
        if other:
            self.b_other.configure(text=other, command=other_command)
            self.b_other.pack(fill="x", pady=(px(8), 0), after=self.b_main)
        else:
            self.b_other.pack_forget()

    def _tell_counts(self):
        for table, name in ((self.products, "Artículos"), (self.changes, "Cambios")):
            self.tabs.tab(table, text=f"{name}  {number(len(table.rows))}" if table.rows else name)
        table = {0: self.products, 1: self.changes}.get(self.tabs.index("current"))
        if table and table.words and table.rows:
            text = f"{number(table.shown)} de {number(len(table.rows))} coinciden con la búsqueda. Esc la borra."
        elif table and table.rows:
            text = "Doble clic abre el artículo en la tienda. Ctrl + C copia las filas elegidas."
        else:
            text = ""
        self.hint.configure(text=text)

    def _short(self, path):
        """Cuts the beginning of a long path: what matters is the end."""
        room, text = px(240), path
        while theme.fonts.small.measure(text) > room and len(text) > 4:
            text = "…" + text[2:]
        return text

    def _write_log(self, text, level="info"):
        self.log.configure(state="normal")
        self.log.insert("end", time.strftime("%H:%M:%S   "), "muted")
        self.log.insert("end", text + "\n", level)
        self.log.see("end")
        self.log.configure(state="disabled")

    # ── what the person does ──

    def toggle_theme(self):
        self.theme = "oscuro" if self.theme == "claro" else "claro"
        theme.use(self, self.theme)
        self._save_config()

    def open_settings(self):
        Settings(self, self.url, self.workers, self._save_settings)

    def _save_settings(self, url, workers):
        self.url, self.workers = url, workers
        self._save_config()
        self._load_folder()

    def choose_folder(self):
        folder = filedialog.askdirectory(parent=self, initialdir=self.folder)
        if folder:
            self.folder = os.path.normpath(folder)
            self._save_config()
            self._load_folder()

    def open_file(self, name):
        try:
            os.startfile(os.path.join(self.folder, name))
        except (AttributeError, OSError) as e:
            self._write_log(f"No pude abrirlo: {e}", "err")

    def _search_soon(self):
        """Waits until the person stops typing: filling the table with every letter would be slow."""
        if self._searching:
            self.after_cancel(self._searching)
        self._searching = self.after(120, self._search_now)

    def _search_now(self):
        self._searching = None
        for table in (self.products, self.changes):
            table.search(self.query.get())

    def start(self, resume=False):
        self.stop = threading.Event()  # a new one: the threads of a cancelled run may still be ending
        self.started = self.stage_started = time.monotonic()
        self.stage = 0
        run = Run(self.folder, self.url, self.events, self.workers, resume, self.stop)
        self.thread = threading.Thread(target=run.start, daemon=True)
        self.circuit.reset()
        self.query.set("")
        self.tabs.select(self.products)
        self.products.show([], "Esperando los primeros artículos…")
        self.changes.show([], "Los cambios aparecen cuando termina.")
        self._say("Leyendo la tienda", "Buscando las categorías en el menú.")
        self._buttons("Cancelar", self.cancel, style="Secondary")
        for button in (self.b_main, self.b_settings, self.b_change):
            button.state(["disabled"])
        # It takes the place of the button that starts: a double click cannot start and cancel
        self.after(700, lambda: self.b_main.state(["!disabled"]))
        self._refresh_files()
        self._write_log(f"Empieza la lectura de {self.url}, con {self.workers} pedidos a la vez")
        self.thread.start()

    def cancel(self):
        self.stop.set()
        self.b_main.configure(text="Cancelando…")
        self.b_main.state(["disabled"])

    def close(self):
        """If there is a run, waits for it to save what it read."""
        self.withdraw()
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=5)
        os._exit(0)  # without waiting for the requests that are still open

    # ── what the run says ──

    def _poll(self):
        try:
            while True:
                kind, *values = self.events.get_nowait()
                getattr(self, f"_on_{kind}")(*values)
        except queue.Empty:
            pass
        finally:
            self.after(40, self._poll)

    def _on_log(self, level, text):
        self._write_log(text, level)

    def _on_stage(self, index):
        self.stage, self.stage_started = index, time.monotonic()
        self.circuit.start(index)

    def _on_stage_done(self, index, text):
        self.circuit.finish_stage(index, text)
        self._write_log(text, "ok")

    def _on_progress(self, done, total, products, errors, new):
        self.circuit.progress(done, total, f"{number(done)} de {number(total)} {WHAT_IS_COUNTED[self.stage]}")
        elapsed = time.monotonic() - self.stage_started
        text = f"Leyendo la tienda, van {duration(time.monotonic() - self.started)}"
        if elapsed > 3 and done < total:
            text += f"\nA esta etapa le falta {duration(elapsed / done * (total - done) + 1)}"
        if errors:
            text += f"\n{plural(errors, 'página no respondió', 'páginas no respondieron')}"
        self._say(plural(products, "artículo", "artículos"), text)
        self.products.add_on_top([((p["codigo"] or "…", p["nombre"] or "…"), p["url"], None) for p in new])

    def _on_done(self, r):
        self._finish(True)
        self._show_products(r.products)
        self._show_changes(r.changes)
        text = f"Listo en {duration(r.seconds)}."
        if not r.complete:
            text += f" {plural(len(r.errors), 'página no respondió', 'páginas no respondieron')}: puede faltar algo."
        self._say_inventory(r.products, r.changes, text, "Muted" if r.complete else "warn")
        self._buttons("Actualizar inventario", self.start)
        for error in r.errors:
            self._write_log(f"No respondió: {error}", "warn")
        self._write_log(f"Listo: {number(len(r.products))} artículos en {duration(r.seconds)}", "ok")
        self.bell()

    def _on_cancelled(self, products):
        self._finish(False, "Cancelado")
        self._load_folder_after("Cancelado", "Muted", f"Se llegaron a leer {number(products)} artículos.")

    def _on_error(self, text):
        self._finish(False, "Se cortó acá")
        self._load_folder_after("No se pudo terminar", "err", text)
        self.bell()

    def _load_folder_after(self, heading, state, text):
        """After a cut run it shows again what there was, without hiding where it was cut."""
        circuit = self.circuit
        details, stage = list(circuit.details), circuit.stage
        self._load_folder()
        circuit.details, circuit.stage, circuit.cut = details, stage, True
        circuit.draw()
        self._say(heading, text, state)
        self._write_log(text, "err" if state == "err" else "warn")

    def _finish(self, ok, text=""):
        self.thread = None
        self.circuit.end(ok, text)
        for button in (self.b_settings, self.b_change):
            button.state(["!disabled"])
        self._refresh_files()


def main():
    App().mainloop()
