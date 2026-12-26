"""The settings: which store to read and how many requests to make at a time."""

import queue
import threading
import tkinter as tk
from tkinter import ttk

from inventario import system
from inventario.store import DEFAULT_URL, Store, normalize_url
from inventario.ui import theme
from inventario.ui.theme import colors, px

MAX_WORKERS, DEFAULT_WORKERS = 16, 8


class Settings(tk.Toplevel):
    def __init__(self, master, url, workers, on_save):
        super().__init__(master, bg=colors.ground)
        self.withdraw()
        self.title("Configuración")
        self.resizable(False, False)
        self.transient(master)
        self.on_save = on_save
        self.url, self.workers = tk.StringVar(value=url), tk.IntVar(value=workers)

        body = ttk.Frame(self, padding=px(24))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)

        ttk.Label(body, text="Dirección de la tienda", style="Strong.TLabel").grid(row=0, column=0, sticky="w")
        self.field = ttk.Entry(body, textvariable=self.url, width=44, font=theme.fonts.body)
        self.field.grid(row=1, column=0, sticky="ew", pady=(px(6), 0))
        self.b_try = ttk.Button(body, text="Probar", style="Secondary.TButton", command=self._try)
        self.b_try.grid(row=1, column=1, padx=(px(8), 0), pady=(px(6), 0))
        self.answer = ttk.Label(body, text="Tiene que ser una tienda hecha con PrestaShop.", style="Small.TLabel")
        self.answer.grid(row=2, column=0, columnspan=2, sticky="w", pady=(px(6), px(22)))

        ttk.Label(body, text="Pedidos a la vez", style="Strong.TLabel").grid(row=3, column=0, sticky="w")
        stepper = ttk.Frame(body)
        stepper.grid(row=3, column=1, sticky="e")
        for i, (sign, step) in enumerate((("−", -1), ("+", 1))):
            button = ttk.Button(
                stepper, text=sign, width=2, style="Secondary.TButton", command=lambda s=step: self._step(s)
            )
            button.grid(row=0, column=2 * i)
        ttk.Label(stepper, textvariable=self.workers, style="Strong.TLabel", width=4, anchor="center").grid(
            row=0, column=1
        )
        ttk.Label(
            body,
            text="Más pedidos terminan antes, pero cargan a la tienda. Bajalo si la corrida informa errores 429 o 403.",
            style="Small.TLabel",
            wraplength=px(400),
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(px(6), px(26)))

        foot = ttk.Frame(body)
        foot.grid(row=5, column=0, columnspan=2, sticky="ew")
        ttk.Button(foot, text="Restablecer", style="Quiet.TButton", command=self._reset).pack(side="left")
        ttk.Button(foot, text="Guardar", style="Primary.TButton", command=self._save).pack(side="right")
        ttk.Button(foot, text="Cancelar", style="Secondary.TButton", command=self.destroy).pack(
            side="right", padx=px(8), fill="y"
        )

        self.bind("<Escape>", lambda e: self.destroy())
        self.field.bind("<Return>", lambda e: self._save())
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_reqwidth()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        system.paint_title_bar(self, colors.ground)
        self.deiconify()
        self.grab_set()
        self.field.focus_set()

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
        if url := self._valid_url():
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
