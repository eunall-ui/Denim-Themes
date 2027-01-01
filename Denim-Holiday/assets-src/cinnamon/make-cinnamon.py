#!/usr/bin/env python3
"""Builds the Cinnamon part of this Denim theme into ../../cinnamon (cinnamon.css and its images).

  python3 make-cinnamon.py          (needs Pillow and sassc)

The colours are the @define-color lines at the top of ../../gtk-3.0/gtk.css and the denim is
gtk-3.0/assets/denim.png; the background of the menus and the denim of the panel are those of ../../gnome-shell.
So run it again after a change there instead of editing the results.
  upstream/       Cinnamon's own stylesheet (shapes and sizes of everything), unchanged
  _legacy.scss    names of older Cinnamon versions
  _denim.scss     the look of this theme
The script is the same in all the Denim themes.
"""
import colorsys, os, re, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.normpath(os.path.join(HERE, "..", ".."))
GTK3 = os.path.join(THEME, "gtk-3.0")
OUT = os.path.join(THEME, "cinnamon")
ASSETS = os.path.join(OUT, "assets")
os.makedirs(ASSETS, exist_ok=True)

# ---- colours ------------------------------------------------------------------------------------------
GTK_CSS = open(os.path.join(GTK3, "gtk.css"), encoding="utf-8").read()
DEFS = dict(re.findall(r"@define-color\s+(\w+)\s+([^;]+);", GTK_CSS))
GTK = {k: v for k, v in DEFS.items() if re.fullmatch(r"#[0-9A-Fa-f]{6}", v)}


def paint(name):                  # a colour of the buttons: ("#rrggbb", opacity)
    v = DEFS[name].strip()
    if v.startswith("@"):
        return paint(v[1:])
    m = re.fullmatch(r"alpha\((\S+),\s*([\d.]+)\)", v)
    c, a = (m.group(1), float(m.group(2))) if m else (v, 1)
    return {"white": "#ffffff", "black": "#000000"}.get(c, c), a


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, f):                 # f of b in a
    return hexc(x * (1 - f) + y * f for x, y in zip(rgb(a), rgb(b)))


def shade(h, f):                  # as GTK: lightness and saturation times the factor
    hh, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(h)))
    return hexc(v * 255 for v in colorsys.hls_to_rgb(hh, min(1, l * f), min(1, s * f)))


g = GTK.__getitem__
with open(os.path.join(THEME, "gnome-shell", "overrides.css"), encoding="utf-8") as f:
    SHELL = f.read()


def shell_bg(selector):           # a background colour of gnome-shell/overrides.css
    return re.search(r"^%s[^{}]*\{[^}]*?background-color: (#[0-9A-Fa-f]{6})" % re.escape(selector), SHELL, re.M).group(1)


bg, fg = shell_bg(".popup-menu-content"), g("fg_color")          # menus and dialogs
LIGHT = sum(rgb(bg)) > sum(rgb(fg))
denim, accent = g("denim_color"), g("accent_color")
# the panel: the denim of the buttons, or that of the GNOME top bar if that is another one (Denim-Beach)
panel = shell_bg("#panel")
error = g("destructive_color")
DARK_TEXT = sum(rgb(g("button_fg"))) < 384                       # on the buttons
check = GTK.get("check_color", g("selected_bg_color"))
knob = mix(bg, "#ffffff", 0.7) if LIGHT else mix(bg, fg, 0.55)    # of the switches
trough = mix(bg, fg, 0.25) if LIGHT else mix(bg, "#000000", 0.35)
# the edge of a focused button takes the focus colour, unless gtk.css keeps it dark (Denim-Mid)
FOCUS_EDGE = re.search(r"^button:not\(\.flat\):not\(\.link\):focus \{[^}]*border-color: @focus_color", GTK_CSS, re.M)
# the lines above and below the buttons: the box-shadow of "button" in gtk.css
SLOT = re.search(r"box-shadow: 0 -1px 0 alpha\(black, ([\d.]+)\), 0 1px 1px alpha\(white, ([\d.]+)\), inset 0 1px @button_light;", GTK_CSS).groups()
COLORS = {
    # names that upstream/ uses
    "bg_color": bg, "fg_color": fg, "base_color": mix(bg, fg, 0.05), "panel_bg": bg,
    "error_color": error, "error_bg_color": error, "destructive_bg_color": error, "destructive_color": error,
    "success_color": "#8FB573", "success_bg_color": "#5E7F3C", "warning_color": "#E0B050", "warning_bg_color": "#9A6B1C",
    "notification_badge_bg_color": error, "accent_color": g("focus_color"), "accent_bg_color": g("selected_bg_color"),
    "large_icon_color": mix(bg, fg, 0.4), "light_text_color": mix(bg, fg, 0.7),
    "light_bg_color": mix(bg, fg, 0.08), "light_base_color": mix(bg, fg, 0.13),
    "lighter_bg_color": mix(bg, fg, 0.13), "lightest_bg_color": mix(bg, fg, 0.22),
    "link_color": g("link_color"), "borders_color": mix(bg, fg, 0.22), "shadow_color": "rgba(0, 0, 0, %s)" % (0.25 if LIGHT else 0.5),
    "insensitive_fg_color": mix(bg, fg, 0.45),
    # names of _denim.scss and _legacy.scss
    "denim": denim, "panel_denim": panel, "panel_image": "denim" if panel == denim else "denim-panel", "panel_fg": "#ffffff",
    "button_shadow": "rgba(255, 255, 255, 0.45)" if DARK_TEXT else "rgba(0, 0, 0, 0.35)",
    "focus_glow": paint("focus_glow")[0], "slot_light": "rgba(255, 255, 255, %s)" % SLOT[1],
    "button_fg": g("button_fg"), "accent": accent, "accent_light": shade(accent, 1.45), "accent_fg": g("accent_fg"),
    "destructive_fg": GTK.get("destructive_fg", error if DARK_TEXT else mix(error, "#ffffff", 0.3)), "focus": g("focus_color"),
    "selected_bg": g("selected_bg_color"), "selected_fg": g("selected_fg_color"),
    "text_color": g("text_color"), "entry_bg": g("base_color") if LIGHT else mix(bg, "#000000", 0.2),
    "hover_bg": mix(bg, fg, 0.13), "pressed_bg": mix(bg, fg, 0.22),
    "tooltip_bg": g("tooltip_bg_color"), "tooltip_fg": g("tooltip_fg_color"), "trough": trough,
    "slider_knob": g("selected_bg_color") if LIGHT else knob, "scroll_knob": mix(bg, fg, 0.5) if LIGHT else knob,
}

# ---- images -------------------------------------------------------------------------------------------
# the denim as one wide image (whole tiles): St then repeats it less often
for name in ("denim", "denim-pressed", "denim-insensitive") + (("denim-panel",) if panel != denim else ()):
    source = os.path.join(THEME, "gnome-shell") if name == "denim-panel" else GTK3
    tile = Image.open(os.path.join(source, "assets", name + ".png")).convert("RGB")
    w, h = (-(-1000 // tile.width) * tile.width, -(-120 // tile.height) * tile.height)
    cloth = Image.new("RGB", (w, h))
    for y in range(0, h, tile.height):
        for x in range(0, w, tile.width):
            cloth.paste(tile, (x, y))
    cloth.save(os.path.join(ASSETS, name + ".png"), optimize=True)


def svg(name, w, h, body, defs=""):
    with open(os.path.join(ASSETS, name + ".svg"), "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s</svg>\n'
                % (w, h, w, h, "<defs>%s</defs>" % defs if defs else "", body))


def gradient(i, top, bottom):
    return ('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
            '<stop offset="1" stop-color="%s"/></linearGradient>' % (i, top, bottom))


# the buttons: everything that gtk.css draws over the denim
def pill(x, y, w, h):             # a path with half circles at both ends
    r = h / 2
    return "M%g,%g H%g A%g,%g 0 0 1 %g,%g H%g A%g,%g 0 0 1 %g,%g Z" % (x + r, y, x + w - r, r, r, x + w - r, y + h, x + r, r, r, x + r, y)


def radial(i, cx, cy, rx, ry, a, b):
    return ('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="matrix(%g,0,0,%g,%g,%g)">'
            '<stop offset="0" stop-color="%s" stop-opacity="%g"/><stop offset="1" stop-color="%s" stop-opacity="%g"/></radialGradient>'
            % ((i, rx, ry, cx, cy) + a + b))


def button_svg(w, h, state, focused=False, fill="", around=False):
    """A button of w x h px, in a picture 1px higher with the dark line of gtk.css above it.
    around=True: instead, MARGIN px on every side in the opaque colour of the menus and dialogs, with the dark line,
    the light line and the focus glow in them. That is for the pills: St would make their box-shadow from this
    picture before it is stretched, with the wrong corners. In a pill of w = 102 the ends are the 30% of the light
    of the glass that they are in gtk.css, so stretching the 70px between them gives the same."""
    edge, light, centre, rim, glass, glass_edge = (
        paint(n + state) for n in ("button_edge", "button_light", "button_centre", "button_rim", "button_glass", "button_glass_edge"))
    above = mix(bg, "#000000", float(SLOT[0]))
    if focused:
        above = paint("focus_color" if FOCUS_EDGE else "focus_glow")[0]
        if FOCUS_EDGE:
            edge = paint("focus_color")
    iw, ih = w - 2, h - 2         # inside the edge, from (1, 2)
    y, r = ih * 10 / 27, ih / 2   # the height of the level part of the wave, as wave() in make-buttons.py
    u, v = (15 if w > h else iw / 2) / 15, ih / 27
    X = lambda x: 1 + x * u       # the left end; the right one is its mirror, upside down
    R = lambda x: 1 + iw - x * u
    Y = lambda q: 2 + q * v
    wave = ("M1,2 H%g V%g C%g,%g %g,%g %g,%g H%g C%g,%g %g,%g 1,%g Z"
            % (1 + iw, Y(2), R(2), Y(10), R(6.5), Y(10), R(13), Y(10), X(13), X(6.5), Y(10), X(2), Y(10), Y(18)))
    inner, outer = pill(1, 2, iw, ih), pill(0, 1, w, h)
    line = "M1,%g A%g,%g 0 0 1 %g,2 H%g A%g,%g 0 0 1 %g,%g v1 A%g,%g 0 0 0 %g,3 H%g A%g,%g 0 0 0 1,%g Z" % (
        2 + r, r, r, 1 + r, 1 + iw - r, r, r, 1 + iw, 2 + r, r, r, 1 + iw - r, 1 + r, r, r, 3 + r)
    defs = ('<clipPath id="c"><path d="%s"/></clipPath>' % inner + radial("g", w / 2, 2 + y, iw / 2, y, glass, glass_edge)
            + radial("m", w / 2, 2 + ih * 0.618, iw / 2, ih * 0.618, centre, rim))      # brightest below the middle, as in gtk.css
    body = (fill + '<path d="%s %s" fill="%s" fill-rule="evenodd"/>' % (outer, inner, edge[0])
            + '<path d="%s" fill="url(#m)"/><path d="%s" fill="url(#g)" clip-path="url(#c)"/>' % (inner, wave)
            + '<path d="%s" fill="%s" fill-opacity="%g" clip-path="url(#c)"/>' % (line, light[0], light[1]))
    if not around:
        return w, h + 1, '<path d="%s %s" fill="%s" fill-rule="evenodd"/>' % (pill(0, 0, w, h + 1), outer, above) + body, defs
    m, W, H = MARGIN, w + 2 * MARGIN, h + 2 * MARGIN
    hole = "M%d,%d h%d v%d h-%d Z %s" % (-m, 1 - m, W, H, W, outer)
    blur = '<filter id="%s" filterUnits="userSpaceOnUse" x="-9" y="-9" width="%d" height="%d"><feGaussianBlur stdDeviation="%g"/></filter>'
    if focused:                   # 0 0 3px 2px @focus_glow
        defs += blur % ("b", w + 18, h + 18, 1.5)
        shadows = '<path d="%s" fill="%s" filter="url(#b)"/>' % (pill(-2, -1, w + 4, h + 4), paint("focus_glow")[0])
    else:
        defs += blur % ("b", w + 18, h + 18, 0.5)
        shadows = ('<path d="%s" fill="#ffffff" fill-opacity="%s" filter="url(#b)"/><path d="%s" fill="#000000" fill-opacity="%s"/>'
                   % (pill(0, 2, w, h), SLOT[1], pill(0, 0, w, h), SLOT[0]))
    defs += '<clipPath id="o"><path d="%s" clip-rule="evenodd"/></clipPath>' % hole
    return W, H, ('<g transform="translate(%d,%d)"><path d="%s" fill="%s" fill-rule="evenodd"/><g clip-path="url(#o)">%s</g>%s</g>'
                  % (m, m - 1, hole, bg, shadows, body)), defs


MARGIN = 4                        # as in button_image() of _denim.scss
for name, state, focused in (("normal", "", False), ("hover", "_hover", False), ("pressed", "_pressed", False), ("insensitive", "_ins", False),
                             ("focus", "", True), ("focus-hover", "_hover", True), ("focus-pressed", "_pressed", True)):
    svg("button-%s-pill" % name, *button_svg(102, 29, state, focused, around=True))
    svg("button-%s-round" % name, *button_svg(30, 30, state, focused))

edge = shade(bg, 0.5)
KNOB = gradient("k", mix(knob, "#ffffff", 0.35), knob)
for name, track, x in (("toggle-off", gradient("t", mix(trough, "#000000", 0.25), trough), 13),
                       ("toggle-on", gradient("t", shade(accent, 0.85), accent), 33)):
    svg(name, 46, 26, '<rect x="0.5" y="1.5" width="45" height="23" rx="11.5" fill="url(#t)" stroke="%s"/>'
        '<circle cx="%d" cy="13" r="9.5" fill="url(#k)" stroke="%s"/>' % (edge, x, edge), track + KNOB)

# the dot under an open window, as in the dock of GNOME Shell. St can't place a background image at an edge, but it
# scales one to the height of the panel (background-size: contain): hence a narrow image, twice the size of a 40px panel
dots = accent, shade(accent, 1.45)
if sum(abs(a - b) for a, b in zip(rgb(accent), rgb(panel))) < 100:       # wine red on cranberry (Denim-Holiday): gold instead
    dots = mix(g("accent_fg"), accent, 0.25), g("accent_fg")
for suffix, c in zip(("", "-focus"), dots):
    dot = '<circle cx="%%d" cy="%%d" r="5.5" fill="%s" stroke="#000000" stroke-opacity="0.45" stroke-width="2"/>' % c
    svg("running%s-bottom" % suffix, 40, 80, dot % (20, 72))
    svg("running%s-left" % suffix, 80, 40, dot % (8, 20))
    svg("running%s-right" % suffix, 80, 40, dot % (72, 20))

line = mix(bg, fg, 0.5)
OFF, ON = 'fill="%s" stroke="%s"' % (trough, line), 'fill="%s" stroke="%s"' % (check, shade(check, 0.6))
BOX, RING = '<rect x="2.5" y="2.5" width="15" height="15" rx="4" %s/>', '<circle cx="10" cy="10" r="7.5" %s/>'
svg("checkbox-off", 20, 20, BOX % OFF)
svg("checkbox", 20, 20, BOX % ON + '<path d="M6.2 10.4 L8.9 13.1 L13.9 7.1" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
svg("radio-off", 20, 20, RING % OFF)
svg("radio", 20, 20, RING % ON + '<circle cx="10" cy="10" r="3" fill="#ffffff"/>')

for side, d in (("left", "M10 3.5 L5.5 8 L10 12.5"), ("right", "M6 3.5 L10.5 8 L6 12.5")):
    for suffix, c in (("", fg), ("-hover", g("focus_color"))):
        svg("calendar-arrow-%s%s" % (side, suffix), 16, 16,
            '<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' % (d, c))
close = button_svg(26, 25, "", fill='<path d="%s" fill="%s"/>' % (pill(0, 1, 26, 25), denim))
svg("close", close[0], close[1], close[2] + '<path d="M9 9.5 L17 17.5 M17 9.5 L9 17.5" stroke="%s" stroke-width="2" stroke-linecap="round"/>'
    % g("button_fg"), close[3])
for suffix, c in (("", line), ("-hover", g("selected_bg_color"))):
    svg("add-workspace" + suffix, 35, 200, '<rect x="0.5" y="0.5" width="40" height="199" rx="6" fill="%s" stroke="%s"/>'
        '<path d="M17.5 92 V108 M9.5 100 H25.5" stroke="%s" stroke-width="2.5" stroke-linecap="round"/>' % (mix(bg, fg, 0.05), c, c))
svg("trash-icon", 400, 120, '<rect x="0.5" y="0.5" width="399" height="140" rx="10" fill="%s" stroke="%s"/>'
    '<path d="M186 48 H214 M195 48 V43 H205 V48 M189 52 L191 80 H209 L211 52 M197 57 V74 M203 57 V74" fill="none" stroke="%s" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>' % (bg, error, fg))
ripple = Image.new("RGBA", (104, 104))
px = ripple.load()
for y in range(104):
    for x in range(104):
        d = ((x + 0.5) ** 2 + (y + 0.5) ** 2) ** 0.5 / 104      # a quarter circle around the hot corner
        if d < 1:
            px[x, y] = rgb(g("focus_color")) + (round(150 * d ** 3 * min(1, (1 - d) * 104)),)
ripple.save(os.path.join(ASSETS, "corner-ripple.png"), optimize=True)

# ---- stylesheet ---------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    with open(os.path.join(tmp, "_colors.scss"), "w") as f:
        f.writelines("$%s: %s;\n" % kv for kv in COLORS.items())
    css = subprocess.run(["sassc", "-I", tmp, "-I", HERE, os.path.join(HERE, "cinnamon.scss")],
                         check=True, capture_output=True, text=True).stdout
css = re.sub(r"(transition-duration: \d+)ms", r"\1", css)     # Cinnamon's St takes a bare number; with a unit it reads 0
css = re.sub(r'url\("([^"/]+)"\)', r'url("assets/\1")', css)
for name in set(re.findall(r'url\("([^"]+)"\)', css)):
    if not os.path.exists(os.path.join(OUT, name)):
        raise SystemExit("cinnamon.css names a missing image: " + name)
css = css.replace('@charset "UTF-8";\n', "")
with open(os.path.join(OUT, "cinnamon.css"), "w", encoding="utf-8") as f:
    f.write("/* %s: Cinnamon. Made by assets-src/cinnamon/make-cinnamon.py, do not edit: change _denim.scss there.\n"
            "   Based on the default theme of Cinnamon (linuxmint/cinnamon). License: GPL-2.0-or-later, see LICENSE. */\n"
            % os.path.basename(THEME) + css)
print("built", OUT)
