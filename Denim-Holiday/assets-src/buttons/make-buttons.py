#!/usr/bin/env python3
"""Rebuilds the GTK 3 / GTK 4 button images from the SVGs in this folder.

  python3 make-buttons.py          (needs Pillow and rsvg-convert)

For each state it writes into ../../gtk-3.0/assets and ../../gtk-4.0/assets, at 1x and @2x:
  button-<state>.png        the rim of the glass (border-image; the inside, 4px from the edge, is cleared)
  button-<state>-mid.png    the middle column of the glass, stretched by GTK over the denim
  button-<state>-combo.png  the rim with square left corners, for the combo box with entry
  button-<state>-pill-l.png, -pill-m.png, -pill-r.png
                            the pill-shaped buttons in three pieces: the left and right halves of the glass
                            keep their aspect ratio (CSS: background-size auto 100%), so a curve in the glass
                            keeps its shape at any width, and the 1px middle column is stretched between them.
                            For the states in FULL_PILL the pieces come from the whole glass (rows 0..29,
                            rendered at 4x); for the others all three are the middle column of the glass.
  button-<state>-pill-full.png
                            the whole glass in one piece, stretched over small widgets (the scale and
                            switch sliders), where two halves could leave a seam at an odd width.
  button-<state>-pill-full-v.png, -pill-t.png, -pill-mv.png, -pill-b.png
                            the same turned on its side (gloss on the left), for the vertical scrollbar sliders.
  button-<state>-glass-l.png, -glass-m.png, -glass-r.png, -glass-full.png
                            the glass of the buttons: as the pill pieces, but without the rim, at BUTTON_GLASS.
  button-<state>-big.png    (gtk-3.0 only) the glass without its rim, with a wider middle: stretched over the big
                            picture buttons of Cinnamon's settings, where a rim would become a thick band.
The SVGs are the Carbonfibre glass overlays (32x32, overlay_border 6) without the background-coloured
mask of the GTK 2 version: in GTK 3/4 the corners are clipped by CSS (border-radius: 5px).
"""
import os, re, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = [os.path.join(HERE, "..", "..", v, "assets") for v in ("gtk-3.0", "gtk-4.0")]
STATES = (("normal", "button-normal"), ("prelight", "button-prelight"), ("pressed", "button-pressed"), ("insensitive", "button-ins"))
tmp = tempfile.mkdtemp()
# states whose SVG is drawn for the pill buttons (square, the glass is rows 0..29 and spans the whole
# width, e.g. a curved gloss): their pill pieces are cut from the whole glass. The other states use
# only the middle column of the glass. Add a state here once its SVG is redrawn.
FULL_PILL = {"normal", "pressed", "prelight", "insensitive"}
# as in Denim-Mid: the glass is drawn at this opacity (0..1) over the denim (Denim-Dark uses 0.6); at full strength its white
# gloss looks too light on the dark theme. Try e.g. GLASS_OPACITY=0.5 python3 make-buttons.py
GLASS_OPACITY = float(os.environ.get("GLASS_OPACITY", "0.8"))


def faded(pic):
    if GLASS_OPACITY >= 1:
        return pic
    r, g, b, a = pic.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda v: int(round(v * GLASS_OPACITY)))))


# the strength of the "~" glass of the buttons (1 = as in the SVG) for each state
BUTTON_GLASS = {"normal": 0.8, "prelight": 0.8, "pressed": 0.8, "insensitive": 0.8}


def strength(pic, st):
    pic = pic.copy()
    pic.putalpha(pic.getchannel("A").point(lambda v: min(255, int(round(v * BUTTON_GLASS[st])))))
    return pic


def rimless(name):
    """The path of a copy of the SVG without the two rectangles of its rim."""
    svg = open(os.path.join(HERE, name + ".svg")).read()
    for rim in ("rect2812", "rect2"):
        svg = re.sub(r'<rect\b[^>]*?\bid="%s"[^>]*?/>' % rim, "", svg, flags=re.S)
    src = os.path.join(tmp, name + "-rimless.svg")
    with open(src, "w") as f:
        f.write(svg)
    return src


def button_glass(name, k):
    """The glass of the buttons: no rim (CSS draws the edge and its light), without the empty margin of the SVG."""
    src = rimless(name)
    subprocess.run(["rsvg-convert", "-w", str(128 * k), "-h", str(128 * k), src, "-o", src + ".png"], check=True)
    return Image.open(src + ".png").convert("RGBA").crop((5 * k, 5 * k, 123 * k, 115 * k))


def render(name, px):
    out = os.path.join(tmp, "%s-%d.png" % (name, px))
    subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), os.path.join(HERE, name + ".svg"), "-o", out], check=True)
    return Image.open(out).convert("RGBA")


def big_glass(name, k):
    """The glass without the two rectangles of its rim, the halves 32 units apart (the middle column repeated)."""
    src = rimless(name)
    q = 8 * k        # pixels per unit; halved at the end
    subprocess.run(["rsvg-convert", "-w", str(32 * q), "-h", str(32 * q), src, "-o", src + ".png"], check=True)
    im = Image.open(src + ".png").convert("RGBA")
    left, right, top, bottom, mid = int(1.3 * q), int(30.7 * q), int(1.5 * q), int(28.6 * q), 16 * q
    half, gap = mid - left, 32 * q
    out = Image.new("RGBA", (half + gap + right - mid, bottom - top))
    out.paste(im.crop((left, top, mid, bottom)), (0, 0))
    out.paste(im.crop((mid, top, mid + 1, bottom)).resize((gap, bottom - top)), (half, 0))
    out.paste(im.crop((mid, top, right, bottom)), (half + gap, 0))
    return out.resize((out.width // 2, out.height // 2), Image.LANCZOS)


def ring(im, inset):
    out = im.copy(); p = out.load()
    for y in range(inset, im.height - inset):
        for x in range(inset, im.width - inset):
            p[x, y] = (0, 0, 0, 0)
    return out


def square_left(im, r):
    out = im.copy(); s = im.load(); p = out.load(); h = im.height
    for y in range(r):
        for x in range(r):
            p[x, y] = s[r, y] if y <= x else s[x, r]
            yb = h - 1 - y
            p[x, yb] = s[r, yb] if y <= x else s[x, h - 1 - r]
    return out


for k in (1, 2):
    suf = "@2" if k == 2 else ""
    for st, name in STATES:
        im = render(name, 32 * k)
        parts = {"button-%s" % st: ring(im, 4 * k),
                 "button-%s-mid" % st: im.crop((16 * k, 4 * k, 16 * k + 1, 28 * k)),
                 "button-%s-combo" % st: square_left(ring(im, 4 * k), 6 * k),
                 }
        # pill buttons; the stroke and the side shading are drawn by CSS, so they follow border-radius
        if st in FULL_PILL:
            # rendered at 4x, so the curve stays sharp when GTK scales it
            big = render(name, 128 * k).crop((0, 0, 128 * k, 116 * k))
            parts["button-%s-pill-l" % st] = big.crop((0, 0, 64 * k, 116 * k))
            parts["button-%s-pill-m" % st] = big.crop((64 * k, 0, 64 * k + 1, 116 * k))
            parts["button-%s-pill-r" % st] = big.crop((64 * k, 0, 128 * k, 116 * k))
            parts["button-%s-pill-full" % st] = big
        else:
            # the middle column without the outer stroke (rows 1..29); the side pieces get the
            # same aspect ratio as the FULL_PILL ones (16:29), so all states have the same layout
            col = im.crop((16 * k, 1 * k, 16 * k + 1, 30 * k))
            parts["button-%s-pill-l" % st] = parts["button-%s-pill-r" % st] = col.resize((16 * k, 29 * k))
            parts["button-%s-pill-m" % st] = col
            parts["button-%s-pill-full" % st] = col.resize((32 * k, 29 * k))
        # the same glass turned on its side, for the vertical scrollbar sliders (gloss on the left)
        parts["button-%s-pill-full-v" % st] = parts["button-%s-pill-full" % st].transpose(Image.Transpose.ROTATE_90)
        # the three pill pieces turned the same way (top, 1px middle row, bottom), for the vertical scrollbar
        # sliders, which are sliced like the buttons: the ends keep their curve and only the middle is repeated
        for a, b in (("t", "r"), ("mv", "m"), ("b", "l")):
            parts["button-%s-pill-%s" % (st, a)] = parts["button-%s-pill-%s" % (st, b)].transpose(Image.Transpose.ROTATE_90)
        for n, pic in parts.items():
            for o in OUTS:
                faded(pic).save(os.path.join(o, n + suf + ".png"))
        glass = strength(button_glass(name, k), st)
        w, h = glass.size
        for n, box in (("l", (0, 0, w // 2, h)), ("m", (w // 2, 0, w // 2 + 1, h)), ("r", (w // 2, 0, w, h)), ("full", (0, 0, w, h))):
            for o in OUTS:
                glass.crop(box).save(os.path.join(o, "button-%s-glass-%s%s.png" % (st, n, suf)))
        strength(big_glass(name, k), st).save(os.path.join(OUTS[0], "button-%s-big%s.png" % (st, suf)))
print("button images rebuilt in", ", ".join(os.path.normpath(o) for o in OUTS))
