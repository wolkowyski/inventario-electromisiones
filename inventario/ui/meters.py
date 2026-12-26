"""The four instruments over the diagram: products, speed, time and errors.

A number does not jump to its value: it climbs to it, so it is seen that something is happening.
"""

import math
import tkinter as tk
from collections import deque
from tkinter import ttk

from inventario import system
from inventario.export import number
from inventario.ui import theme
from inventario.ui.theme import colors, fonts, px

NOTHING = "—"


def per_second(rate):
    return f"{number(round(rate))}/s" if rate >= 100 else f"{rate:.1f}/s".replace(".", ",")


class Speed:
    """How many per second, measured over the last seconds: with a pause of the store it goes down."""

    SECONDS = 5

    def __init__(self, now):
        self.samples = deque([(now, 0)])

    def add(self, now, done):
        self.samples.append((now, done))

    def at(self, now):
        while len(self.samples) > 1 and self.samples[1][0] <= now - self.SECONDS:
            self.samples.popleft()
        began, before = self.samples[0]
        return (self.samples[-1][1] - before) / max(now - began, 0.5)


class Meter(ttk.Frame):
    def __init__(self, master, icon, title, value):
        super().__init__(master, style="Card.TFrame")
        self.icon, self.animated = icon, system.animations_allowed()
        self.target, self.shown = None, 0.0
        self.columnconfigure(1, weight=1)
        self.rowconfigure((0, 3), weight=1)
        self.l_title = ttk.Label(self, text=title, style="Plate.TLabel", compound="left")
        self.l_value = ttk.Label(self, text=value, style="Number.TLabel")
        self.l_note = ttk.Label(self, style="Card.TLabel")
        self.bind("<<ThemeChanged>>", lambda e: self._paint())
        self._paint()

    def _paint(self):
        self.l_title.configure(image=theme.image(self.icon, 15, colors.muted))

    def fit(self, small):
        """With little height, the title and the number share a line and the note waits for a larger window."""
        self.l_value.configure(font=fonts.number_small if small else fonts.number)
        side, gap = px(14), px(8 if small else 11)
        self.l_title.grid(row=1, column=0, sticky="w", padx=(side, 0), pady=(gap, gap + px(1) if small else 0))
        if small:
            self.l_note.grid_forget()
            self.l_value.grid(row=1, column=1, columnspan=2, sticky="e", padx=(px(6), side), pady=(px(1), px(3)))
        else:
            self.l_value.grid(row=2, column=0, columnspan=2, sticky="w", padx=(side, 0), pady=(px(2), 0))
            self.l_note.grid(row=3, column=0, columnspan=3, sticky="nw", padx=side, pady=(0, px(11)))

    def text(self, value, note=None, look=""):
        self.target = None
        self._write(value, note, look)

    def count(self, value, note=None, look=""):
        """The number climbs to that value."""
        if self.target is None:
            self.shown = 0.0
        self.target = value
        if not self.animated:
            self.shown = value
        self._write(number(round(self.shown)), note, look)

    def _write(self, value, note, look):
        style = f"{look}.Number.TLabel" if look else "Number.TLabel"
        # Most of the time nothing changed, and this is called with every step of the run
        if (value, style) != (self.l_value.cget("text"), str(self.l_value.cget("style"))):
            self.l_value.configure(text=value, style=style)
        if note is not None and note != self.l_note.cget("text"):
            self.l_note.configure(text=note)

    def tick(self):
        if self.target is None or self.shown == self.target:
            return
        left = self.target - self.shown
        step = left * 0.25
        self.shown += step if abs(step) >= 1 else math.copysign(min(1, abs(left)), left)
        self.l_value.configure(text=number(round(self.shown)))


class SpeedMeter(Meter):
    """With the line of the last minute next to the number."""

    POINTS, EVERY = 120, 0.5  # seconds between points
    AT_LEAST = 20  # the points that fill the whole width. With fewer, the line is still advancing

    def __init__(self, *args):
        self.points, self._last = deque(maxlen=self.POINTS), 0.0
        super().__init__(*args)
        self.line = tk.Canvas(self, highlightthickness=0, width=1, height=1)
        self.line.bind("<Configure>", lambda e: self.draw())
        self._paint()

    def _paint(self):
        super()._paint()
        if hasattr(self, "line"):
            self.line.configure(bg=colors.surface)
            self.draw()

    def fit(self, small):
        super().fit(small)
        if small:
            self.line.grid_forget()
        else:
            self.line.grid(row=1, column=2, rowspan=2, sticky="nsew", padx=(px(8), px(14)), pady=(px(14), px(2)))
            self.columnconfigure(2, weight=3)

    def reset(self):
        self.points.clear()
        self._last = 0.0
        self.draw()

    def is_time(self, now):
        """Twice a second is enough: faster than that, the number cannot be read."""
        return now - self._last > self.EVERY

    def add(self, now, value, note, in_line):
        self._last = now
        self.text(per_second(value), note)
        if in_line:
            self.points.append(value)
            self.draw()

    def draw(self):
        self.line.delete("all")
        width, height = self.line.winfo_width(), self.line.winfo_height()
        if len(self.points) < 2 or width < px(20):
            return
        top, step = max(*self.points, 0.1), (width - px(4)) / max(len(self.points) - 1, self.AT_LEAST)
        base = height - px(1)
        line = [(i * step, base - v / top * (base - px(3))) for i, v in enumerate(self.points)]
        self.line.create_polygon((0, base), *line, (line[-1][0], base), fill=colors.stripe, outline="")
        self.line.create_line(*line, fill=colors.wire, width=px(1.5), joinstyle="round")
        x, y = line[-1]
        r = px(3)
        self.line.create_oval(x - r, y - r, x + r, y + r, fill=colors.accent, outline=colors.wire)


class Meters(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.products = Meter(self, "products", "PRODUCTOS", "0")
        self.speed = SpeedMeter(self, "speed", "VELOCIDAD", NOTHING)
        self.time = Meter(self, "clock", "TIEMPO", "0:00")
        self.errors = Meter(self, "errors", "ERRORES", "0")
        self.all = (self.products, self.speed, self.time, self.errors)
        for i, meter in enumerate(self.all):
            self.columnconfigure(i, weight=1, uniform="meters")
            meter.grid(row=0, column=i, sticky="nsew", padx=(0, px(10) if i < 3 else 0))

    def fit(self, small):
        for meter in self.all:
            meter.fit(small)

    def tick(self):
        for meter in self.all:
            meter.tick()
