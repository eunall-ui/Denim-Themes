#!/usr/bin/env python3
"""Rebuilds the marks of the check and radio buttons (GTK 3 / GTK 4).

  python3 make-checks.py          (needs rsvg-convert)

The check and radio boxes themselves are drawn by CSS (16px, filled with @accent_color when checked);
these are only the white marks drawn on top, 16x16 at 1x and 32x32 at @2x, written into
../../gtk-3.0/assets and ../../gtk-4.0/assets:
  check-mark.png  check-dash.png  radio-mark.png      (checked / indeterminate)
  ...-ins.png                                          (the same, fainter, for disabled buttons)
"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = [os.path.join(HERE, "..", "..", v, "assets") for v in ("gtk-3.0", "gtk-4.0")]
MARKS = {
    "check-mark": '<path d="M4.2 8.4 L6.9 11.1 L11.9 5.1" fill="none" stroke="{c}" stroke-opacity="{o}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "check-dash": '<path d="M4.5 8 H11.5" fill="none" stroke="{c}" stroke-opacity="{o}" stroke-width="2" stroke-linecap="round"/>',
    "radio-mark": '<circle cx="8" cy="8" r="3" fill="{c}" fill-opacity="{o}"/>',
}
STATES = (("", 1.0), ("-ins", 0.65))

for name, body in MARKS.items():
    for suf, op in STATES:
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">%s</svg>' % body.format(c="#ffffff", o=op)
        for k in (1, 2):
            for o in OUTS:
                out = os.path.join(o, "%s%s%s.png" % (name, suf, "@2" if k == 2 else ""))
                subprocess.run(["rsvg-convert", "-w", str(16 * k), "-h", str(16 * k), "-o", out], input=svg.encode(), check=True)
print("check marks rebuilt in", ", ".join(os.path.normpath(o) for o in OUTS))
