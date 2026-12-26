"""How the run is going, as the single-line diagram of an electrical panel.

Each stage is a switch. When it starts, the switch closes and the wire lights up as far as the work has got. At the
end the lamp turns on. If the run is cut, the switch where it happened opens in red. Below, the busbar fills with the
whole run. When the program opens, the current goes once along the panel to test it.
"""

import math
import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from inventario import system
from inventario.run import STAGES, TAKES
from inventario.ui.icons import SMOOTH, dot, stroke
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
BAR = 10  # how thick the busbar is
FRAME_MS = 33


class Circuit(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, highlightthickness=0)
        self.fit(False)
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

    def fit(self, small):
        self.configure(height=px(108 if small else 118))

    # ── what happens ──

    def reset(self):
        self.stage = -1  # the one that is running
        self.lit = 0.0  # how much of its wire is lit, from 0 to 1
        self.shown = 0.0  # what is drawn, which follows it
        self.closing = 0.0  # its switch, from 0 (open) to 1 (closed)
        self.total = self.total_shown = 0.0  # of the whole run, from 0 to 1. It never goes back
        self.testing = None  # where the current of the test goes, in switches
        self.details = list(WHAT_THEY_DO)
        self.running = self.finished = self.cut = False
        self.draw()

    def test(self):
        if self.animated:
            self.testing = -1.0
            self._tick()

    def _advance(self, part):
        """How much of the stage is done, as part of the whole run."""
        self.total = max(self.total, sum(TAKES[: self.stage]) + TAKES[self.stage] * part)
        if not self.animated:
            self.total_shown = self.total

    def start(self, stage):
        self.testing = None
        self.stage, self.lit, self.shown, self.closing = stage, 0.0, 0.0, 0.0 if self.animated else 1.0
        self.running = True
        self.details[stage] = "Leyendo…" if stage < 3 else "Escribiendo…"
        self._advance(0)
        self._tick()

    def progress(self, done, total, detail):
        self.lit, self.details[self.stage] = done / total, detail
        if not self.animated:
            self.shown = self.lit
        self._advance(self.lit)
        self._tick()

    def finish_stage(self, stage, text):
        self.lit = self.shown = 1.0
        self.details[stage] = text
        self._advance(1)
        self.draw()

    def end(self, ok, text=""):
        self.running, self.finished, self.cut = False, ok, not ok
        if self.cut and self.stage >= 0:
            self.details[self.stage] = text
        self.total = 1.0 if ok else self.total_shown
        self.draw()
        self._tick()

    def _tick(self):
        if self._loop is None:
            self._loop = self.after(FRAME_MS, self._step)

    def _step(self):
        self._loop = None
        self.closing = min(1.0, self.closing + 0.16)
        self.shown += (self.lit - self.shown) * 0.25
        self.total_shown += (self.total - self.total_shown) * 0.25
        if arrived := not self.animated or abs(self.total - self.total_shown) < 0.002:
            self.total_shown = self.total
        if self.testing is not None:
            self.testing = self.testing + 0.2 if self.testing < len(STAGES) + 1.5 else None
        self.draw()
        if self.animated and (self.running or not arrived or self.testing is not None):
            self._tick()

    # ── drawing ──

    def draw(self):
        self.delete("all")
        self.configure(bg=colors.surface)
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
            if self.testing is not None:
                closed = max(0.0, 1 - max(0.0, abs(self.testing - i) - 0.4))
                powered = powered or closed > 0
            self.create_image(x, y, image=self._switch(closed, powered, self.cut and current), anchor="w")
            strong = current or done
            self.create_text(
                x, y + px(30), text=name, anchor="w", font=fonts.strong, fill=colors.ink if strong else colors.muted
            )
            self.create_text(
                x, y + px(42), text=self.details[i], anchor="nw", font=fonts.small, width=step - px(10),
                fill=colors.err if self.cut and current else colors.muted,
            )  # fmt: skip
        if self.testing is not None:
            self._test_current(switch, step, width - lamp, y)
        on = self.finished or (self.testing is not None and self.testing > len(STAGES) - 0.2)
        self.create_image(width - lamp - px(2), y, image=self._lamp(on))
        self._busbar(width, self.winfo_height() - px(12))

    def _test_current(self, switch, step, end, y):
        """The bright stretch of the test, which goes behind the switches as it closes them."""
        inner, head = px(4) - max(1, px(1.5)), (self.testing + 0.5) * step
        for i in range(len(STAGES)):
            x1, x2 = i * step + switch - px(6), min(end, (i + 1) * step + px(4))
            a, b = max(x1, head - step * 0.8), min(x2, head)
            if b > a:
                self.create_rectangle(a, y - inner, b, y + inner, fill=colors.accent, outline="")

    def _busbar(self, width, y):
        percent = f"{int(self.total_shown * 100)} %"
        self.create_text(0, y, text="Total", anchor="w", font=fonts.strong, fill=colors.muted)
        self.create_text(
            width, y, text=percent, anchor="e", font=fonts.number_small,
            fill=colors.err if self.cut else colors.ink if self.total_shown else colors.muted,
        )  # fmt: skip
        x1, x2 = fonts.strong.measure("Total") + px(14), width - fonts.number_small.measure("100 %") - px(14)
        self._bar(x1, x2, y, colors.ground)
        end = x1 + (x2 - x1) * self.total_shown
        if end - x1 >= px(BAR):
            self._bar(x1, end, y, colors.err if self.cut else colors.accent)
            if self.running and self.animated:
                r = px(BAR) / 2
                a = x1 + r + (end - x1) * self._phase
                b = min(end - r, a + px(60))
                if b > a:
                    self.create_rectangle(a, y - r + px(3), b, y + r - px(3), fill=colors.glow, outline="")

    def _bar(self, x1, x2, y, color):
        """With round ends, which Tk would draw with steps."""
        key, r = ("end", color), px(BAR) / 2
        if key not in self._images:
            self._images[key] = dot(px(BAR), color)
        for x in (x1 + r, x2 - r):
            self.create_image(x, y, image=self._images[key])
        self.create_rectangle(x1 + r, y - r, x2 - r, y + r, fill=color, outline="")

    def _wire(self, x1, x2, y, lit, moving=False):
        outer, inner = px(4), px(4) - max(1, px(1.5))
        self.create_rectangle(x1, y - outer, x2, y + outer, fill=colors.wire, outline="")
        self.create_rectangle(x1, y - inner, x2, y + inner, fill=colors.surface, outline="")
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
                draw.ellipse((x - 2.4 * k, y - 2.4 * k, x + 2.4 * k, y + 2.4 * k), fill=colors.surface)

        return self._cached(("switch", frame, powered, cut), SWITCH, 50, paint)

    def _lamp(self, on):
        def paint(draw, k):
            c, r = 15 * k, 13 * k
            draw.ellipse((c - r, c - r, c + r, c + r), fill=colors.wire)
            r -= 2 * k
            draw.ellipse((c - r, c - r, c + r, c + r), fill=colors.accent if on else colors.surface)
            d = r * 0.7
            for sign in (1, -1):
                ink = colors.on_accent if on else colors.wire
                draw.line((c - d, c - d * sign, c + d, c + d * sign), fill=ink, width=round(2 * k))

        return self._cached(("lamp", on), 30, 30, paint)
