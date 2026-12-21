#!/usr/bin/env python3
"""Denim wallpapers as small SVG files: the twill of each theme's buttons (assets-src/denim.svg), drawn with
wider stripes, under a tint of a deeper colour, a fine grain and a soft, wide vignette.

usage: make-wallpapers.py [--grain 0.35] [--motifs 0.55] [--tile 18] [--holiday-tile 18] [--gold [--gold-width 1.35] [--glitter]] [--out DIR]
The image is 1920x1080 units and scales to any screen; --tile is the period of the pattern in those units
(the buttons use 6, the screenshots 12). The Holiday one has small trees, gingerbread men, stars,
snowflakes, candy canes and baubles scattered over it (--motifs 0 for none). --gold makes the Holiday one look like gift wrap: thin gold
lines between the stripes (--glitter adds a dotted line of gold between them)."""
import argparse, os, random, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))   # the folder with the Denim-* themes
ap = argparse.ArgumentParser(); ap.add_argument("--tile", type=float, default=18); ap.add_argument("--out", default=HERE)
ap.add_argument("--holiday-tile", type=float, default=18); ap.add_argument("--glitter", action="store_true")
ap.add_argument("--grain", type=float, default=0.35)   # opacity of a fine film grain over the image (0 = none)
ap.add_argument("--motifs", type=float, default=0.55)   # opacity of the Holiday motifs (0 = none)
ap.add_argument("--gold", action="store_true")   # off by default: the gold was tiring on the eyes
ap.add_argument("--gold-width", type=float, default=1.35)   # the gold lines keep this width, whatever the tile
a = ap.parse_args()
# tint over the denim (colour, opacity), as in the screenshots
TINT = {"Beach": ("#5d7f99", 0.55), "Mid": ("#3c4f66", 0.5), "Dark": ("#24272d", 0.45), "Holiday": ("#5a2a2e", 0.45)}
W, H = 1920, 1080
# Holiday: small flat motifs (drawn here, no emoji font), each in a 40x40 box centred on (20,20), scattered
# over a staggered grid with a little jitter, turn and size, never the same one twice in a row
SYM = {
"tree": '<path d="M20 3 L29 15 H25 L32 25 H27 L35 35 H5 L13 25 H8 L15 15 H11 Z" fill="#2f6b2a"/>'
        '<path d="M20 3 L29 15 H25 L32 25 H27 L35 35 H20 Z" fill="#285d24"/>'
        '<rect x="17.5" y="35" width="5" height="4" fill="#6b4226"/>'
        '<circle cx="14" cy="27" r="1.6" fill="#e9c46a"/><circle cx="24" cy="19" r="1.6" fill="#f4efdc"/><circle cx="26" cy="30" r="1.6" fill="#c84b55"/>',
"gingerbread": '<g fill="#c0844a" stroke="#c0844a" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">'
        '<circle cx="20" cy="9" r="5" stroke="none" />'
        '<path d="M20 15 L20 26 M20 18 L10 21 M20 18 L30 21 M20 26 L13 36 M20 26 L27 36" fill="none"/>'
        '<path d="M15 16 H25 V27 H15 Z"/></g>'
        '<g fill="#f4efdc"><circle cx="18" cy="8" r="0.9"/><circle cx="22" cy="8" r="0.9"/>'
        '<circle cx="20" cy="19" r="1.1"/><circle cx="20" cy="23" r="1.1"/></g>'
        '<path d="M17.8 11 Q20 12.8 22.2 11" stroke="#f4efdc" stroke-width="0.9" fill="none" stroke-linecap="round"/>'
        '<path d="M9 20.4 l1.6 1.4 M31 20.4 l-1.6 1.4 M13.6 34 l1.8 0.6 M26.4 34 l-1.8 0.6" stroke="#f4efdc" stroke-width="0.9" stroke-linecap="round"/>',
"star": '<path d="M20 4 L24.2 14.6 L35.4 15.2 L26.8 22.4 L29.6 33.4 L20 27.2 L10.4 33.4 L13.2 22.4 L4.6 15.2 L15.8 14.6 Z" fill="#d8b75e" stroke="#d8b75e" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M20 4 L24.2 14.6 L35.4 15.2 L26.8 22.4 L29.6 33.4 L20 27.2 Z" fill="#c4a14a"/>',
"snowflake": '<g stroke="#f4efdc" stroke-width="2.2" stroke-linecap="round" fill="none">'
        + "".join('<path d="M20 20 V5 M20 10 l-4 -4 M20 10 l4 -4" transform="rotate(%d 20 20)"/>' % r for r in range(0, 360, 60)) + '</g>',
"cane": '<path d="M24 36 V13 a6 6 0 0 0 -12 0" stroke="#f4efdc" stroke-width="5" fill="none" stroke-linecap="round"/>'
        '<path d="M24 36 V13 a6 6 0 0 0 -12 0" stroke="#c84b55" stroke-width="5" fill="none" stroke-dasharray="3 3.5" stroke-linecap="butt"/>',
"bauble": '<circle cx="20" cy="23" r="12" fill="#2f6b2a"/><path d="M8.3 20.5 Q20 25 31.7 20.5" stroke="#d8b75e" stroke-width="2" fill="none"/>'
        '<circle cx="16" cy="19" r="2.5" fill="#fff" opacity="0.35"/><rect x="17" y="8.5" width="6" height="4" rx="1" fill="#d8b75e"/>'
        '<path d="M20 8.5 V5" stroke="#d8b75e" stroke-width="1.5"/>',
}
def scatter(seed=11, cols=11, rows=6, size=46, W=1920, H=1080):
    r = random.Random(seed); names = list(SYM); out = []; cw, ch = W / cols, H / rows; last = None
    for j in range(rows):
        for i in range(cols):
            n = r.choice([x for x in names if x != last]); last = n
            x = (i + 0.5 + (j % 2) * 0.5) * cw + r.uniform(-0.22, 0.22) * cw
            y = (j + 0.5) * ch + r.uniform(-0.22, 0.22) * ch
            if x > W + 20: x -= W
            s = size / 40 * r.uniform(0.8, 1.15)
            out.append('<use href="#%s" width="40" height="40" transform="translate(%.0f %.0f) rotate(%.0f) scale(%.2f) translate(-20 -20)"/>' % (n, x, y, r.uniform(-18, 18), s))
    return "".join('<symbol id="%s" viewBox="0 0 40 40" overflow="visible">%s</symbol>' % (k, v) for k, v in SYM.items()), "\n".join(out)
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
    defs = gold = motifs = sym = ""
    if holiday and a.motifs:   # above the tint, under the grain and the vignette
        sym, uses = scatter()
        motifs = '<g opacity="%g">\n%s\n</g>\n' % (a.motifs, uses)
    if holiday and a.gold:   # gift wrap: a thin gold line in the plain band between rib and groove, above the tint so it shines
        g = lines(t / 4 + float(lw) * s / 4, a.gold_width, "url(#g)")
        if a.glitter:
            g += lines(3 * t / 4 + float(dw) * s / 4, a.gold_width * 2 / 3, "#f3d98a", ' stroke-dasharray="%g %g" opacity="0.8"' % (t / 80, t / 14))
        defs += GOLD + '<pattern id="o" width="%g" height="%g" patternUnits="userSpaceOnUse">%s</pattern>' % (t, t, g)
        gold = '<rect width="%d" height="%d" fill="url(#o)"/>\n' % (W, H)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<!-- Denim-{name} wallpaper: the denim of the buttons with {t:g}-unit stripes{", holiday motifs" if holiday and a.motifs else ""}{", gold lines" if holiday and a.gold else ""}, under {k:g} of {tint} and a vignette (GPL-2.0-or-later) -->
<defs>{defs}
<pattern id="d" width="{t:g}" height="{t:g}" patternUnits="userSpaceOnUse"><rect width="{t:g}" height="{t:g}" fill="{base}"/>{body}</pattern>
{GRAIN if a.grain else ""}<radialGradient id="v" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(960 540) scale(2096.6 1179.3)">
<stop offset="0.45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.5"/></radialGradient>{chr(10) + sym if sym else ""}
</defs>
<rect width="{W}" height="{H}" fill="url(#d)"/>
<rect width="{W}" height="{H}" fill="{tint}" opacity="{k:g}"/>
{motifs}{gold}{('<rect width="%d" height="%d" filter="url(#n)" opacity="%g" style="mix-blend-mode:overlay"/>' + chr(10)) % (W, H, a.grain) if a.grain else ""}<rect width="{W}" height="{H}" fill="url(#v)"/>
</svg>
'''
    p = os.path.join(a.out, "denim-%s.svg" % name.lower()); open(p, "w").write(svg); print(os.path.basename(p), len(svg), "bytes")
