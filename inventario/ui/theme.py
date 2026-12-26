"""Colors, type and controls.

The palette is the door of an electrical panel: light grey sheet metal (RAL 7035), black lettering and the yellow of
the warning sign, which here marks one thing: where the current is. The type is Bahnschrift, the DIN lettering of
those same signs, which comes with Windows. On Linux, the one of the desktop.
"""

import tkinter.font as tkfont
from tkinter import ttk
from types import SimpleNamespace

from inventario import system
from inventario.ui import icons

PALETTES = {
    "claro": dict(
        ground="#E3E7E6", surface="#FFFFFF", raised="#F3F5F4", hover="#FBFCFC", line="#BCC4C2", stripe="#F5F7F6",
        ink="#17201F", muted="#53605D", selected="#FFEDA3", wire="#17201F",
        accent="#FFCD00", accent_hover="#FFD93B", accent_down="#EDBE00", on_accent="#17201F", glow="#F29F00",
        ok="#1B7440", warn="#8A4F00", err="#B3261E", info="#1D5FA6", shade="#AEB8B5", desk="#C9D0CE",
    ),
    "oscuro": dict(
        ground="#1C2221", surface="#242B2A", raised="#2F3736", hover="#394241", line="#485351", stripe="#28302F",
        ink="#EDF1F0", muted="#A7B2AF", selected="#57501F", wire="#8D9996",
        accent="#FFCD00", accent_hover="#FFDA45", accent_down="#E5B800", on_accent="#17201F", glow="#FFF3B8",
        ok="#74D096", warn="#F2B75F", err="#FF9086", info="#8ABDF2", shade="#111615", desk="#161B1A",
    ),
}  # fmt: skip

colors = SimpleNamespace(**PALETTES["claro"])
fonts = SimpleNamespace()
_images = {}  # Tk does not keep them alive by itself
_scale = 1.0


def px(n):
    return round(n * _scale)


def image(name, size=18, color=None):
    """An icon in a color of the current palette."""
    key = (name, px(size), color or colors.ink)
    if key not in _images:
        _images[key] = icons.icon(*key)
    return _images[key]


def button_image(name):
    """An icon that also has a color for the disabled button: Tk would fill it with dots."""
    return image(name), "disabled", image(name, color=colors.line)


def setup(root):
    global _scale
    _scale = root.winfo_fpixels("1i") / 96
    _images.clear()
    family, families = "Bahnschrift", tkfont.families(root)
    if family not in families:
        family = tkfont.nametofont("TkDefaultFont", root).actual("family")
    semibold = "Bahnschrift SemiBold"
    bold = {"family": semibold} if semibold in families else {"family": family, "weight": "bold"}
    for name, spec in {
        "body": {"family": family, "size": 10},
        "small": {"family": family, "size": 9},
        "strong": {**bold, "size": 10},
        "title": {**bold, "size": 15},
        "name": {**bold, "size": 17},
        "plate": {**bold, "size": 8},
        "number": {**bold, "size": 21},
        "number_small": {**bold, "size": 15},
        "paper": {"family": family, "size": 8},
        "paper_strong": {**bold, "size": 8},
    }.items():
        setattr(fonts, name, tkfont.Font(root, name=f"app_{name}", exists=False, **spec))


def use(root, name):
    """Changes the palette. Tk tells every widget with <<ThemeChanged>>, and the drawn ones repaint themselves."""
    vars(colors).update(PALETTES[name])
    style = ttk.Style(root)
    if name not in style.theme_names():
        style.theme_create(name, "clam")
        style.theme_use(name)
        _build(style, name)
    root.configure(bg=colors.ground)
    style.theme_use(name)
    system.paint_title_bar(root, colors.ground)


def _build(style, name):
    """Every control, drawn from the palette in use."""

    def element(element_name, states, width=18, height=18, radius=5, **options):
        """A background with one image per state. The first one is the normal state."""
        made = []
        for state, look in states:
            photo = icons.plate(px(width), px(height), px(radius), **look)
            _images[name, element_name, state] = photo
            made.append((*state.split(), photo) if state else photo)
        style.element_create(
            element_name, "image", *made, **{"border": px(7), "padding": 0, "sticky": "nsew"} | options
        )

    _texts(style, colors)
    for build in (_cards, _buttons, _fields, _tabs, _tables):
        build(style, element, colors, {"border": colors.ink, "thickness": px(2)})


def _texts(style, c):
    style.configure(".", background=c.ground, foreground=c.ink, font=fonts.body, borderwidth=0, focusthickness=0)
    style.map(".", foreground=[("disabled", c.muted)])
    style.configure("Muted.TLabel", foreground=c.muted)
    style.configure("Small.TLabel", foreground=c.muted, font=fonts.small)
    style.configure("Strong.TLabel", font=fonts.strong)
    style.configure("Title.TLabel", font=fonts.title)
    style.configure("Name.TLabel", font=fonts.name)
    style.configure("Section.TLabel", foreground=c.muted, font=fonts.plate)
    style.configure("Surface.TLabel", background=c.surface, foreground=c.muted)
    style.configure("Surface.TFrame", background=c.surface)
    for state in ("ok", "warn", "err"):
        style.configure(f"{state}.TLabel", foreground=getattr(c, state))
    style.configure("Line.TFrame", background=c.line)


def _cards(style, element, c, ring):
    """The instruments of the panel: they sit on it instead of being painted on it."""
    look = {"fill": c.surface, "border": c.line, "shade": c.shade}
    # A large center: Tk repeats it to fill the card, and with a small one it would copy thousands of pieces
    element("Card.bg", [("", look)], width=280, height=64, radius=8, border=px(12))
    style.layout("Card.TFrame", [("Card.bg", {"sticky": "nsew"})])
    for name, font, color in (
        ("Card", fonts.small, c.muted),
        ("Plate", fonts.plate, c.muted),
        ("Number", fonts.number, c.ink),
        ("Good.Number", fonts.number, c.ok),
        ("Bad.Number", fonts.number, c.err),
    ):
        style.configure(f"{name}.TLabel", background=c.surface, foreground=color, font=font)


def _buttons(style, element, c, ring):
    element(
        "Primary.bg",
        [
            ("", {"fill": c.accent}),
            ("disabled", {"fill": c.ground, "border": c.line}),
            ("pressed", {"fill": c.accent_down}),
            ("focus", {"fill": c.accent_hover, **ring}),
            ("active", {"fill": c.accent_hover}),
        ],
    )
    element(
        "Secondary.bg",
        [
            ("", {"fill": c.raised, "border": c.line}),
            ("disabled", {"fill": c.ground, "border": c.line}),
            ("pressed", {"fill": c.line}),
            ("focus", {"fill": c.hover, **ring}),
            ("active", {"fill": c.hover, "border": c.muted}),
        ],
    )
    element(
        "Quiet.bg",
        [
            ("", {"fill": None}),
            ("disabled", {"fill": None}),
            ("pressed", {"fill": c.line}),
            ("focus", {"fill": c.raised, **ring}),
            ("active", {"fill": c.raised}),
        ],
    )

    element(
        "Choice.bg",
        [
            ("", {"fill": c.raised, "border": c.line}),
            ("selected focus", {"fill": c.accent, **ring}),
            ("selected", {"fill": c.accent}),
            ("focus", {"fill": c.hover, **ring}),
            ("active", {"fill": c.hover, "border": c.muted}),
        ],
    )

    label = [("Button.padding", {"sticky": "nsew", "children": [("Button.label", {"sticky": "nsew"})]})]
    style.layout("Choice.TRadiobutton", [("Choice.bg", {"sticky": "nsew", "children": label})])
    style.configure("Choice.TRadiobutton", padding=(px(16), px(7)), anchor="center", font=fonts.strong)
    style.map("Choice.TRadiobutton", foreground=[("selected", c.on_accent)])
    for kind in ("Primary", "Secondary", "Quiet"):
        style.layout(f"{kind}.TButton", [(f"{kind}.bg", {"sticky": "nsew", "children": label})])
        style.configure(f"{kind}.TButton", padding=(px(14), px(8)), anchor="center", font=fonts.strong)
    style.configure("Primary.TButton", foreground=c.on_accent, padding=(px(14), px(11)))
    style.map("Primary.TButton", foreground=[("disabled", c.muted)])
    style.configure("Quiet.TButton", padding=(px(8), px(6)), anchor="w", font=fonts.body)


def _fields(style, element, c, ring):
    element(
        "Field.bg",
        [
            ("", {"fill": c.surface, "border": c.line}),
            ("disabled", {"fill": c.ground, "border": c.line}),
            ("focus", {"fill": c.surface, **ring}),
        ],
    )
    field = [("Entry.padding", {"sticky": "nsew", "children": [("Entry.textarea", {"sticky": "nsew"})]})]
    style.layout("TEntry", [("Field.bg", {"sticky": "nsew", "children": field})])
    style.configure("TEntry", padding=(px(9), px(7)), insertcolor=c.ink, selectbackground=c.accent)
    style.map("TEntry", selectforeground=[("", c.on_accent)], foreground=[("disabled", c.muted)])


def _tabs(style, element, c, ring):
    element(
        "Tab.bg",
        [
            ("", {"fill": None}),
            ("selected focus", {"fill": c.surface, "bottom": False, **ring}),
            ("selected", {"fill": c.surface, "bottom": False}),
            ("active", {"fill": c.raised, "bottom": False}),
        ],
    )
    style.layout("TNotebook", [("Notebook.client", {"sticky": "nsew"})])
    style.configure(
        "TNotebook", background=c.ground, bordercolor=c.surface, lightcolor=c.surface, darkcolor=c.surface, padding=0
    )
    tab = [("Notebook.padding", {"sticky": "nsew", "children": [("Notebook.label", {"sticky": ""})]})]
    style.layout("TNotebook.Tab", [("Tab.bg", {"sticky": "nsew", "children": tab})])
    style.configure("TNotebook.Tab", padding=(px(16), px(9)), font=fonts.strong, foreground=c.muted)
    style.map("TNotebook.Tab", foreground=[("selected", c.ink), ("active", c.ink)])


def _tables(style, element, c, ring):
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nsew"})])
    style.configure("Treeview", background=c.surface, fieldbackground=c.surface, rowheight=px(29), indent=0)
    style.map("Treeview", background=[("selected", c.selected)], foreground=[("selected", c.ink)])
    heading = [("Treeheading.image", {"side": "right", "sticky": ""}), ("Treeheading.text", {"sticky": "we"})]
    style.layout(
        "Treeview.Heading",
        [("Treeheading.cell", {"sticky": "nswe"}), ("Treeheading.padding", {"sticky": "nswe", "children": heading})],
    )
    style.configure(
        "Treeview.Heading",
        background=c.surface,
        foreground=c.muted,
        font=fonts.small,
        padding=(px(4), px(8)),
        relief="flat",
    )
    style.map("Treeview.Heading", background=[("active", c.stripe)], foreground=[("active", c.ink)])

    # With an image the thumb has a minimum: with thousands of rows, the one of clam is too small to grab
    element(
        "Thumb",
        [("", {"fill": c.line}), ("disabled", {"fill": None}), ("active", {"fill": c.muted})],
        width=9, height=44, radius=4, border=px(4),
    )  # fmt: skip
    thumb = [("Thumb", {"expand": "1", "sticky": "nswe"})]
    style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": thumb})])
    style.configure("Vertical.TScrollbar", troughcolor=c.surface, bordercolor=c.surface)
