#!/usr/bin/env python3
"""The pointed sliders of scales with marks (slider-{horz,vert}-scale-has-marks-{above,below}{,-hover,-active,
-insensitive}{,@2}.png): Adwaita's own images, taken from GTK's resources (gresource), with the outline
recoloured to the outline colour of our scale troughs (shade(@bg_color, 0.5), read from gtk-3.0/gtk.css).
Writes gtk-3.0/assets (from GTK 3's Adwaita) and gtk-4.0/assets (from GTK 4's Default theme).
Needs: gresource (libglib2.0-bin), python3-pil. Run from anywhere: python3 make-mark-sliders.py"""
import colorsys, io, os, re, subprocess
from PIL import Image

THEME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIBS = {"3": ("/usr/lib/x86_64-linux-gnu/libgtk-3.so.0", "/org/gtk/libgtk/theme/Adwaita/assets/"),
        "4": ("/usr/lib/x86_64-linux-gnu/libgtk-4.so.1", "/org/gtk/libgtk/theme/Default/assets/")}

def outline_colour():
    css = open(os.path.join(THEME, "gtk-3.0", "gtk.css")).read()
    hexc = re.search(r"@define-color bg_color #([0-9A-Fa-f]{6});", css).group(1)
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)                      # GTK's shade(): lightness and saturation x 0.5
    return tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l * 0.5, s * 0.5))

def recolour(im, target):
    im = im.convert("RGBA")
    px = list(im.get_flattened_data())
    opaque = [p[:3] for p in px if p[3] == 255]
    fill = max(set(opaque), key=opaque.count)                     # the body of the slider
    d = lambda p: sum((a - b) ** 2 for a, b in zip(p, fill))
    far = max(d(p) for p in opaque)
    rim = [p for p in opaque if d(p) > 0.7 * far]
    border = tuple(sum(c) / len(rim) for c in zip(*rim))          # the outline in Adwaita's image
    v = [b - f for b, f in zip(border, fill)]
    vv = sum(x * x for x in v)
    out = []
    for r, g, b, a in px:
        if a == 0:
            out.append((r, g, b, a)); continue
        if a < 255:                                               # antialiased outer edge: outline over nothing
            out.append(target + (a,)); continue
        w = sum((c - f) * x for c, f, x in zip((r, g, b), fill, v)) / vv   # share of the outline in this pixel
        w = min(max(w, 0.0), 1.0)
        if w < 0.08:
            out.append((r, g, b, a)); continue
        out.append(tuple(round(w * t + (1 - w) * c) for t, c in zip(target, (r, g, b))) + (255,))
    new = Image.new("RGBA", im.size); new.putdata(out)
    return new

target = outline_colour()
for v, (lib, prefix) in LIBS.items():
    dest = os.path.join(THEME, "gtk-%s.0" % v, "assets")
    for o in ("horz", "vert"):
        for side in ("above", "below"):
            for st in ("", "-hover", "-active", "-insensitive"):
                for sc in ("", "@2"):
                    name = "slider-%s-scale-has-marks-%s%s%s.png" % (o, side, st, sc)
                    data = subprocess.run(["gresource", "extract", lib, prefix + name], capture_output=True, check=True).stdout
                    recolour(Image.open(io.BytesIO(data)), target).save(os.path.join(dest, name))
print("outline #%02X%02X%02X, written to gtk-3.0/assets and gtk-4.0/assets" % target)
