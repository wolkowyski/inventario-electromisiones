"""Icons and controls drawn with Pillow: Tk only has straight edges without smoothing."""

from PIL import Image, ImageDraw, ImageTk

SMOOTH = 6  # drawn this many times bigger and then reduced

# Lines over a 24x24 grid. A tuple of three numbers is a circle: center and radius
ICONS = {
    "pdf": [[(6, 3), (14, 3), (19, 8), (19, 21), (6, 21), (6, 3)], [(14, 3), (14, 8), (19, 8)], [(9, 13), (16, 13)], [(9, 17), (14, 17)]],
    "sheet": [[(4, 4), (20, 4), (20, 20), (4, 20), (4, 4)], [(4, 9.5), (20, 9.5)], [(4, 14.7), (20, 14.7)], [(10, 4), (10, 20)]],
    "changes": [[(4, 8), (19, 8)], [(15, 4), (19, 8), (15, 12)], [(20, 16), (5, 16)], [(9, 12), (5, 16), (9, 20)]],
    "folder": [[(3, 6), (9.5, 6), (12, 9), (21, 9), (21, 19), (3, 19), (3, 6)]],
    "settings": [[(3, 7), (12, 7)], [(18, 7), (21, 7)], (15, 7, 2.6), [(3, 17), (6, 17)], [(12, 17), (21, 17)], (9, 17, 2.6)],
    "sun": [(12, 12, 4)] + [[(12 + a * 7, 12 + b * 7), (12 + a * 9.5, 12 + b * 9.5)] for a, b in
        ((1, 0), (-1, 0), (0, 1), (0, -1), (0.71, 0.71), (-0.71, 0.71), (0.71, -0.71), (-0.71, -0.71))],
    "moon": [[(14, 3.5), (10.5, 6), (9, 9.5), (9.6, 13.4), (12, 16.4), (15.5, 17.8), (19.5, 17.2), (16.5, 20), (12.5, 21),
        (8, 19.8), (4.8, 16.6), (3.6, 12.2), (4.8, 7.8), (8, 4.6), (11, 3.6), (14, 3.5)]],
    "search": [(10.5, 10.5, 6), [(15, 15), (20.5, 20.5)]],
    "products": [[(12, 3), (20, 7.4), (20, 16.6), (12, 21), (4, 16.6), (4, 7.4), (12, 3)], [(4, 7.4), (12, 11.8), (20, 7.4)], [(12, 11.8), (12, 21)]],
    "speed": [[(5.6, 18.4), (3.6, 15.2), (3, 12), (3.7, 8.6), (5.6, 5.6), (8.6, 3.7), (12, 3), (15.4, 3.7), (18.4, 5.6), (20.3, 8.6), (21, 12), (20.4, 15.2), (18.4, 18.4)], [(12, 13.5), (16, 8.5)], (12, 13.5, 0.6)],
    "clock": [(12, 12, 8.2), [(12, 7.2), (12, 12), (15.4, 14)]],
    "errors": [[(12, 3.5), (21, 19.5), (3, 19.5), (12, 3.5)], [(12, 9.5), (12, 14)], (12, 16.7, 0.2)],
    "up": [[(6, 15), (12, 9), (18, 15)]],
    "down": [[(6, 9), (12, 15), (18, 9)]],
    "alta": [[(12, 5), (12, 19)], [(5, 12), (19, 12)]],
    "baja": [[(5, 12), (19, 12)]],
    "modificado": [[(4, 20), (4.8, 15.6), (15.5, 5), (19, 8.5), (8.4, 19.2), (4, 20)]],
}  # fmt: skip

BOLT = [(0.57, 0.12), (0.27, 0.56), (0.47, 0.56), (0.40, 0.89), (0.73, 0.42), (0.53, 0.42)]


def _canvas(width, height):
    image = Image.new("RGBA", (round(width * SMOOTH), round(height * SMOOTH)))
    return image, ImageDraw.Draw(image)


def _reduce(image):
    return image.resize((image.width // SMOOTH, image.height // SMOOTH), Image.Resampling.LANCZOS)


def stroke(draw, points, width, color):
    """A line with round ends and corners."""
    draw.line(points, fill=color, width=round(width), joint="curve")
    for x, y in points:
        draw.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=color)


def icon(name, size, color):
    image, draw = _canvas(size, size)
    k = image.width / 24
    width = max(1.8 * k, 1.4 * SMOOTH)
    for shape in ICONS[name]:
        if isinstance(shape, tuple):
            x, y, r = (v * k for v in shape)
            r += width / 2
            draw.ellipse((x - r, y - r, x + r, y + r), outline=color, width=round(width))
        else:
            stroke(draw, [(x * k, y * k) for x, y in shape], width, color)
    return ImageTk.PhotoImage(_reduce(image))


def logo(size, plate="#FFCD00", ink="#17201F"):
    """The bolt of the electrical panels, as a Pillow image."""
    image, draw = _canvas(size, size)
    s = image.width
    draw.rounded_rectangle((0, 0, s - 1, s - 1), s * 0.2, fill=plate)
    draw.polygon([(x * s, y * s) for x, y in BOLT], fill=ink)
    return _reduce(image)


def dot(size, color):
    image, draw = _canvas(size, size)
    draw.ellipse((0, 0, image.width - 1, image.height - 1), fill=color)
    return ImageTk.PhotoImage(_reduce(image))


def plate(width, height, radius, fill, border=None, thickness=1, bottom=True, shade=None):
    """Background of a control. ttk stretches its center and leaves the corners as they are. `shade` is the color of
    a line below, which lifts it from the background."""
    image, draw = _canvas(width, height)
    right, end, t = image.width - 1, image.height - 1, thickness * SMOOTH
    if shade:
        draw.rounded_rectangle((0, 0, right, end), radius * SMOOTH, shade)
        end -= 2 * t
    if fill:
        corners = (True, True, bottom, bottom)
        draw.rounded_rectangle((0, 0, right, end), radius * SMOOTH, border or fill, corners=corners)
        if border:
            inside = (t, t, right - t, end - t)
            draw.rounded_rectangle(inside, max(0, radius - thickness) * SMOOTH, fill, corners=corners)
    return ImageTk.PhotoImage(_reduce(image))
