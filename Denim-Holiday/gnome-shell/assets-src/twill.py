#!/usr/bin/env python3
"""Seamless twill tile for the dock: the diagonal ribs of denim, in the background colour itself.

usage: python3 twill.py <out.png> --base '#EBE9DC' [--light 1.035] [--dark 0.975] [--size 96]

Each diagonal period is 6px: 2px ribs at --light x the base colour, 1px grooves at --dark x, 3px plain.
1.0 for both gives a plain colour; further from 1.0 is a stronger pattern. Needs Pillow.
After changing it, run ../install-shell-theme.sh again.
"""
import argparse
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--base", default="#EBE9DC")
ap.add_argument("--light", type=float, default=1.035)
ap.add_argument("--dark", type=float, default=0.975)
ap.add_argument("--size", type=int, default=96)   # a multiple of 6, so the tile repeats without seams
a = ap.parse_args()

h = a.base.lstrip("#")
base = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
im = Image.new("RGB", (a.size, a.size))
px = im.load()
for y in range(a.size):
    for x in range(a.size):
        k = (x + y) % 6
        f = a.light if k < 2 else a.dark if k == 2 else 1.0
        px[x, y] = tuple(max(0, min(255, round(c * f))) for c in base)
im.save(a.out, optimize=True)
print("saved", a.out)
