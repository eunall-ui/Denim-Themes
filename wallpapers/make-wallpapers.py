#!/usr/bin/env python3
"""Denim wallpapers as small SVG files: the twill of each theme's buttons (assets-src/denim.svg), drawn with
wider stripes, under a tint of a deeper colour, a fine grain and a soft, wide vignette.

usage: make-wallpapers.py [--grain 0.35] [--tile 18] [--holiday-tile 18] [--gold [--gold-width 1.35] [--glitter]] [--out DIR]
The image is 1920x1080 units and scales to any screen; --tile is the period of the pattern in those units
(the buttons use 6, the screenshots 12). --gold makes the Holiday one look like gift wrap: thin gold
lines between the stripes (--glitter adds a dotted line of gold between them)."""
import argparse, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))   # the folder with the Denim-* themes
ap = argparse.ArgumentParser(); ap.add_argument("--tile", type=float, default=18); ap.add_argument("--out", default=HERE)
ap.add_argument("--holiday-tile", type=float, default=18); ap.add_argument("--glitter", action="store_true")
ap.add_argument("--grain", type=float, default=0.35)   # opacity of a fine film grain over the image (0 = none)
ap.add_argument("--gold", action="store_true")   # off by default: the gold was tiring on the eyes
ap.add_argument("--gold-width", type=float, default=1.35)   # the gold lines keep this width, whatever the tile
a = ap.parse_args()
# tint over the denim (colour, opacity), as in the screenshots
TINT = {"Beach": ("#5d7f99", 0.55), "Mid": ("#3c4f66", 0.5), "Dark": ("#24272d", 0.45), "Holiday": ("#5a2a2e", 0.45)}
W, H = 1920, 1080
# film grain: fractal noise made grey, drawn in "overlay" mode so it lightens and darkens the colour beneath it
GRAIN = '''<filter id="n" x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" stitchTiles="stitch"/>
<feColorMatrix type="matrix" values="0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0 0 0 0 1"/></filter>
'''
GOLD = '''<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#f6e3a1"/><stop offset="0.3" stop-color="#c9a13f"/><stop offset="0.55" stop-color="#fff1c2"/>
<stop offset="0.8" stop-color="#b8892c"/><stop offset="1" stop-color="#e8cc7a"/></linearGradient>'''
for name, (tint, k) in TINT.items():
    src = open(os.path.join(ROOT, "Denim-" + name, "assets-src", "denim.svg")).read()
    base = re.search(r'<rect[^>]*fill="(#[0-9a-fA-F]{6})"', src).group(1)
    strokes = re.findall(r'stroke="(#[0-9a-fA-F]{6})" stroke-width="([0-9.]+)"', src)
    light, lw = strokes[0]; dark, dw = strokes[-1]
    holiday = name == "Holiday"
    t = a.holiday_tile if holiday else a.tile
    s = t / 6                            # the tile of denim.svg is 6 units
    def lines(off, w, c, extra=""):
        return "".join('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="square"%s/>'
                       % (o - 2 * t, t * 2, o + t, -t, c, w, extra) for o in (off, off + t, off + 2 * t))
    body = lines(0, float(lw) * s, light) + lines(t / 2, float(dw) * s, dark)
    defs = gold = ""
    if holiday and a.gold:   # gift wrap: a thin gold line in the plain band between rib and groove, above the tint so it shines
        g = lines(t / 4 + float(lw) * s / 4, a.gold_width, "url(#g)")
        if a.glitter:
            g += lines(3 * t / 4 + float(dw) * s / 4, a.gold_width * 2 / 3, "#f3d98a", ' stroke-dasharray="%g %g" opacity="0.8"' % (t / 80, t / 14))
        defs = GOLD + '<pattern id="o" width="%g" height="%g" patternUnits="userSpaceOnUse">%s</pattern>' % (t, t, g)
        gold = '<rect width="%d" height="%d" fill="url(#o)"/>\n' % (W, H)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<!-- Denim-{name} wallpaper: the denim of the buttons with {t:g}-unit stripes{", gold lines" if holiday else ""}, under {k:g} of {tint} and a vignette (GPL-2.0-or-later) -->
<defs>{defs}
<pattern id="d" width="{t:g}" height="{t:g}" patternUnits="userSpaceOnUse"><rect width="{t:g}" height="{t:g}" fill="{base}"/>{body}</pattern>
{GRAIN if a.grain else ""}<radialGradient id="v" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(960 540) scale(2096.6 1179.3)">
<stop offset="0.45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.5"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#d)"/>
<rect width="{W}" height="{H}" fill="{tint}" opacity="{k:g}"/>
{gold}{('<rect width="%d" height="%d" filter="url(#n)" opacity="%g" style="mix-blend-mode:overlay"/>' + chr(10)) % (W, H, a.grain) if a.grain else ""}<rect width="{W}" height="{H}" fill="url(#v)"/>
</svg>
'''
    p = os.path.join(a.out, "denim-%s.svg" % name.lower()); open(p, "w").write(svg); print(os.path.basename(p), len(svg), "bytes")
