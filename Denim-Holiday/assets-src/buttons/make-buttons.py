#!/usr/bin/env python3
"""Rebuilds the GTK 3 / GTK 4 button images from the SVGs in this folder.

  python3 make-buttons.py          (needs Pillow and rsvg-convert)

For each state it writes into ../../gtk-3.0/assets and ../../gtk-4.0/assets, at 1x and @2x:
  button-<state>.png        the rim of the glass (border-image; the inside, 4px from the edge, is cleared)
  button-<state>-mid.png    the middle column of the glass, stretched by GTK over the denim
  button-<state>-combo.png  the rim with square left corners, for the combo box with entry
  button-<state>-pill-m.png the middle column of the whole glass (rows 0..29, rendered at 4x), read by
                            ../xfwm4/make-xfwm4.py.
  button-<state>-glass-l.png, -glass-r.png, -glass-full.png
                            the "~" glass of the buttons, drawn by this script at BUTTON_GLASS; the middle is
                            a gradient in gtk.css (@button_glass): change both. -l and -r hold the ends of
                            a pill and, below them, the halves of a round button.
  slider-<state>-glass-l.png, -glass-r.png, -glass-t.png, -glass-b.png
                            the same glass drawn for the scrollbar sliders (12px thick): the ends of the horizontal
                            one, and turned on their side (glass on the left) the ends of the vertical one.
  switch-<state>-glass.png  the same glass drawn for the sliders of the switches (21x14px), in one piece.
  button-<state>-big.png    (gtk-3.0 only) the same wave drawn for a bigger size: stretched over the big
                            picture buttons of Cinnamon's settings.
The SVGs are the Carbonfibre glass overlays (32x32, overlay_border 6) without the background-coloured
mask of the GTK 2 version: in GTK 3/4 the corners are clipped by CSS (border-radius: 5px).
"""
import os, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = [os.path.join(HERE, "..", "..", v, "assets") for v in ("gtk-3.0", "gtk-4.0")]
STATES = (("normal", "button-normal"), ("prelight", "button-prelight"), ("pressed", "button-pressed"), ("insensitive", "button-ins"))
tmp = tempfile.mkdtemp()
# as in Denim-Mid: the glass is drawn at this opacity (0..1) over the denim (Denim-Dark uses 0.6); at full strength its white
# gloss looks too light on the dark theme. Try e.g. GLASS_OPACITY=0.5 python3 make-buttons.py
GLASS_OPACITY = float(os.environ.get("GLASS_OPACITY", "0.8"))


def faded(pic):
    if GLASS_OPACITY >= 1:
        return pic
    r, g, b, a = pic.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda v: int(round(v * GLASS_OPACITY)))))


# the "~" glass of the buttons, for each state: its opacity at the middle of the wave, where it is brightest, and at
# the top and side edges. The same numbers are in gtk.css: @button_glass* and @button_glass_edge*.
BUTTON_GLASS = {"normal": (0.15, 0.1), "prelight": (0.2, 0.15), "pressed": (0.112, 0.075), "insensitive": (0.09, 0.06)}


# The wave: its level part lies at 10 of the 27px; its ends are 13 x 8px and leave
# the level part with no jump in curvature. gtk.css holds the height of the level part too (37.04%).
def wave(w, h, path, mid, st, k, cx=None, rx=None):
    """A glass of w x h px, k times as large. The wave is point symmetric; mid is the height of its level part.
    The light is an ellipse around the middle of the wave that reaches the top and, unless cx and rx say
    otherwise, the sides."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><radialGradient id="g" gradientUnits="userSpaceOnUse"'
           ' cx="0" cy="0" r="1" gradientTransform="matrix(%g,0,0,%g,%g,%g)"><stop offset="0" stop-color="#fff" stop-opacity="%g"/>'
           '<stop offset="1" stop-color="#fff" stop-opacity="%g"/></radialGradient><path fill="url(#g)" d="%s"/></svg>'
           % ((w, h, rx or w / 2, mid, w / 2 if cx is None else cx, mid) + BUTTON_GLASS[st] + (path,)))
    src = os.path.join(tmp, "wave.svg")
    with open(src, "w") as f:
        f.write(svg)
    subprocess.run(["rsvg-convert", "-z", str(k), src, "-o", src + ".png"], check=True)
    return Image.open(src + ".png").convert("RGBA")


def button_glass(st, k):
    """The glass of a button with one line of text: the whole of it (30px wide, a round button), and its left and
    right 15px as the ends of a pill. The middle of a pill (a gradient in gtk.css) takes the inner INNER of
    the radius of the light, its ends the rest. Each end is at the top of an image 3 times as high, with the
    half of the round button at the bottom; gtk.css shows the one or the other. The gap keeps them apart."""
    path, mid, INNER = "M0,0H30 V2 C28,10 23.5,10 17,10 H13 C6.5,10 2,10 0,18 Z", 10, 0.7
    full = wave(30, 27, path, mid, st, 4 * k)
    w, h = full.size
    rx = 15 / (1 - INNER)
    ends = []
    for x, cx in ((0, rx), (w // 2, 30 - rx)):
        box = (x, 0, x + w // 2, h)
        im = Image.new("RGBA", (w // 2, 3 * h), (255, 255, 255, 0))
        im.paste(wave(30, 27, path, mid, st, 4 * k, cx, rx).crop(box), (0, 0))
        im.paste(full.crop(box), (0, 2 * h))
        ends.append(im)
    return ends[0], ends[1], full


def slider_glass(st, k):
    """The left and right 7px of the glass of a scrollbar slider, 12px thick. As in the pills, the middle (a gradient in
    gtk.css, 5px high) takes the inner INNER of the radius of the light."""
    path, INNER = "M0,0H14 V1 C13,5 11,5 8,5 H6 C3,5 1,5 0,9 Z", 0.7
    rx = 7 / (1 - INNER)
    return [wave(14, 12, path, 5, st, 4 * k, cx, rx).crop((x * 28 * k, 0, (x + 1) * 28 * k, 48 * k))
            for x, cx in ((0, rx), (1, 14 - rx))]


def switch_glass(st, k):
    """The glass of the slider of a switch."""
    return wave(21, 14, "M0,0H21 V1 C19.6,5 16.5,5 12,5 H9 C4.5,5 1.4,5 0,9 Z", 5, st, 4 * k)


def render(name, px):
    out = os.path.join(tmp, "%s-%d.png" % (name, px))
    subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), os.path.join(HERE, name + ".svg"), "-o", out], check=True)
    return Image.open(out).convert("RGBA")


def big_glass(st, k):
    """The same wave, drawn for the big picture buttons."""
    return wave(92, 66, "M0,0H92 V3.44444 C86.7692,24.4444 75,24.4444 58,24.4444 H34 C17,24.4444 5.23077,24.4444 0,45.4444 Z", 24.4444, st, 2 * k)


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
        # the middle column of the whole glass, for the Xfwm4 frames
        parts["button-%s-pill-m" % st] = render(name, 128 * k).crop((64 * k, 0, 64 * k + 1, 116 * k))
        for n, pic in parts.items():
            for o in OUTS:
                faded(pic).save(os.path.join(o, n + suf + ".png"))
        for n, glass in zip(("l", "r", "full"), button_glass(st, k)):
            for o in OUTS:
                glass.save(os.path.join(o, "button-%s-glass-%s%s.png" % (st, n, suf)))
        left, right = slider_glass(st, k)
        turn = Image.Transpose.ROTATE_90
        for n, glass in (("slider-%s-glass-l", left), ("slider-%s-glass-r", right), ("slider-%s-glass-t", right.transpose(turn)),
                         ("slider-%s-glass-b", left.transpose(turn)), ("switch-%s-glass", switch_glass(st, k))):
            for o in OUTS:
                glass.save(os.path.join(o, n % st + suf + ".png"))
        big_glass(st, k).save(os.path.join(OUTS[0], "button-%s-big%s.png" % (st, suf)))
print("button images rebuilt in", ", ".join(os.path.normpath(o) for o in OUTS))
