#!/usr/bin/env python3
"""Builds the Cinnamon part of this Denim theme into ../../cinnamon (cinnamon.css and its images).

  python3 make-cinnamon.py          (needs Pillow and sassc)

The colours are the @define-color lines at the top of ../../gtk-3.0/gtk.css and the denim is
gtk-3.0/assets/denim.png, so run it again after a change there instead of editing the results.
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
GTK = dict(re.findall(r"@define-color\s+(\w+)\s+(#[0-9A-Fa-f]{6});", open(os.path.join(GTK3, "gtk.css"), encoding="utf-8").read()))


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
bg, fg = g("base_color"), g("fg_color")          # menus and dialogs, as in gnome-shell/overrides.css
denim, accent = g("denim_color"), g("accent_color")
error = g("destructive_color")
check = GTK.get("check_color", g("selected_bg_color"))
knob = mix(bg, fg, 0.55)
trough = mix(bg, "#000000", 0.35)
COLORS = {
    # names that upstream/ uses
    "bg_color": bg, "fg_color": fg, "base_color": mix(bg, fg, 0.05), "panel_bg": bg,
    "error_color": error, "error_bg_color": error, "destructive_bg_color": error, "destructive_color": error,
    "success_color": "#8FB573", "success_bg_color": "#5E7F3C", "warning_color": "#E0B050", "warning_bg_color": "#9A6B1C",
    "notification_badge_bg_color": error, "accent_color": g("focus_color"), "accent_bg_color": g("selected_bg_color"),
    "large_icon_color": mix(bg, fg, 0.4), "light_text_color": mix(bg, fg, 0.7),
    "light_bg_color": mix(bg, fg, 0.08), "light_base_color": mix(bg, fg, 0.13),
    "lighter_bg_color": mix(bg, fg, 0.13), "lightest_bg_color": mix(bg, fg, 0.22),
    "link_color": g("link_color"), "borders_color": mix(bg, fg, 0.22), "shadow_color": "rgba(0, 0, 0, 0.5)",
    "insensitive_fg_color": mix(bg, fg, 0.45),
    # names of _denim.scss and _legacy.scss
    "denim": denim, "denim_hover": mix(denim, "#ffffff", 0.15), "denim_pressed": mix(denim, "#000000", 0.45),
    "button_fg": g("button_fg"), "accent": accent, "accent_light": shade(accent, 1.45), "accent_fg": g("accent_fg"),
    "destructive_fg": GTK.get("destructive_fg", mix(error, "#ffffff", 0.3)), "focus": g("focus_color"),
    "selected_bg": g("selected_bg_color"), "selected_fg": g("selected_fg_color"),
    "text_color": g("text_color"), "entry_bg": mix(bg, "#000000", 0.2),
    "hover_bg": mix(bg, fg, 0.13), "pressed_bg": mix(bg, fg, 0.22),
    "tooltip_bg": g("tooltip_bg_color"), "tooltip_fg": g("tooltip_fg_color"), "knob": knob, "trough": trough,
}

# ---- images -------------------------------------------------------------------------------------------
# the denim as one wide image (whole tiles): St then repeats it less often
tile = Image.open(os.path.join(GTK3, "assets", "denim.png")).convert("RGB")
w, h = (-(-1000 // tile.width) * tile.width, -(-120 // tile.height) * tile.height)
cloth = Image.new("RGB", (w, h))
for y in range(0, h, tile.height):
    for x in range(0, w, tile.width):
        cloth.paste(tile, (x, y))
for name, over, f in (("denim", "#000000", 0), ("denim-hover", "#ffffff", 0.15), ("denim-pressed", "#000000", 0.45)):
    Image.blend(cloth, Image.new("RGB", cloth.size, rgb(over)), f).save(os.path.join(ASSETS, name + ".png"), optimize=True)


def svg(name, w, h, body, defs=""):
    with open(os.path.join(ASSETS, name + ".svg"), "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s</svg>\n'
                % (w, h, w, h, "<defs>%s</defs>" % defs if defs else "", body))


def gradient(i, top, bottom):
    return ('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
            '<stop offset="1" stop-color="%s"/></linearGradient>' % (i, top, bottom))


edge = shade(bg, 0.5)
KNOB = gradient("k", mix(knob, "#ffffff", 0.35), knob)
for name, track, x in (("toggle-off", gradient("t", mix(trough, "#000000", 0.25), trough), 13),
                       ("toggle-on", gradient("t", shade(accent, 0.85), accent), 33)):
    svg(name, 46, 26, '<rect x="0.5" y="1.5" width="45" height="23" rx="11.5" fill="url(#t)" stroke="%s"/>'
        '<circle cx="%d" cy="13" r="9.5" fill="url(#k)" stroke="%s"/>' % (edge, x, edge), track + KNOB)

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
svg("close", 26, 26, '<circle cx="13" cy="13" r="12" fill="%s" stroke="#1a1b1d"/>'
    '<path d="M9 9 L17 17 M17 9 L9 17" stroke="%s" stroke-width="2" stroke-linecap="round"/>' % (denim, g("button_fg")))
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
