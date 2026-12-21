#!/bin/bash
# Regenerates the denim pattern (gtk-2.0, gtk-3.0, gtk-4.0): a seamless SVG tile of 45° stripes.
#   ./denim.sh                                         the current pattern (denim.svg as it is)
#   ./denim.sh --light '#4f7cb1' --dark '#30588a'      more contrast (the further from --base, the stronger)
#   ./denim.sh --tile 8                                wider stripes (period = tile / 1.414)
#   ./denim.sh --base '#4a78b0' --light '#5784bb' --dark '#436fa4'   lighter denim
# You can also edit denim.svg by hand (Inkscape etc.) and run ./denim.sh without options.
# Needs rsvg-convert (librsvg) and Python 3 for the options.
# It also writes denim-pressed.png: the same pattern under a black layer of PRESSED_DARKEN opacity,
# the denim of the pressed buttons (GTK 3 / 4). Darker: a bigger number, e.g. PRESSED_DARKEN=0.4 ./denim.sh
# And denim-insensitive.png: the same pattern in greyscale (a grey layer in "saturation" blend mode),
# the denim of the disabled buttons, with a light tint of INSENSITIVE_TINT (Holiday: 10% cranberry) over it.
PRESSED_DARKEN=${PRESSED_DARKEN:-0.4}   # as in Denim-Mid: between Denim-Beach (0.3) and Denim-Dark (0.55)
cd "$(dirname "$0")"
[ $# -gt 0 ] && { python3 denim-svg.py denim.svg "$@" || exit 1; }
T=$(grep -o 'width="[0-9.]*"' denim.svg | head -1 | tr -dc '0-9.')
rsvg-convert -w "$T" -h "$T" denim.svg -o /tmp/denim.png || exit 1
rsvg-convert -w "$(awk "BEGIN{print $T*2}")" -h "$(awk "BEGIN{print $T*2}")" denim.svg -o /tmp/denim@2.png || exit 1
sed "s|</svg>|<rect width=\"$T\" height=\"$T\" fill=\"black\" opacity=\"$PRESSED_DARKEN\"/></svg>|" denim.svg > /tmp/denim-pressed.svg
rsvg-convert -w "$T" -h "$T" /tmp/denim-pressed.svg -o /tmp/denim-pressed.png || exit 1
rsvg-convert -w "$(awk "BEGIN{print $T*2}")" -h "$(awk "BEGIN{print $T*2}")" /tmp/denim-pressed.svg -o /tmp/denim-pressed@2.png || exit 1
sed "s|</svg>|<rect width=\"$T\" height=\"$T\" fill=\"gray\" style=\"mix-blend-mode:saturation\"/><rect width=\"$T\" height=\"$T\" fill=\"${INSENSITIVE_TINT:-#a3283a}\" opacity=\"${INSENSITIVE_TINT_OPACITY:-0.1}\"/></svg>|" denim.svg > /tmp/denim-insensitive.svg
rsvg-convert -w "$T" -h "$T" /tmp/denim-insensitive.svg -o /tmp/denim-insensitive.png || exit 1
rsvg-convert -w "$(awk "BEGIN{print $T*2}")" -h "$(awk "BEGIN{print $T*2}")" /tmp/denim-insensitive.svg -o /tmp/denim-insensitive@2.png || exit 1
for d in ../gtk-3.0/assets ../gtk-4.0/assets; do
  cp /tmp/denim.png /tmp/denim@2.png /tmp/denim-pressed.png /tmp/denim-pressed@2.png /tmp/denim-insensitive.png /tmp/denim-insensitive@2.png $d/
done
cp /tmp/denim.png ../gtk-2.0/button-normal.png; cp /tmp/denim.png ../gtk-2.0/slider-v.png
echo "denim pattern updated (tile ${T}px)"
