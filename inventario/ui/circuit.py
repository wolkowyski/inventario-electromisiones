"""How the run is going, as the single-line diagram of an electrical panel.

Each stage is a switch. When it starts, the switch closes and the wire lights up as far as the work has got. At the
end the lamp turns on. If the run is cut, the switch where it happened opens in red.
"""

import math
import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from inventario import system
from inventario.run import STAGES
from inventario.ui.icons import SMOOTH, stroke
from inventario.ui.theme import colors, fonts, px

WHAT_THEY_DO = (
    "Lee el menú de la tienda",
    "Artículos y referencias",
    "Lo que falta en los listados",
    "PDF, planilla y cambios",
)
SWITCH = 46  # width of a switch
OPEN = 28  # degrees
FRAMES = 7
FRAME_MS = 33


class Circuit(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, height=px(90), highlightthickness=0)
        self.animated = system.animations_allowed()
        self._images = {}
        self._loop = None
        self._phase = 0.0  # where the bright stretch goes, from 0 to 1
        self.reset()
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<<ThemeChanged>>", lambda e: self._repaint())

    def _repaint(self):
        self._images.clear()
        self.draw()

    # ── what happens ──

    def reset(self):
        self.stage = -1  # the one that is running
        self.lit = 0.0  # how much of its wire is lit, from 0 to 1
        self.shown = 0.0  # what is drawn, which follows it
        self.closing = 0.0  # its switch, from 0 (open) to 1 (closed)
        self.details = list(WHAT_THEY_DO)
        self.running = self.finished = self.cut = False
        self.draw()

    def start(self, stage):
        self.stage, self.lit, self.shown, self.closing = stage, 0.0, 0.0, 0.0 if self.animated else 1.0
        self.running = True
        self.details[stage] = "Leyendo…" if stage < 3 else "Escribiendo…"
        self._tick()

    def progress(self, done, total, detail):
        self.lit, self.details[self.stage] = done / total, detail
        if not self.animated:
            self.shown = self.lit
        self._tick()

    def finish_stage(self, stage, text):
        self.lit = self.shown = 1.0
        self.details[stage] = text
        self.draw()

    def end(self, ok, text=""):
        self.running, self.finished, self.cut = False, ok, not ok
        if self.cut and self.stage >= 0:
            self.details[self.stage] = text
        self.draw()

    def _tick(self):
        if self._loop is None:
            self._loop = self.after(FRAME_MS, self._step)

    def _step(self):
        self._loop = None
        self.closing = min(1.0, self.closing + 0.16)
        self.shown += (self.lit - self.shown) * 0.25
        self.draw()
        if self.running and self.animated:
            self._tick()

    # ── drawing ──

    def draw(self):
        self.delete("all")
        self.configure(bg=colors.ground)
        width = self.winfo_width()
        if width < 100:
            return
        y, switch, lamp = px(24), px(SWITCH), px(15)
        step = (width - 2 * lamp) / len(STAGES)
        for i, name in enumerate(STAGES):
            x = i * step
            done = self.finished or i < self.stage or (i == self.stage and self.shown >= 0.995 and not self.cut)
            current = i == self.stage and not self.finished
            lit = 1.0 if done else (self.shown if current and not self.cut else 0.0)
            self._wire(x + switch - px(6), x + step + px(4), y, lit, moving=current and self.running)
            closed = 1.0 if done else (0.0 if self.cut or not current else self.closing)
            powered = done or current or (i == 0 and self.stage < 0) or (i == self.stage + 1 and lit == 1.0)
            self.create_image(x, y, image=self._switch(closed, powered, self.cut and current), anchor="w")
            strong = current or done
            self.create_text(
                x, y + px(32), text=name, anchor="w", font=fonts.strong, fill=colors.ink if strong else colors.muted
            )
            self.create_text(
                x, y + px(45), text=self.details[i], anchor="nw", font=fonts.small, width=step - px(10),
                fill=colors.err if self.cut and current else colors.muted,
            )  # fmt: skip
        self.create_image(width - lamp - px(2), y, image=self._lamp(self.finished))

    def _wire(self, x1, x2, y, lit, moving=False):
        outer, inner = px(4), px(4) - max(1, px(1.5))
        self.create_rectangle(x1, y - outer, x2, y + outer, fill=colors.wire, outline="")
        self.create_rectangle(x1, y - inner, x2, y + inner, fill=colors.ground, outline="")
        end = x1 + (x2 - x1) * lit
        if end > x1 + 1:
            self.create_rectangle(x1, y - inner, end, y + inner, fill=colors.accent, outline="")
        if moving and self.animated:
            # The current: a bright stretch that goes along the lit part, or along the whole wire while it is not known
            self._phase = (self._phase + 0.022) % 1.0
            limit = end if lit > 0.02 else x2
            a = x1 + (limit - x1 + px(40)) * self._phase - px(40)
            a, b = max(x1, a), min(limit, a + px(40))
            if b > a:
                glow = colors.glow if lit > 0.02 else colors.accent
                self.create_rectangle(a, y - inner, b, y + inner, fill=glow, outline="")

    def _cached(self, key, width, height, paint):
        if key not in self._images:
            image = Image.new("RGBA", (px(width) * SMOOTH, px(height) * SMOOTH))
            paint(ImageDraw.Draw(image), image.width / width)
            image = image.resize((px(width), px(height)), Image.Resampling.LANCZOS)
            self._images[key] = ImageTk.PhotoImage(image)
        return self._images[key]

    def _switch(self, closed, powered, cut):
        frame = round(closed * (FRAMES - 1))

        def paint(draw, k):
            angle = math.radians(OPEN * (1 - frame / (FRAMES - 1)))
            y, a, b = 25 * k, 7 * k, (SWITCH - 8) * k
            tip = (a + (b - a) * math.cos(angle), y - (b - a) * math.sin(angle))
            lever = colors.err if cut else colors.wire
            stroke(draw, [(a, y), tip], 8 * k, lever)
            if powered and not cut:
                stroke(draw, [(a, y), tip], 4.6 * k, colors.accent)
            for x in (a, b):
                draw.ellipse((x - 5.5 * k, y - 5.5 * k, x + 5.5 * k, y + 5.5 * k), fill=colors.wire)
                draw.ellipse((x - 2.4 * k, y - 2.4 * k, x + 2.4 * k, y + 2.4 * k), fill=colors.ground)

        return self._cached(("switch", frame, powered, cut), SWITCH, 50, paint)

    def _lamp(self, on):
        def paint(draw, k):
            c, r = 15 * k, 13 * k
            draw.ellipse((c - r, c - r, c + r, c + r), fill=colors.wire)
            r -= 2 * k
            draw.ellipse((c - r, c - r, c + r, c + r), fill=colors.accent if on else colors.ground)
            d = r * 0.7
            for sign in (1, -1):
                ink = colors.on_accent if on else colors.wire
                draw.line((c - d, c - d * sign, c + d, c + d * sign), fill=ink, width=round(2 * k))

        return self._cached(("lamp", on), 30, 30, paint)
