# Denim-Beach

Denim theme (based on Carbonfibre by Emrah Ünal, 2008, with a denim pattern in the buttons) in a summer palette:
light sand (#EBE9DC), sky turquoise selection (#3AA5D9), orange accents (#EE8507).

## Trying colours and pattern scale

* **Pattern**: a stylised denim in ice blue (#B4D8EE, with black button text), flat 45° stripes in a 6px seamless SVG tile (`assets-src/denim.svg`;
  the old dark denim colours are noted in it).
  `assets-src/denim.sh` regenerates it in all three GTK folders, e.g. `./denim.sh --tile 8` or
  `./denim.sh --light '#cfe8f7' --dark '#97c2de'` (more contrast); see the comments in the script.
  Note: it also writes the GTK 2 pattern, but GTK 2 still has the white-on-grey Carbonfibre colours,
  so it was kept at the old dark denim (restore `gtk-2.0/button-normal.png` and `slider-v.png` after running it).
  `denim.svg` can also be edited by hand; then run `./denim.sh` without options.
* **Palette**: the colours are the `@define-color` lines at the top of `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css`
  (`bg_color`, `selected_bg_color` = selection, `accent_color` = progress / switch / tab marker, ...).
  The GTK 2 colours are `gtk-color-scheme` in `gtk-2.0/gtkrc` (still the Carbonfibre grey there).
* Test without switching the desktop theme: `GTK_THEME=Denim-Beach gtk3-widget-factory` (GTK 3) or
  `GTK_THEME=Denim-Beach gtk4-widget-factory` (GTK 4), if the widget factories are installed.

## Install

    cp -r Denim-Beach ~/.local/share/themes/
    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Beach'

## GNOME Shell (top bar, menus, quick settings, calendar, overview)

The shell part is built on your own computer, from the stylesheet of the GNOME Shell you have installed,
so it matches your GNOME version exactly; only the colours change (denim top bar, light sand menus,
sky turquoise selection, orange sliders / switches / today in the calendar, ice blue denim pill buttons in
the dialogs, like the GTK buttons).

    cp -r Denim-Beach ~/.local/share/themes/          # or ~/.themes/
    ~/.local/share/themes/Denim-Beach/gnome-shell/install-shell-theme.sh
    # enable the "User Themes" extension (Extensions app), then:
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Beach'

Log out and in (Wayland) or Alt+F2 → r (X11) to see it. To change colours, edit `gnome-shell/overrides.css`
and run the script again. Run it again after a GNOME upgrade, too.

### Ubuntu Dock / Dash to Dock

The dock paints over the theme while its own "built-in theme" or "custom colour / opacity" settings are on.
`gnome-shell/dock-settings.sh` prints the current values (to put them back later) and turns those off;
after that the dock is light sand with a faint twill (the diagonal ribs of denim in the sand colour,
`gnome-shell/assets-src/twill.py`), a turquoise hover and orange running dots. In panel mode
("extend to edges") the ends of the dock are square and flush with the screen edges.

## Button artwork

* `assets-src/buttons/*.svg` — the glass of the buttons used by GTK 3 / GTK 4 (no mask; corners clipped by CSS).
  Edit them (Inkscape etc.) and run `python3 assets-src/buttons/make-buttons.py` to rebuild the PNGs.
* Pill-shaped widgets: the "Pill-shaped ..." blocks (buttons, entries, scale sliders and switches, progress and
  level bars) and the "Fixes from the widget factory review" block; the buttons block at the end of `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css`
  (uses `button-*-glass-l/-r.png`: the two halves of the glass at a fixed 15px width, so a curved gloss keeps its shape, and a gradient between them); delete that block to get the rounded rectangles back.
* `gtk-2.0/button-*.svg` — the GTK 2 versions; they keep the mask in the background colour (#EBE9DC),
  because the GTK 2 pixmap engine cannot clip the denim at the corners.

## Xfce window frames (Xfwm4)

`xfwm4/` (the `themerc` and the PNG images) is made by `assets-src/xfwm4/make-xfwm4.py` from this theme's
GTK 3 part: the colours of the `@define-color` lines in `gtk-3.0/gtk.css`, a title bar of `denim.png`
(`denim-insensitive.png` for an unfocused window) under a gradient from alpha(white, 0.2) to
alpha(black, 0.1), with the light top line and the dark bottom line of the header bar, and for the hovered
and pressed buttons a 5px rounded square of `denim.png` / `denim-pressed.png` with the glass of the log out
buttons (`.xfsm-logout-buttons` in `gtk.css`). So after a change of colours, denim or glass, run it again
instead of editing the images:

    python3 assets-src/xfwm4/make-xfwm4.py              # needs Pillow
    python3 assets-src/xfwm4/make-xfwm4.py --height 30  # a lower title bar (default 36px, as the header bar)

It also writes `../Denim-Beach-xhdpi/xfwm4`, the same frames at twice the size for HiDPI screens (Xfce's window
scaling 2x), drawn from the `@2` images of `gtk-3.0/assets`. The button icons are drawn in the script (`icon()`); the script is the same in all the Denim themes.
The pieces of the title bar are whole denim tiles wide (6px corners, 30px buttons), because Xfwm4 tiles every
piece from its own left edge. The title is tiled from the left and the buttons are placed from the right, so
when a window is not a whole number of tiles wide the pattern breaks where they meet; a faint groove sits on
that spot (`title4()`).
Choose the frames in Settings → Window Manager, or `xfconf-query -c xfwm4 -p /general/theme -s 'Denim-Beach'`.

## Cinnamon

`cinnamon/` (the stylesheet and its images) is made by `assets-src/cinnamon/make-cinnamon.py` from the colours of
`gtk-3.0/gtk.css`, the denim of `gtk-3.0/assets` and the menu and top bar colours of `gnome-shell/overrides.css`; the
script is the same in all the Denim themes. After a change of colours or denim, run it again instead of
editing the results:

    python3 assets-src/cinnamon/make-cinnamon.py        # needs Pillow and sassc

* `_denim.scss`: the look: classic indigo denim panel as in GNOME Shell, ice blue denim buttons, orange lines under open windows, turquoise selection. The
  buttons are the GTK ones: their edge, lines and glass are SVGs that the script draws from the `@button_*` colours.
* `upstream/`: the stylesheet of Cinnamon's default theme, unchanged; it gives every element its shape and size.
* `_legacy.scss`: names that only older Cinnamon versions use.

`cinnamon/thumbnail.png` (the picture in System Settings → Themes) is a screenshot, not made by the script.
Tried in Cinnamon 6.6.9. Choose it with `gsettings set org.cinnamon.theme name 'Denim-Beach'`.

## License

GNU GPL version 2 or (at your option) any later version, see [LICENSE](LICENSE).
