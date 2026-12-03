#!/usr/bin/env python3
"""Stylised denim: a seamless SVG tile of 45° twill stripes (flat vector shapes, no noise).

usage: denim-svg.py <out.svg> [--tile 6] [--base #3b679c] [--light #4a77ad] [--dark #345d8f]
                    [--light-width 1.6] [--dark-width 0.7]

The tile is square, so stripes at exactly 45° leave one edge and enter the opposite edge at the same
place: the pattern repeats without seams. Each stripe is drawn three times (shifted by -tile, 0, +tile)
so the parts that cross the tile border are complete. Period across the stripes = tile / sqrt(2).
Contrast is set by how far --light and --dark are from --base.
"""
import argparse

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--tile", type=float, default=6)
ap.add_argument("--base", default="#3b679c")
ap.add_argument("--light", default="#4a77ad")
ap.add_argument("--dark", default="#345d8f")
ap.add_argument("--light-width", type=float, default=1.6)
ap.add_argument("--dark-width", type=float, default=0.7)
a = ap.parse_args()
t = a.tile


def stripe(offset, width, colour):
    """a band rising to the right (from bottom-left to top-right), `offset` along the x axis"""
    out = []
    for s in (-t, 0, t):
        x = offset + s
        out.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="square"/>'
                   % (x - t, 2 * t, x + 2 * t, -t, colour, width))
    return "\n  ".join(out)


svg = """<svg xmlns="http://www.w3.org/2000/svg" width="{t:g}" height="{t:g}" viewBox="0 0 {t:g} {t:g}">
  <!-- stylised denim twill: base, a light rib and a thin dark groove at 45 degrees -->
  <rect width="{t:g}" height="{t:g}" fill="{base}"/>
  {light}
  {dark}
</svg>
""".format(t=t, base=a.base, light=stripe(0, a.light_width, a.light), dark=stripe(t / 2, a.dark_width, a.dark))
open(a.out, "w").write(svg)
print("saved", a.out)
