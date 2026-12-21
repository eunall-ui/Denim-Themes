#!/usr/bin/env python3
"""The pointed sliders of scales with marks: a 24px round knob (1px outline in shade(@bg_color, 0.62), or
shade(@bg_color, 0.5) in Denim-Dark, with bg_color read from gtk-3.0/gtk.css) with a point towards the marks,
like the round sliders that gtk.css draws. Writes scale-slider-{down,up,left,right}{,-hover,-active,-insensitive}{,@2}.png
to gtk-3.0/assets and gtk-4.0/assets. The canvas has 2px around the shape for the shadow.
Needs: rsvg-convert (librsvg2-bin). Run from anywhere: python3 make-sliders.py"""
import colorsys, math, os, re, subprocess

THEME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DARK = os.path.basename(THEME).endswith("Dark")
KNOB, POINT, STROKE, PAD = 24, 7, 1, 2          # knob diameter, how far the point reaches past it, outline, margin
OUTLINE = 0.5 if DARK else 0.62                 # the outline is shade(@bg_color, OUTLINE), as in gtk.css

def outline_colour():
    css = open(os.path.join(THEME, "gtk-3.0", "gtk.css")).read()
    hexc = re.search(r"@define-color bg_color #([0-9A-Fa-f]{6});", css).group(1)
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)                      # GTK's shade(): lightness and saturation x OUTLINE
    return "#%02x%02x%02x" % tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l * OUTLINE, s * OUTLINE))

# the body: a light (or dark) gloss split in the middle, as in gtk.css (stops: top, middle, middle, bottom)
FILLS = {False: {"": ("#ffffff", "#f3f3f3", "#ebebeb", "#f5f5f5"), "-hover": ("#ffffff", "#fafafa", "#f2f2f2", "#fbfbfb"),
                 "-active": ("#ffffff", "#f3f3f3", "#ebebeb", "#f5f5f5"), "-insensitive": ("#f4f4f2",) * 4},
         True:  {"": ("#4a4a4a", "#3f3f3f", "#363636", "#3b3b3b"), "-hover": ("#555555", "#4a4a4a", "#404040", "#454545"),
                 "-active": ("#4a4a4a", "#3f3f3f", "#363636", "#3b3b3b"), "-insensitive": ("#3a3a3a",) * 4}}

def shape(direction):
    """path of the knob with its point, in a box of KNOB x (KNOB + POINT) (or the other way round), point towards
    direction; the outline runs on the path, so the path is STROKE/2 inside the box"""
    R = KNOB / 2 - STROKE / 2
    d = KNOB / 2 + POINT - STROKE                                 # centre to the tip of the path
    phi = math.acos(R / d)                                        # angle between the point's axis and a tangent point
    # in a frame where the point is down (+y), centre (0, 0)
    tip = (0, d); t1 = (R * math.sin(phi), R * math.cos(phi)); t2 = (-t1[0], t1[1])
    rot = {"down": lambda x, y: (x, y), "up": lambda x, y: (-x, -y), "right": lambda x, y: (y, -x), "left": lambda x, y: (-y, x)}[direction]
    w, h = (KNOB, KNOB + POINT) if direction in ("down", "up") else (KNOB + POINT, KNOB)
    cx = KNOB / 2 + (POINT if direction == "left" else 0); cy = KNOB / 2 + (POINT if direction == "up" else 0)
    P = lambda p: "%.3f %.3f" % (cx + rot(*p)[0] + PAD, cy + rot(*p)[1] + PAD)
    return w + 2 * PAD, h + 2 * PAD, "M %s L %s A %.3f %.3f 0 1 1 %s Z" % (P(tip), P(t2), R, R, P(t1)), cy + PAD

def svg(direction, state, line):
    W, H, path, cy = shape(direction)
    top, mid1, mid2, bottom = FILLS[DARK][state]
    shadow = "" if state == "-insensitive" else (
        '<path d="%s" fill="black" fill-opacity="0.22" transform="translate(0 1)" filter="url(#blur)"/>' % path)
    y0, y1 = cy - KNOB / 2, cy + KNOB / 2                         # the gloss splits at the middle of the round part
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g">'
            '<defs><filter id="blur" x="-20%%" y="-20%%" width="140%%" height="140%%"><feGaussianBlur stdDeviation="0.8"/></filter>'
            '<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="%g" x2="0" y2="%g">'
            '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/>'
            '<stop offset="0.5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '%s<path d="%s" fill="url(#g)" stroke="%s" stroke-width="%g" stroke-linejoin="round"/></svg>'
            % (W, H, y0, y1, top, mid1, mid2, bottom, shadow, path, line, STROKE))

line = outline_colour()
for v in ("3", "4"):
    dest = os.path.join(THEME, "gtk-%s.0" % v, "assets")
    for direction in ("down", "up", "left", "right"):
        for state in ("", "-hover", "-active", "-insensitive"):
            s = svg(direction, state, line)
            for zoom, suffix in ((1, ""), (2, "@2")):
                out = os.path.join(dest, "scale-slider-%s%s%s.png" % (direction, state, suffix))
                subprocess.run(["rsvg-convert", "-z", str(zoom), "-o", out], input=s.encode(), check=True)
print("outline %s, %s body, written to gtk-3.0/assets and gtk-4.0/assets" % (line, "dark" if DARK else "light"))
