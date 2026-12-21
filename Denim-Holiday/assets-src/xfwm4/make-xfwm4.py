#!/usr/bin/env python3
"""Builds the Xfwm4 (Xfce window manager) theme of this Denim theme into ../../xfwm4, and the same at
twice the size (HiDPI screens, Xfce's window scaling 2x) into ../../../<theme>-xhdpi/xfwm4.

  python3 make-xfwm4.py                 (needs Pillow)
  python3 make-xfwm4.py --height 30     a lower title bar (default 36, as high as the GTK header bar; 2x: twice that)

Everything is taken from the GTK 3 theme next to it, so the window frames of Xfce change with it:
  * the colours: the @define-color lines at the top of ../../gtk-3.0/gtk.css (bg_color, fg_color,
    button_fg, denim_color, edge_dark, ... and the shade() / mix() formulas of the derived colours);
  * the title bar: the denim of the buttons (assets/denim.png; denim-insensitive.png for an unfocused
    window) under a gradient from alpha(white, 0.2) to alpha(black, 0.1), with the light line at the top
    and the shade(bg, 0.5) line at the bottom of the header bar, the 5px rounded top corners and the 1px
    edge_dark outline of the window decoration; the title in the colour of the button labels. Every piece
    is a whole number of denim tiles wide, as xfwm4 tiles each one from its own left edge (see title4());
  * the buttons: flat icons in the colour of the button labels; hovered, a 5px rounded square of denim
    (lit a little) with the glass of the log out buttons of gtk.css (button-prelight-mid.png and a 2px
    reflection, a #1a1b1d rim), pressed, the darker denim (denim-pressed.png) with the pressed glass.
The icons are drawn here (ICONS below), in a 16px box like the symbolic icons of GTK.
The 2x theme is drawn from the @2 images of gtk-3.0/assets, not scaled up from the 1x one.
The title text is drawn by xfwm4 with the font chosen in Settings > Window Manager (bold looks
like the header bar).
"""
import argparse, colorsys, os, re
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.normpath(os.path.join(HERE, "..", ".."))
GTK3 = os.path.join(THEME, "gtk-3.0")
SS = 16           # supersampling of the shapes (corners, circles, icons)
RADIUS = 5        # rounded top corners: border-radius of "decoration" in gtk.css
BORDER = 4        # left, right and bottom frame: 1px outline + 3px of the window colour
CORNER = 6        # width of the top corner pieces: one denim tile
BUTTON_W = 30     # five denim tiles; a 26px circle (16px icon + 4px padding + 1px rim, as the title buttons of GTK) + 1px each side
CIRCLE = 26
# xfwm4 puts the buttons BORDER + button_offset px from the frame's edge and fills the gaps with title-1 /
# title-5: with BORDER + button_offset a whole number of denim tiles, every piece from the corners to the
# buttons is one, and the pattern runs on without a break
BUTTON_OFFSET = 8

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--height", type=int, default=36, help="height of the title bar in px, outline included (default 36)")
args = ap.parse_args()
S = 1             # the scale being built: 1, then 2 (see the end); every size below is multiplied by it


# ---- colours, read from gtk.css ------------------------------------------------------------------
def parse_colors(path):
    defs = {}
    for name, value in re.findall(r"@define-color\s+(\w+)\s+([^;]+);", open(path, encoding="utf-8").read()):
        defs[name] = value.strip()
    cache = {}

    def ev(expr):
        expr = expr.strip()
        if expr.startswith("@"):
            name = expr[1:]
            if name not in cache:
                cache[name] = ev(defs[name])
            return cache[name]
        if expr.startswith("#"):
            h = expr[1:]
            return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        m = re.match(r"(\w+)\((.*)\)$", expr)
        fn, inner = m.group(1), m.group(2)
        parts, depth, cur = [], 0, ""
        for ch in inner:
            if ch == "," and depth == 0:
                parts.append(cur); cur = ""; continue
            depth += ch == "("; depth -= ch == ")"; cur += ch
        parts.append(cur)
        if fn == "shade":         # as GTK: lightness and saturation times the factor
            c, f = ev(parts[0]), float(parts[1])
            hh, l, s = colorsys.rgb_to_hls(*c)
            return colorsys.hls_to_rgb(hh, min(1, max(0, l * f)), min(1, max(0, s * f)))
        if fn == "mix":           # GTK 3: mix(a, b, f) gives f to b
            a, b, f = ev(parts[0]), ev(parts[1]), float(parts[2])
            return tuple(x * (1 - f) + y * f for x, y in zip(a, b))
        if fn == "alpha":
            return ev(parts[0])
        raise ValueError("unknown colour function: " + expr)

    return lambda name: ev("@" + name)


color = parse_colors(os.path.join(GTK3, "gtk.css"))


def rgb(c, a=255):
    return tuple(int(round(v * 255)) for v in c) + (a,)


def hexc(c):
    return "#%02X%02X%02X" % rgb(c)[:3]


def shade(c, f):
    hh, l, s = colorsys.rgb_to_hls(*c)
    return colorsys.hls_to_rgb(hh, min(1, max(0, l * f)), min(1, max(0, s * f)))


BG = color("bg_color")
FG = color("fg_color")
FG_INS = color("fg_insensitive")
EDGE = color("edge_dark")
BUTTON_FG = color("button_fg")
DARK_BUTTON_TEXT = sum(BUTTON_FG) / 3 > 0.5
def _tile_mean(n):
    t = Image.open(os.path.join(GTK3, "assets", n)).convert("RGB"); px = [t.getpixel((x, y)) for y in range(t.height) for x in range(t.width)]
    return tuple(sum(c[i] for c in px) / len(px) / 255 for i in range(3))
# an unfocused title: the label of a disabled button (alpha(button_fg, 0.72)) on the grey denim
TITLE_FG_INS = tuple(b * 0.72 + d * 0.28 for b, d in zip(BUTTON_FG, _tile_mean("denim-insensitive.png")))
_unused = DARK_BUTTON_TEXT      # white icons on the denim get a dark shadow, black ones a light one


def asset(name):
    if S == 2:
        name = name.replace(".png", "@2.png")
    return Image.open(os.path.join(GTK3, "assets", name)).convert("RGBA")


# ---- the title bar ----------------------------------------------------------------------------------
def title_column(active):
    """One column of the title bar: the outline (row 0), then the header bar of gtk.css (at 2x all lines
    are 2px)."""
    H = args.height * S
    col = Image.new("RGBA", (1, H))
    hb = H - S                      # the header bar: rows S .. H-1, its bottom border included
    top, bottom = (shade(BG, 1.12), shade(BG, 0.97)) if active else (shade(BG, 1.06), shade(BG, 0.99))
    for y in range(hb):
        f = (y + 0.5) / hb
        col.putpixel((0, y + S), rgb(tuple(a * (1 - f) + b * f for a, b in zip(top, bottom))))
    over = asset("menubar-mid.png").resize((1, hb), Image.BILINEAR)
    if not active:                  # the backdrop: the same, a little flatter
        over.putalpha(over.getchannel("A").point(lambda v: v // 2))
    strip = col.crop((0, S, 1, H)); strip.alpha_composite(over); col.paste(strip, (0, S))
    hl = Image.new("RGBA", (1, S), (255, 255, 255, 38 if active else 25))   # inset 0 1px alpha(white, 0.15)
    px = col.crop((0, S, 1, 2 * S)); px.alpha_composite(hl); col.paste(px, (0, S))
    for i in range(S):
        col.putpixel((0, H - 1 - i), rgb(shade(BG, 0.5)))
        col.putpixel((0, i), rgb(EDGE))
    return col


def denim_title(active, w):
    """A piece of the title bar w px wide: the denim of the buttons (the grey one of the disabled buttons
    for an unfocused window), its tiles starting at x = 0, under a gradient from alpha(white, 0.2) at the
    top to alpha(black, 0.1) at the bottom; the outline at the top, the light line under it and the dark
    line at the bottom as in title_column(). Every piece is a whole number of tiles wide where it can be,
    because xfwm4 starts each piece with the left edge of its image."""
    H = args.height * S
    tile = asset("denim.png" if active else "denim-insensitive.png")
    im = Image.new("RGBA", (w, H))
    for y in range(0, H, tile.height):
        for x in range(0, w, tile.width):
            im.paste(tile, (x, y))
    hb = H - S
    grad = Image.new("RGBA", (1, hb))
    for y in range(hb):
        f = (y + 0.5) / hb
        a = 0.2 * (1 - f) - 0.1 * f          # > 0: white, < 0: black
        grad.putpixel((0, y), (255, 255, 255, round(a * 255)) if a > 0 else (0, 0, 0, round(-a * 255)))
    strip = im.crop((0, S, w, H)); strip.alpha_composite(grad.resize((w, hb), Image.NEAREST)); im.paste(strip, (0, S))
    hl = Image.new("RGBA", (w, S), (255, 255, 255, 38 if active else 25))
    px = im.crop((0, S, w, 2 * S)); px.alpha_composite(hl); im.paste(px, (0, S))
    im.paste(rgb(shade(BG, 0.5)), (0, H - S, w, H))
    im.paste(rgb(EDGE), (0, 0, w, S))
    return im


def title4(active):
    """The piece between the title and the buttons on the right. The title is tiled from its left end and the
    buttons are placed from the right edge of the frame, so where they meet the denim breaks off unless the
    frame is a whole number of tiles wide. That break is always at the left edge of this piece: a faint groove
    there (1px dark, 1px light, fading out towards the top and the bottom) makes it look drawn on purpose."""
    im = denim_title(active, asset("denim.png").width)
    H = args.height * S
    for y in range(2 * S, H - 2 * S):
        f = min(1, (y - 2 * S) / (8 * S), (H - 2 * S - 1 - y) / (8 * S))
        for x, c, a in ((0, (0, 0, 0), 0.22), (S, (255, 255, 255), 0.14)):
            for k in range(S):
                p = im.getpixel((x + k, y)); w = a * f
                im.putpixel((x + k, y), tuple(round(p[i] * (1 - w) + c[i] * w) for i in range(3)) + (255,))
    return im


def top_corner(active, right):
    """The rounded top-left corner (mirrored for the right): title bar, clipped to a radius of RADIUS,
    with the outline following the curve and running down the side.
    Xfwm4 cuts the frame with a 1-bit shape (with or without its compositor), so the edge of the corner
    cannot be antialiased: a half transparent pixel is either dropped or drawn in full, and then the
    light title bar colour broke up the outline. So the shape is a clean staircase (the pixels that a
    circle of RADIUS covers at least halfway), the outline follows that staircase without gaps, and only
    its inner side is smoothed: pixels that touch the outside only at a corner get half of the outline."""
    w, H, r = CORNER * S, args.height * S, RADIUS * S
    im = denim_title(active, w)
    if right:       # drawn as a left corner and flipped at the end: flip the denim first, so it ends up as drawn
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    big = Image.new("L", (w * SS, H * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, (w + r + 2) * SS, (H + r + 2) * SS),
                                          radius=r * SS, fill=255)
    cover = big.resize((w, H), Image.BOX).load()
    # past the right and the bottom of the piece the frame goes on (title bar, side): inside, so the
    # outline is drawn only along the outer edge, not as a line where the piece meets the title bar
    inside = lambda x, y: x >= 0 and y >= 0 and (x >= w or y >= H or cover[x, y] >= 128)
    out = Image.new("RGBA", (w, H), (0, 0, 0, 0))
    edge = rgb(EDGE)
    for y in range(H):
        for x in range(w):
            if not inside(x, y):
                continue
            c = im.getpixel((x, y))
            if x < S or y < S or not all(inside(x + dx * k, y + dy * k) for k in range(1, S + 1)
                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c = edge
            elif not all(inside(x + dx * S, y + dy * S) for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1))):
                c = tuple((a + b) // 2 for a, b in zip(c[:3], edge[:3])) + (255,)
            out.putpixel((x, y), c)
    if right:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out


# ---- the sides and the bottom -----------------------------------------------------------------------
def side_piece(active, where):
    b = BORDER * S
    if where in ("left", "right"):
        im = Image.new("RGBA", (b, 1), rgb(BG))
        im.paste(rgb(EDGE), (0, 0, S, 1))
        return im if where == "left" else im.transpose(Image.FLIP_LEFT_RIGHT)
    if where == "bottom":
        im = Image.new("RGBA", (1, b), rgb(BG))
        im.paste(rgb(EDGE), (0, b - S, 1, b))
        return im
    im = Image.new("RGBA", (b, b), rgb(BG))   # bottom corners: square, as in GTK
    im.paste(rgb(EDGE), (0, 0, S, b)); im.paste(rgb(EDGE), (0, b - S, b, b))
    return im if where == "bottom-left" else im.transpose(Image.FLIP_LEFT_RIGHT)


# ---- the button icons (16px box, drawn at SS times the size) -----------------------------------------
# As the symbolic icons of GTK (Adwaita): 8px glyphs with 2px lines on whole pixels. Straight lines that
# fall on half pixels are smeared over two rows by the antialiasing and look soft or stepped, so only
# the diagonals and curves are antialiased.


def icon(name, toggled):
    s = SS * S                                   # the drawing stays on the 16px grid, S times bigger
    im = Image.new("L", (16 * s, 16 * s), 0)
    d = ImageDraw.Draw(im)

    def rect(x0, y0, x1, y1, fill=255):          # whole pixels x0 .. x1-1, y0 .. y1-1
        d.rectangle((x0 * s, y0 * s, x1 * s - 1, y1 * s - 1), fill=fill)

    def frame(x0, y0, x1, y1, w=2):
        rect(x0, y0, x1, y1); rect(x0 + w, y0 + w, x1 - w, y1 - w, 0)

    def stroke(pts, w=2.0):                      # a polyline of width w with square ends
        d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(w * s), joint="curve")

    if name == "close":                          # the arms run past the 8px box and are cut at its edges
        stroke([(3, 3), (13, 13)]); stroke([(13, 3), (3, 13)])
        cut = Image.new("L", im.size, 0)
        ImageDraw.Draw(cut).rectangle((4 * s, 4 * s, 12 * s - 1, 12 * s - 1), fill=255)
        im = Image.composite(im, cut, cut)
    elif name == "hide":
        rect(4, 10, 12, 12)
    elif name == "maximize" and not toggled:
        frame(4, 4, 12, 12)
    elif name == "maximize":                     # restore: two windows, the front one cut out of the back one
        frame(6, 3, 13, 10)
        rect(3, 6, 10, 13, 0)
        frame(3, 6, 10, 13)
    elif name == "menu":                         # as the menu button of the header bar
        for y in (4, 7, 10):
            rect(4, y, 12, y + 2)
    elif name == "shade":                        # roll up / (toggled) roll down
        if toggled:
            stroke([(4, 6), (8, 10), (12, 6)])
        else:
            stroke([(4, 10), (8, 6), (12, 10)])
    elif name == "stick":                        # on all workspaces: a ring, filled when on
        if toggled:
            d.ellipse((4 * s, 4 * s, 12 * s - 1, 12 * s - 1), fill=255)
        else:
            d.ellipse((4 * s, 4 * s, 12 * s - 1, 12 * s - 1), outline=255, width=2 * s)
    return im.resize((16 * S, 16 * S), Image.BOX)


def paint(mask, c, alpha=1.0):
    im = Image.new("RGBA", mask.size, rgb(c))
    im.putalpha(mask.point(lambda v: int(v * alpha)))
    return im


# ---- the denim circle behind a hovered or pressed button ---------------------------------------------
SQUARE_R = 5      # the radius of the rounded square behind a hovered button: the radius of the window corners


def circle_mask(d, inset=0.0):
    """The shape behind a hovered or pressed button (a rounded square, named for the circle it was)."""
    big = Image.new("L", (d * SS, d * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle((inset * SS, inset * SS, (d - inset) * SS - 1, (d - inset) * SS - 1),
                                          radius=max(0, SQUARE_R * S - inset) * SS, fill=255)
    return big.resize((d, d), Image.BOX)


def glass_reflection(state):
    """The top two rows of a pill of normal height (27px) over the middle strip of the old rectangular
    glass, as alpha(white, a) for each: the reflection of the log out buttons in gtk.css."""
    pill = Image.open(os.path.join(GTK3, "assets", "button-%s-pill-m.png" % state)).convert("RGBA").getchannel("A")
    pill = pill.resize((1, 27), Image.BOX)
    body = Image.open(os.path.join(GTK3, "assets", "button-%s-mid.png" % state)).convert("RGBA").getpixel((0, 0))[3]
    return [max(0.0, (pill.getpixel((0, y)) - body) / (255 - body)) for y in (0, 1)]


def denim_circle(state):
    """Drawn at K times the size and scaled down as a whole, so the rim, the glass and the shading all
    get the same smooth edge (drawn one by one at 1px, each was cut on its own pixel grid)."""
    d, K = CIRCLE * S, 4 * S                     # K: the supersampling, and also the width of the rim
    D = d * K
    tile = asset("denim.png" if state == "prelight" else "denim-pressed.png")
    tile = tile.resize((tile.width * K, tile.height * K), Image.NEAREST)   # the pattern stays as drawn: K per px
    face = Image.new("RGBA", (D, D))
    for y in range(0, D, tile.height):
        for x in range(0, D, tile.width):
            face.paste(tile, (x, y))
    if state == "prelight":
        # on the denim title bar the hovered circle is lit, or it would be the same denim as the bar
        # around it: alpha(white, 0.18) over its denim
        face.alpha_composite(Image.new("RGBA", (D, D), (255, 255, 255, 46)))
    # the glass of the log out buttons (gtk.css): the middle strip of the old rectangular glass stretched
    # over the height, and a 2px reflection at the top (pressed: none)
    inside = D - 2 * K
    strip = asset("button-%s-mid.png" % state).resize((inside, inside), Image.BILINEAR)
    glass = Image.new("RGBA", (D, D)); glass.paste(strip, (K, K))
    face.alpha_composite(glass)
    if state != "pressed":
        for i, a in enumerate(glass_reflection(state)):   # each row 1px (2px at 2x): S * K at this size
            face.alpha_composite(Image.new("RGBA", (inside, S * K), (255, 255, 255, round(a * 255))),
                                 (K, K + i * S * K))
    r = SQUARE_R * S * K                          # the radius at the drawing size
    inner = Image.new("L", (D, D), 0)
    ImageDraw.Draw(inner).rounded_rectangle((K, K, D - K - 1, D - K - 1), radius=max(0, r - K), fill=255)
    # inset 3px 0 3px -2px alpha(black, 0.45 / pressed 0.3): shading along the left and right of the
    # rim, following the curve (the inside, moved 1px sideways, cut out of the inside, then blurred)
    shadow_a = 0.45 if state == "prelight" else 0.3
    band = Image.new("L", (D, D), 0)
    for dx in (K, -K):
        moved = Image.new("L", (D, D), 0); moved.paste(inner, (dx, 0))
        band = Image.composite(Image.new("L", (D, D), 255), band,
                               Image.composite(Image.new("L", (D, D), 0), inner, moved))
    band = band.filter(ImageFilter.GaussianBlur(1.2 * K))
    # (at 2x K is 8: the rim, the 1px move and the blur are all 2px, drawn at 4x)
    band = Image.composite(band, Image.new("L", (D, D), 0), inner)
    face.alpha_composite(paint(band, (0, 0, 0), shadow_a))
    # the 1px rim (#1a1b1d)
    rim = Image.new("RGBA", (D, D), (0x1a, 0x1b, 0x1d, 255))
    out = Image.composite(face, rim, inner)
    outer = Image.new("L", (D, D), 0)
    ImageDraw.Draw(outer).rounded_rectangle((0, 0, D - 1, D - 1), radius=r, fill=255)
    out.putalpha(outer)
    # scale down in premultiplied colour, or the transparent outside would darken the edge
    r, g, b_, a_ = out.split()
    pre = Image.merge("RGB", [Image.composite(ch, Image.new("L", (D, D), 0), a_) for ch in (r, g, b_)])
    small_rgb = pre.resize((d, d), Image.BOX)   # D is 4 * d at both scales
    small_a = a_.resize((d, d), Image.BOX)
    px, pa = small_rgb.load(), small_a.load()
    res = Image.new("RGBA", (d, d))
    for y in range(d):
        for x in range(d):
            al = pa[x, y]
            if al:
                res.putpixel((x, y), tuple(min(255, round(c * 255 / al)) for c in px[x, y]) + (al,))
    return res


def button(name, state, toggled):
    """A button image as high as the title bar, its background the title bar itself (xfwm4 shows
    buttons as small windows of their own, so it is baked in)."""
    active = state != "inactive"
    H, bw, cd = args.height * S, BUTTON_W * S, CIRCLE * S
    im = denim_title(active, bw)
    cy = (H + S) // 2                   # the middle of the header bar (rows S .. H-1)
    glyph = icon(name, toggled)
    gx, gy = (bw - 16 * S) // 2, cy - 8 * S
    if state in ("prelight", "pressed"):
        cx0, cy0 = (bw - cd) // 2, cy - cd // 2
        # the white line under the button: 0 1px 1px alpha(white, ...) (the slot)
        slot = Image.new("RGBA", im.size)
        ring = Image.new("L", im.size, 0)
        ring.paste(circle_mask(cd), (cx0, cy0 + S))
        slot_a = {"Denim-Beach": 0.7, "Denim-Dark": 0.42}.get(os.path.basename(THEME), 0.55)
        slot.alpha_composite(paint(ring.filter(ImageFilter.GaussianBlur(0.5 * S)), (1, 1, 1), slot_a))
        im.alpha_composite(slot)
        im.alpha_composite(denim_circle(state), (cx0, cy0))
        shadow_c, shadow_a = ((0, 0, 0), 0.35) if DARK_BUTTON_TEXT else ((1, 1, 1), 0.45)
        sh = Image.new("L", im.size, 0); sh.paste(glyph, (gx, gy + S))
        im.alpha_composite(paint(sh, shadow_c, shadow_a))
        fg = BUTTON_FG
    else:
        fg = BUTTON_FG if active else TITLE_FG_INS
        shadow_c, shadow_a = ((0, 0, 0), 0.35) if DARK_BUTTON_TEXT else ((1, 1, 1), 0.45)
        sh = Image.new("L", im.size, 0); sh.paste(glyph, (gx, gy + S))
        im.alpha_composite(paint(sh, shadow_c, shadow_a * (1 if active else 0.6)))
    g = Image.new("L", im.size, 0); g.paste(glyph, (gx, gy))
    im.alpha_composite(paint(g, fg))
    return im


# ---- write everything -------------------------------------------------------------------------------
def build(OUT):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".png"):
            os.remove(os.path.join(OUT, f))

    for state in ("active", "inactive"):
        active = state == "active"
        piece = denim_title(active, asset("denim.png").width)
        for i in range(1, 6):
            if i == 4:
                title4(active).save(os.path.join(OUT, "title-%d-%s.png" % (i, state)))
                continue
            piece.save(os.path.join(OUT, "title-%d-%s.png" % (i, state)))
        top_corner(active, False).save(os.path.join(OUT, "top-left-%s.png" % state))
        top_corner(active, True).save(os.path.join(OUT, "top-right-%s.png" % state))
        for where in ("left", "right", "bottom", "bottom-left", "bottom-right"):
            p = side_piece(active, where)
            if where in ("left", "right"):
                p = p.resize((BORDER * S, 8), Image.NEAREST)
            elif where == "bottom":
                p = p.resize((8, BORDER * S), Image.NEAREST)
            p.save(os.path.join(OUT, "%s-%s.png" % (where, state)))

    for name in ("close", "hide", "maximize", "menu", "shade", "stick"):
        for toggled in ((False, True) if name in ("maximize", "shade", "stick") else (False,)):
            for state in ("active", "inactive", "prelight", "pressed"):
                fn = "%s%s-%s.png" % (name, "-toggled" if toggled else "", state)
                button(name, state, toggled).save(os.path.join(OUT, fn))

    theme = os.path.basename(THEME) + ("-xhdpi" if S == 2 else "")
    src = "../assets-src" if S == 1 else "../../%s/assets-src" % os.path.basename(THEME)
    with open(os.path.join(OUT, "themerc"), "w", encoding="utf-8") as f:
        f.write("""# %(theme)s for Xfwm4, made by %(src)s/xfwm4/make-xfwm4.py from the colours of gtk-3.0/gtk.css
# (edit the colours there, or the script, and run it again rather than editing the images)
active_text_color=%(fg)s
inactive_text_color=%(fg_ins)s
title_shadow_active=false
title_shadow_inactive=false
title_alignment=center
full_width_title=true
title_horizontal_offset=0
title_vertical_offset_active=%(s)d
title_vertical_offset_inactive=%(s)d
button_offset=%(boff)d
button_spacing=0
show_app_icon=true
frame_border_top=%(s)d
maximized_offset=0
# a shadow like the one of the GTK windows (0 3px 9px 1px rgba(0, 0, 0, 0.55)), shown with the compositor
# (a negative shadow_delta_y moves it down; xfwm4 gives focused and unfocused windows the same shadow)
shadow_delta_x=0
shadow_delta_y=%(sdy)d
shadow_delta_width=0
shadow_delta_height=0
shadow_opacity=70
""" % dict(theme=theme, src=src, fg=hexc(BUTTON_FG), fg_ins=hexc(TITLE_FG_INS), s=S, sdy=-6 * S,
           boff=BUTTON_OFFSET * S))
    print("%s: xfwm4 theme written to %s (title bar %dpx)" % (theme, os.path.relpath(OUT, os.getcwd()), args.height * S))


for S in (1, 2):
    build(os.path.join(THEME, "xfwm4") if S == 1
          else os.path.join(os.path.dirname(THEME), os.path.basename(THEME) + "-xhdpi", "xfwm4"))
