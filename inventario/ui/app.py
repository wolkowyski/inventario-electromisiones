"""The window. It starts the run in another thread and draws what the run says in a queue."""

import json
import os
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import ImageTk

from inventario import catalog, export, system
from inventario.export import number, plural
from inventario.run import Run
from inventario.store import DEFAULT_URL, normalize_url
from inventario.ui import icons, theme
from inventario.ui.circuit import Circuit
from inventario.ui.meters import NOTHING, Meters, Speed, per_second
from inventario.ui.preview import Preview
from inventario.ui.settings import DEFAULT_WORKERS, MAX_WORKERS, Settings
from inventario.ui.splash import Splash
from inventario.ui.table import Table
from inventario.ui.theme import colors, px

CONFIG = os.path.join(os.path.expanduser("~"), ".inventario_electromisiones.json")
WHAT_IS_COUNTED = ("", "páginas", "fichas", "páginas")
# What the side says in each stage. How much there is of everything is in the instruments
STAGE_TEXTS = (
    ("Leyendo el menú", "De ahí salen todas las categorías de la tienda."),
    ("Leyendo los listados", "Cada página de cada categoría, con sus artículos y referencias."),
    (
        "Completando lo que falta",
        "Se buscan artículos fuera del menú y las referencias que no estaban en los listados.",
    ),
    ("Escribiendo los archivos", "El PDF, la planilla y los cambios."),
)
PREVIEW = "Vista previa del PDF"
SMALL = 720  # with less height than this, everything takes up less


def duration(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes}:{seconds:02d}"


def default_folder():
    home = os.path.expanduser("~")
    options = [os.path.join(home, name) for name in ("Desktop", "Escritorio", "Documents")]
    return next((path for path in options if os.path.isdir(path)), home)


def count_changes(changes):
    kinds = [c.kind for c in changes]
    return (
        f"{plural(kinds.count('alta'), 'alta', 'altas')}, {plural(kinds.count('baja'), 'baja', 'bajas')} y "
        f"{plural(kinds.count('modificado'), 'modificado', 'modificados')}"
    )


class App(tk.Tk):
    def __init__(self):
        system.sharp_letters()
        super().__init__()
        self.withdraw()
        self._read_config()
        theme.setup(self)
        theme.use(self, self.theme)
        self.title(export.NAME)
        self._icon = [ImageTk.PhotoImage(icons.logo(size)) for size in (64, 32, 16)]
        self.iconphoto(True, *self._icon)

        self.events, self.stop, self.thread = queue.SimpleQueue(), threading.Event(), None
        self.settings, self.small = None, None
        self.splash = Splash(self, export.NAME) if system.animations_allowed() else None
        self._loaded(0.3)
        self._build()
        self._place()
        self._loaded(0.6)
        self._load_folder()
        if not self.products.rows:
            self.tabs.select(self.preview)  # it shows what is going to come out better than an empty table
        self._loaded(1)
        self.bind("<Control-f>", lambda e: self.search.focus_set())
        self.bind_class("TButton", "<Return>", lambda e: e.widget.invoke())  # by itself only the space bar works
        self.bind("<<ThemeChanged>>", lambda e: self._repaint() if e.widget is self else None)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._write_log(f"Listo. Elegí la carpeta y tocá «{self.b_main.cget('text')}»")
        self._open()
        self._poll()

    @property
    def running(self):
        return self.thread is not None

    # ── what the program remembers ──

    def _read_config(self):
        saved = catalog.load(CONFIG)
        self.theme = saved.get("tema")
        if self.theme not in theme.PALETTES:
            self.theme = "oscuro" if system.prefers_dark() else "claro"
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
        height = min(px(810), self.winfo_screenheight() - px(90))
        x, y = (self.winfo_screenwidth() - width) // 2, (self.winfo_screenheight() - px(60) - height) // 2
        self.geometry(f"{width}x{height}+{x}+{max(0, y)}")
        self.minsize(min(width, px(920)), min(height, px(560)))
        self._fit(height)

    def _loaded(self, part):
        if self.splash:
            self.splash.load(part)

    def _open(self):
        """The window appears little by little, and its panel is tested with the current that goes along it."""
        if self.splash:
            self.attributes("-alpha", 0.0)
        self.deiconify()
        if self.splash:
            self._appear(0.0)
            self.splash.leave()
            self.circuit.test()

    def _appear(self, alpha):
        alpha = min(1.0, alpha + 0.12)
        self.attributes("-alpha", alpha)
        if alpha < 1:
            self.after(16, self._appear, alpha)

    def _build(self):
        self.header = ttk.Frame(self)
        self._logo = ImageTk.PhotoImage(icons.logo(px(42)))
        ttk.Label(self.header, image=self._logo).pack(side="left", padx=(0, px(14)))
        titles = ttk.Frame(self.header)
        titles.pack(side="left")
        ttk.Label(titles, text=export.NAME, style="Name.TLabel").pack(anchor="w")
        ttk.Label(titles, text="Catálogo web → PDF y CSV con referencias", style="Small.TLabel").pack(anchor="w")
        self.b_settings = ttk.Button(
            self.header, text="Configuración", style="Quiet.TButton", command=self.open_settings
        )
        self.b_settings.pack(side="right")
        self.b_theme = ttk.Button(self.header, style="Quiet.TButton", command=self.toggle_theme)
        self.b_theme.pack(side="right")
        self.meters = Meters(self)
        self.panel = ttk.Frame(self, style="Card.TFrame")
        self.circuit = Circuit(self.panel)
        self.circuit.pack(fill="x")

        self.body = body = ttk.Frame(self)
        self.header.pack(fill="x", padx=(px(24), px(16)))
        self.meters.pack(fill="x", padx=px(24))
        self.panel.pack(fill="x", padx=px(24))
        body.pack(fill="both", expand=True, padx=px(24))
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self._build_side(body).grid(row=0, column=0, sticky="nsew", padx=(0, px(24)))
        self._build_tabs(body).grid(row=0, column=1, sticky="nsew")
        self._repaint()
        self.bind("<Configure>", lambda e: self._fit(e.height) if e.widget is self else None)

    def _fit(self, height):
        """With the zoom of a laptop there is little height: the same things, closer together."""
        small = height < px(SMALL)
        if small == self.small:
            return
        self.small = small
        self.header.pack_configure(pady=(px(8), px(6)) if small else (px(16), px(12)))
        self.meters.fit(small)
        self.circuit.fit(small)
        self.panel.pack_configure(pady=(px(8), px(8)) if small else (px(10), px(14)))
        self.circuit.pack_configure(padx=px(16), pady=(px(4), px(5)) if small else (px(10), px(9)))
        self.body.pack_configure(pady=(0, px(10) if small else px(18)))
        self.detail.pack_configure(pady=(px(3), px(8)) if small else (px(6), px(18)))
        self._place_other()
        self._place_files()

    def _build_side(self, master):
        side = ttk.Frame(master, width=px(248))
        side.pack_propagate(False)
        self.heading = ttk.Label(side, style="Title.TLabel", wraplength=px(246))
        self.heading.pack(anchor="w", pady=(px(6), 0))
        self.detail = ttk.Label(side, wraplength=px(246))
        self.detail.pack(anchor="w", pady=(px(6), px(18)))
        actions = ttk.Frame(side)
        actions.pack(fill="x")
        actions.columnconfigure((0, 1), weight=1)
        self.b_main = ttk.Button(actions, style="Primary.TButton", command=self.start)
        self.b_other = ttk.Button(actions, style="Secondary.TButton")

        files = ttk.Frame(side)
        files.pack(side="bottom", fill="x")
        ttk.Label(files, text="Carpeta", style="Strong.TLabel").grid(row=0, column=0, sticky="w")
        self.b_change = ttk.Button(files, text="Cambiar", style="Quiet.TButton", command=self.choose_folder)
        self.b_change.grid(row=0, column=1, sticky="e")
        self.l_folder = ttk.Label(files, style="Small.TLabel")
        self.l_folder.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, px(6)))
        files.columnconfigure((0, 1), weight=1)
        self.b_files = {}
        for icon, name in (
            ("pdf", export.PDF_FILE),
            ("sheet", export.CSV_FILE),
            ("changes", export.CHANGES_FILE),
            ("folder", ""),
        ):
            button = ttk.Button(files, style="Quiet.TButton", compound="left", command=lambda n=name: self.open_file(n))
            self.b_files[icon] = button, name
        return side

    def _place_files(self):
        """One below the other, or two by two with a shorter name."""
        texts = {
            "pdf": ("Abrir el PDF", "PDF"),
            "sheet": ("Abrir la planilla", "Planilla"),
            "changes": ("Abrir los cambios", "Cambios"),
            "folder": ("Abrir la carpeta", "Carpeta"),
        }
        for i, (icon, (button, _)) in enumerate(self.b_files.items()):
            button.configure(text=f"  {texts[icon][self.small]}")
            if self.small:
                button.grid(row=2 + i // 2, column=i % 2, columnspan=1, sticky="ew")
            else:
                button.grid(row=2 + i, column=0, columnspan=2, sticky="ew")

    def _place_other(self):
        """The second button goes below the main one, or next to it."""
        there = bool(self.b_other.cget("text"))
        beside = self.small and there
        self.b_main.grid(row=0, column=0, columnspan=1 if beside else 2, sticky="nsew")
        if beside:
            self.b_other.grid(row=0, column=1, sticky="nsew", padx=(px(6), 0), pady=0)
        elif there:
            self.b_other.grid(row=1, column=0, columnspan=2, sticky="ew", padx=0, pady=(px(8), 0))
        else:
            self.b_other.grid_forget()

    def _build_tabs(self, master):
        area = ttk.Frame(master)
        self.hint = ttk.Label(area, style="Small.TLabel")
        self.hint.pack(side="bottom", anchor="w", pady=(px(8), 0))
        self.tabs = ttk.Notebook(area)
        self.tabs.pack(fill="both", expand=True)
        self.products = Table(self.tabs, {"code": ("Referencia", 130), "name": ("Artículo", 0.99)})
        self.preview = Preview(self.tabs)
        self.preview.on_change = self._tell_counts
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
        for tab, text in (
            (self.products, "Artículos"),
            (self.preview, ""),
            (self.changes, "Cambios"),
            (log, "Registro"),
        ):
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
        area.bind("<Configure>", lambda e: self._fit_tabs(e.width))
        return area

    def _fit_tabs(self, width):
        """The names of the tabs and the search share a line: with less room, they say the same in fewer words."""
        used = sum(theme.fonts.strong.measure(self.tabs.tab(tab, "text")) + px(33) for tab in (0, 2, 3))
        for name, label, letters in (
            (PREVIEW, "Buscar", 22),
            (PREVIEW, "", 16),
            ("Vista previa", "", 16),
            ("Vista previa", "", 10),
            ("PDF", "", 12),
        ):
            used_now = used + theme.fonts.strong.measure(name) + px(33)
            search = theme.fonts.body.measure(label + "0" * letters) + px(62)
            if used_now + search < width:
                break
        self._name_tab(self.preview, name)
        if letters != self.search.cget("width") or label != self.l_search.cget("text"):
            self.l_search.configure(text=label)
            self.search.configure(width=letters)

    def _name_tab(self, tab, name):
        if name != self.tabs.tab(tab, "text"):  # Tk draws everything again even if it is the same
            self.tabs.tab(tab, text=name)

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

    def _load_folder(self, cut=False):
        """Opens with the last inventory of the folder, ready to search in it. After a cut run it shows it again,
        without hiding where it was cut."""
        self.l_folder.configure(text=self._short(self.folder))
        if not cut:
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
        if cut:
            self._read_meters(products, self.errors, time.monotonic() - self.started)
        else:
            self._read_meters(products)

    def _read_meters(self, products, errors=0, seconds=0, finished=False):
        """What the instruments mark when there is no run."""
        missing = sum(not p["codigo"] for p in products)
        note = f"{number(missing)} sin referencia" if missing else "Todos con referencia"
        self.meters.products.count(len(products), note if products else "Todavía ninguno")
        if finished and seconds:
            self.meters.speed.text(per_second(len(products) / seconds), "Artículos por segundo, en promedio")
        else:
            self.meters.speed.text(NOTHING, "Páginas por segundo")
        ended = f"{'Terminó' if finished else 'Se cortó'} a las {time.strftime('%H:%M')}" if seconds else "Sin empezar"
        self.meters.time.text(duration(seconds), ended, "Good" if finished else "")
        text = "Páginas sin respuesta" if errors or not finished else "Respondieron todas las páginas"
        self.meters.errors.text(number(errors), text, "Bad" if errors else "")

    def _say_inventory(self, products, changes, text, state="Muted"):
        if missing := sum(not p["codigo"] for p in products):
            text += f" Hay {number(missing)} sin referencia."
        if changes:
            text += f"\n{count_changes(changes)}."
        self._say(plural(len(products), "artículo", "artículos"), text, state)

    def _show_products(self, products):
        rows = [((p["codigo"] or export.NO_CODE, p["nombre"]), p["url"], None) for p in products]
        self.products.show(rows, "Acá van a aparecer los artículos, para buscarlos y ordenarlos.")
        if products:
            self.preview.ready(products)
        else:
            self.preview.empty("Acá se ve cómo se arma el PDF cuando empieza la lectura.")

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
        self.b_other.configure(text=other or "", command=other_command or "")
        self._place_other()

    def _tell_counts(self):
        for table, name in ((self.products, "Artículos"), (self.changes, "Cambios")):
            self._name_tab(table, f"{name}  {number(len(table.rows))}" if table.rows else name)
        self._fit_tabs(self.tabs.winfo_width())
        table = {0: self.products, 2: self.changes}.get(self.tabs.index("current"))
        if self.tabs.index("current") == 1:
            text = self.preview.caption
        elif table and table.words and table.rows:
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
        self.use_theme("oscuro" if self.theme == "claro" else "claro")

    def use_theme(self, name):
        self.theme = name
        theme.use(self, name)
        self._save_config()

    def open_settings(self):
        self.settings = Settings(self, self.url, self.workers, self._save_settings, self.use_theme, self.running)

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
            system.open_file(os.path.join(self.folder, name))
        except OSError as e:
            self._write_log(f"No pude abrirlo: {e}", "err")

    def _search_soon(self):
        """Waits until the person stops typing: filling the table with every letter would be slow."""
        if self._searching:
            self.after_cancel(self._searching)
        self._searching = self.after(120, self._search_now)

    def _search_now(self):
        self._searching = None
        for content in (self.products, self.preview, self.changes):
            content.search(self.query.get())

    def start(self, resume=False):
        self.stop = threading.Event()  # a new one: the threads of a cancelled run may still be ending
        self.started, self.stage = time.monotonic(), 0
        self.errors = 0
        self._begin_stage()
        what = self.folder, self.url, self.events, self.workers, resume, self.stop
        self.thread = threading.Thread(target=lambda: Run(*what).start(), daemon=True)
        self.circuit.reset()
        self.query.set("")
        if self.tabs.index("current") > 1:  # the articles and the preview are the ones that fill up
            self.tabs.select(self.products)
        self.products.show([], "Esperando los primeros artículos…")
        self.preview.empty("Esperando los primeros artículos…")
        self.changes.show([], "Los cambios aparecen cuando termina.")
        self._say(*STAGE_TEXTS[0])
        self.meters.products.text("0", "Encontrados hasta ahora")
        self.meters.speed.reset()
        self.meters.errors.text("0", "Páginas sin respuesta")
        self._tell_time()
        self._buttons("Cancelar", self.cancel, style="Secondary")
        for button in (self.b_main, self.b_change):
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
            if self.running:
                self._tell_time()
            self.meters.tick()
            self.after(40, self._poll)

    def _begin_stage(self):
        self.stage_started = time.monotonic()
        self.done, self.total, self.speed = 0, 0, Speed(self.stage_started)

    def _tell_time(self):
        """The clock and the speed go on by themselves, also when the store asks for a pause."""
        now = time.monotonic()
        left, speed_note = "", f"{WHAT_IS_COUNTED[self.stage] or 'páginas'} por segundo".capitalize()
        if self.done:
            if self.meters.speed.is_time(now):
                measured = now - self.stage_started > 1  # before that there is little to measure
                self.meters.speed.add(now, self.speed.at(now), speed_note, measured)
            if now - self.stage_started > 3 and self.done < self.total:
                spent = self.last_done - self.stage_started
                left = f"A esta etapa le falta {duration(spent / self.done * (self.total - self.done) + 1)}"
        else:
            self.meters.speed.text(NOTHING, speed_note)
        self.meters.time.text(duration(now - self.started), left or "Desde que empezó")
        doing = STAGE_TEXTS[self.stage][1]
        if self.small and left:  # there the instruments have no notes
            doing += f"\n{left}"
        if doing != self.detail.cget("text"):
            self.detail.configure(text=doing)

    def _on_log(self, level, text):
        self._write_log(text, level)

    def _on_stage(self, index):
        self.stage = index
        self._begin_stage()
        self.circuit.start(index)
        self._say(*STAGE_TEXTS[index])

    def _on_stage_done(self, index, text):
        self.circuit.finish_stage(index, text)
        self._write_log(text, "ok")

    def _on_progress(self, done, total, products, errors, new):
        self.circuit.progress(done, total, f"{number(done)} de {number(total)} {WHAT_IS_COUNTED[self.stage]}")
        self.done, self.total, self.last_done = done, total, time.monotonic()
        self.errors = errors
        self.speed.add(self.last_done, done)
        self.meters.products.count(products, "Encontrados hasta ahora")
        self.meters.errors.text(number(errors), "Páginas sin respuesta", "Bad" if errors else "")
        if self.stage == 3:
            self.preview.writing(done, total, new, products)
        else:
            self.preview.reading(new, products)
            self.products.add_on_top([((p["codigo"] or "…", p["nombre"]), p["url"], None) for p in new])

    def _on_done(self, r):
        self._finish(True)
        self._show_products(r.products)
        self._show_changes(r.changes)
        text = f"Listo en {duration(r.seconds)}."
        if not r.complete:
            text += f" {plural(len(r.errors), 'página no respondió', 'páginas no respondieron')}: puede faltar algo."
        self._say_inventory(r.products, r.changes, text, "Muted" if r.complete else "warn")
        self._buttons("Actualizar inventario", self.start)
        self._read_meters(r.products, len(r.errors), r.seconds, finished=True)
        self._log_result(r)
        self.bell()

    def _log_result(self, r):
        for error in r.errors:
            self._write_log(f"No respondió: {error}", "warn")
        if missing := sum(not p["codigo"] for p in r.products):
            self._write_log(f"{number(missing)} sin referencia: salen como {export.NO_CODE}", "warn")
        if r.compared:
            self._write_log(f"Contra el inventario anterior: {count_changes(r.changes)}")
        self._write_log(f"Listo: {number(len(r.products))} artículos en {duration(r.seconds)}", "ok")

    def _on_cancelled(self, products):
        self._cut("Cancelado", "Cancelado", f"Se llegaron a leer {number(products)} artículos.", "Muted")

    def _on_error(self, text):
        self._cut("Se cortó acá", "No se pudo terminar", text, "err")
        self.bell()

    def _cut(self, where, heading, text, state):
        self._finish(False, where)
        self._load_folder(cut=True)
        self._say(heading, text, state)
        self._write_log(text, "err" if state == "err" else "warn")

    def _finish(self, ok, text=""):
        self.thread = None
        self.circuit.end(ok, text)
        self.b_change.state(["!disabled"])
        if self.settings and self.settings.winfo_exists():
            self.settings.lock(False)
        self._refresh_files()


def main():
    App().mainloop()
