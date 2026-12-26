"""The settings: the theme, which store to read and how many requests to make at a time."""

import queue
import threading
import tkinter as tk
from tkinter import ttk

from inventario import system
from inventario.store import DEFAULT_URL, Store, normalize_url
from inventario.ui import theme
from inventario.ui.theme import colors, px

MAX_WORKERS, DEFAULT_WORKERS = 16, 8
LOCKED = "Hay una lectura en curso: esto se puede cambiar cuando termine."


class Settings(tk.Toplevel):
    """`locked`: there is a run, which goes on with the connection it started with. The theme changes at once."""

    def __init__(self, master, url, workers, on_save, on_theme, locked=False):
        super().__init__(master, bg=colors.ground)
        self.withdraw()
        self.title("Configuración")
        self.resizable(False, False)
        self.transient(master)
        self.on_save = on_save
        self.url, self.workers = tk.StringVar(value=url), tk.IntVar(value=workers)
        self.theme = tk.StringVar(value=master.theme)

        body = ttk.Frame(self, padding=px(24))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        ttk.Label(body, text="Configuración", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, px(14))
        )
        self._section(body, 1, "APARIENCIA")
        ttk.Label(body, text="Tema", style="Strong.TLabel").grid(row=2, column=0, sticky="w")
        themes, self.choices = ttk.Frame(body), []
        themes.grid(row=2, column=1, sticky="e")
        for i, name in enumerate(theme.PALETTES):
            choice = ttk.Radiobutton(
                themes, text=name.capitalize(), value=name, variable=self.theme, style="Choice.TRadiobutton",
                command=lambda: on_theme(self.theme.get()),
            )  # fmt: skip
            choice.grid(row=0, column=i, padx=(px(4) if i else 0, 0))
            self.choices.append(choice)

        self._section(body, 3, "CONEXIÓN", above=px(20))
        self._connection(body)

        foot = ttk.Frame(body)
        foot.grid(row=9, column=0, columnspan=2, sticky="ew")
        self.b_reset = ttk.Button(foot, text="Restablecer", style="Quiet.TButton", command=self._reset)
        self.b_reset.pack(side="left")
        ttk.Button(foot, text="Guardar", style="Primary.TButton", command=self._save).pack(side="right")
        ttk.Button(foot, text="Cancelar", style="Secondary.TButton", command=self.destroy).pack(
            side="right", padx=px(8), fill="y"
        )
        self.lock(locked)

        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<<ThemeChanged>>", lambda e: self._paint() if e.widget is self else None)
        self.field.bind("<Return>", lambda e: self._save())
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_reqwidth()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self._paint()
        self.deiconify()
        self.grab_set()
        self.field.focus_set()

    def _paint(self):
        self.configure(bg=colors.ground)
        system.paint_title_bar(self, colors.ground)

    def _section(self, body, row, name, above=0):
        line = ttk.Frame(body)
        line.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(above, px(10)))
        ttk.Label(line, text=name, style="Section.TLabel").pack(side="left")
        ttk.Frame(line, style="Line.TFrame", height=max(1, px(1))).pack(
            side="left", fill="x", expand=True, padx=(px(10), 0)
        )

    def _connection(self, body):
        ttk.Label(body, text="Dirección de la tienda", style="Strong.TLabel").grid(row=4, column=0, sticky="w")
        address = ttk.Frame(body)
        address.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(px(6), 0))
        self.field = ttk.Entry(address, textvariable=self.url, width=44, font=theme.fonts.body)
        self.field.pack(side="left", fill="both", expand=True)
        self.b_try = ttk.Button(address, text="Probar", style="Secondary.TButton", command=self._try)
        self.b_try.pack(side="left", padx=(px(8), 0))
        self.answer = ttk.Label(body, style="Small.TLabel")
        self.answer.grid(row=6, column=0, columnspan=2, sticky="w", pady=(px(6), px(20)))

        ttk.Label(body, text="Pedidos a la vez", style="Strong.TLabel").grid(row=7, column=0, sticky="w")
        stepper = ttk.Frame(body)
        stepper.grid(row=7, column=1, sticky="e")
        self.steps = []
        for i, (sign, step) in enumerate((("−", -1), ("+", 1))):
            button = ttk.Button(
                stepper, text=sign, width=2, style="Secondary.TButton", command=lambda s=step: self._step(s)
            )
            button.grid(row=0, column=2 * i)
            self.steps.append(button)
        ttk.Label(stepper, textvariable=self.workers, style="Strong.TLabel", width=4, anchor="center").grid(
            row=0, column=1
        )
        ttk.Label(
            body,
            text="Más pedidos terminan antes, pero cargan a la tienda. Bajalo si la corrida informa errores 429 o 403.",
            style="Small.TLabel",
            wraplength=px(400),
        ).grid(row=8, column=0, columnspan=2, sticky="w", pady=(px(6), px(26)))

    def lock(self, locked):
        self.locked = locked
        for control in (self.field, self.b_try, self.b_reset, *self.steps):
            control.state(["disabled" if locked else "!disabled"])
        if locked:
            self._say(LOCKED, "warn")
        else:
            self._say("Tiene que ser una tienda hecha con PrestaShop.")

    def _step(self, change):
        self.workers.set(min(MAX_WORKERS, max(1, self.workers.get() + change)))

    def _reset(self):
        self.url.set(DEFAULT_URL)
        self.workers.set(DEFAULT_WORKERS)
        self._say("Se guarda cuando toques Guardar.")

    def _say(self, text, state="Small"):
        self.answer.configure(text=text, style=f"{state}.TLabel")

    def _valid_url(self):
        url = normalize_url(self.url.get())
        if not url:
            self._say("Esa dirección no es válida. Ejemplo: https://www.tienda.com.ar", "err")
            self.field.focus_set()
        return url

    def _try(self):
        if not (url := self._valid_url()):
            return
        self._say("Probando…")
        self.b_try.state(["disabled"])
        answers = queue.SimpleQueue()
        threading.Thread(target=lambda: answers.put(_check(url)), daemon=True).start()
        self._wait_answer(answers)

    def _wait_answer(self, answers):
        try:
            answer = answers.get_nowait()
        except queue.Empty:
            self.after(100, lambda: self._wait_answer(answers))
            return
        self.b_try.state(["!disabled"])
        self._say(*answer)

    def _save(self):
        if self.locked:
            self.destroy()
        elif url := self._valid_url():
            self.on_save(url, self.workers.get())
            self.destroy()


def _check(url):
    store = Store(url, workers=1)
    found = len(store.categories() or {}) - 1  # the first one is there even if the menu could not be read
    if found > 0:
        return f"La tienda responde: {found} categorías en el menú.", "ok"
    if store.errors:
        return "No respondió. Revisá la dirección y la conexión.", "err"
    return "La página responde, pero no encontré un menú de PrestaShop.", "warn"
