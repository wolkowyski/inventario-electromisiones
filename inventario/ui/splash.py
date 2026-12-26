"""What is seen while the program opens: the logo sending waves, over a bar with what is already loaded.

It does not wait for anything: when the window is ready it fades out in front of it, which can already be used.
"""

import time
import tkinter as tk

from PIL import Image, ImageColor, ImageDraw, ImageTk

from inventario.ui.icons import logo
from inventario.ui.theme import colors, fonts, px

WIDTH, HEIGHT, LOGO = 460, 270, 72
REACH = 44  # how far from the logo the waves get
SMOOTH = 3
FADE = 0.45  # seconds


class Splash(tk.Toplevel):
    def __init__(self, master, name):
        super().__init__(master, bg=colors.line)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        width, height = px(WIDTH), px(HEIGHT)
        x, y = (self.winfo_screenwidth() - width) // 2, (self.winfo_screenheight() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.canvas = tk.Canvas(self, bg=colors.surface, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=px(1), pady=px(1))
        self.began, self.loaded, self.leaving = time.monotonic(), 0.0, None
        self._logo = ImageTk.PhotoImage(logo(px(LOGO)))

        middle, self.at = width // 2, (width // 2, px(98))
        self.waves = self.canvas.create_image(self.at)
        self.canvas.create_image(self.at, image=self._logo)
        self.canvas.create_text(middle, px(182), text=name, font=fonts.title, fill=colors.ink)
        self.canvas.create_text(middle, px(206), text="Abriendo…", font=fonts.small, fill=colors.muted)
        self.left, self.right, self.y = middle - px(90), middle + px(90), px(234)
        self.canvas.create_rectangle(self.left, self.y, self.right, self.y + px(5), fill=colors.ground, outline="")
        self.bar = self.canvas.create_rectangle(0, 0, 0, 0, fill=colors.accent, outline="")
        self.load(0.1)

    def load(self, part):
        """`part` of the program is loaded, from 0 to 1."""
        self.loaded = part
        self._draw()
        self.update()

    def leave(self):
        self.leaving = time.monotonic()
        self._fade()

    def _fade(self):
        left = 1 - (time.monotonic() - self.leaving) / FADE
        if left <= 0:
            self.destroy()
            return
        self.attributes("-alpha", left)
        self._draw()
        self.after(33, self._fade)

    def _draw(self):
        side = px(LOGO + 2 * REACH + 8)
        image = Image.new("RGBA", (side * SMOOTH, side * SMOOTH))
        draw, center = ImageDraw.Draw(image), image.width / 2
        for wave in (0, 0.5):
            t = ((time.monotonic() - self.began) * 0.9 + 0.35 + wave) % 1
            r = (px(LOGO) / 2 + px(2) + px(REACH) * t) * SMOOTH
            color = (*ImageColor.getrgb(colors.accent), round(230 * (1 - t)))
            draw.ellipse((center - r, center - r, center + r, center + r), outline=color, width=px(2.5) * SMOOTH)
        self._image = ImageTk.PhotoImage(image.resize((side, side), Image.Resampling.BILINEAR))
        self.canvas.itemconfigure(self.waves, image=self._image)
        end = self.left + (self.right - self.left) * self.loaded
        self.canvas.coords(self.bar, self.left, self.y, end, self.y + px(5))
