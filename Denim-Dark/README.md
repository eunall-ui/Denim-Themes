# Denim-Dark

The dark variant of Denim-Beach (Carbonfibre by Emrah Ünal, 2008, with a denim pattern in the buttons):
a warm dark grey (#52514C, the sand of Denim-Beach at 32% value), raw / selvedge indigo denim buttons with white
text, copper accents (#99602E, like the rivets of a pair of jeans) and a light indigo selection (#5B7DB8).

## Trying colours and pattern scale

* **Pattern**: a stylised raw denim, flat 45° stripes in a 6px seamless SVG tile (`assets-src/denim.svg`,
  #1e2b45 with #2a3a5a ribs and #152036 grooves). `assets-src/denim.sh` regenerates it in all three GTK folders
  (GTK 2 too: its Carbonfibre colours are white on dark grey, so the raw denim fits there).
  The pressed buttons use the pattern under 55% black (`PRESSED_DARKEN` in `denim.sh`; Denim-Beach uses 30%).
* **Palette**: the `@define-color` lines at the top of `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css`
  (`bg_color`, `selected_bg_color` = selection, `accent_color` = progress / switch / tab marker, ...).
* Test without switching the desktop theme: `GTK_THEME=Denim-Dark gtk3-widget-factory` (GTK 3) or
  `GTK_THEME=Denim-Dark gtk4-widget-factory` (GTK 4), if the widget factories are installed.

## Install

    cp -r Denim-Dark ~/.local/share/themes/
    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Dark'

## GNOME Shell (top bar, menus, quick settings, calendar, overview)

Built the same way as the shell part of Denim-Beach, but from the dark stylesheet of your GNOME Shell:
raw denim top bar, warm dark grey menus (#3E3D39 / #52514C), light indigo selection, copper sliders /
switches / today in the calendar, raw denim pill buttons with white text in the dialogs.

    ~/.local/share/themes/Denim-Dark/gnome-shell/install-shell-theme.sh
    # enable the "User Themes" extension (Extensions app), then:
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Dark'

To change colours, edit `gnome-shell/overrides.css` and run the script again (also after a GNOME upgrade).
The denim images in `gnome-shell/assets` are tiles of `gtk-3.0/assets/denim.png` (the hover one under 15%
white).
`gnome-shell/dock-settings.sh` lets the theme colour Ubuntu Dock / Dash to Dock, as in Denim-Beach;
the dock gets a faint twill in the warm dark grey (`gnome-shell/assets-src/twill.py --base '#52514C'`).

## Button artwork and pill shapes

The same as in Denim-Beach: `assets-src/buttons/*.svg` (rebuild with `python3 assets-src/buttons/make-buttons.py`),
and the "Pill-shaped ..." blocks plus the "Fixes from the widget factory review" block at the end of the
`gtk.css` files. Changes made there in one theme have to be copied to the other two (Denim-Beach, Denim-Mid).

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

It also writes `../Denim-Dark-xhdpi/xfwm4`, the same frames at twice the size for HiDPI screens (Xfce's window
scaling 2x), drawn from the `@2` images of `gtk-3.0/assets`. The button icons are drawn in the script (`icon()`); the script is the same in all the Denim themes.
The pieces of the title bar are whole denim tiles wide (6px corners, 30px buttons), because Xfwm4 tiles every
piece from its own left edge. The title is tiled from the left and the buttons are placed from the right, so
when a window is not a whole number of tiles wide the pattern breaks where they meet; a faint groove sits on
that spot (`title4()`).
Choose the frames in Settings → Window Manager, or `xfconf-query -c xfwm4 -p /general/theme -s 'Denim-Dark'`.

## Cinnamon

`cinnamon/` (the stylesheet and its images) is made by `assets-src/cinnamon/make-cinnamon.py` from the colours of
`gtk-3.0/gtk.css`, the denim of `gtk-3.0/assets` and the menu and top bar colours of `gnome-shell/overrides.css`; the
script is the same in all the Denim themes. After a change of colours or denim, run it again instead of
editing the results:

    python3 assets-src/cinnamon/make-cinnamon.py        # needs Pillow and sassc

* `_denim.scss`: the look: raw denim panel and buttons, copper lines under open windows, light indigo selection. The
  buttons are the GTK ones: their edge, lines and glass are SVGs that the script draws from the `@button_*` colours.
* `upstream/`: the stylesheet of Cinnamon's default theme, unchanged; it gives every element its shape and size.
* `_legacy.scss`: names that only older Cinnamon versions use.

`cinnamon/thumbnail.png` (the picture in System Settings → Themes) is a screenshot, not made by the script.
Tried in Cinnamon 6.6.9 and 6.0.4. Choose it with `gsettings set org.cinnamon.theme name 'Denim-Dark'`.

## License

GNU GPL version 2 or (at your option) any later version, see [LICENSE](LICENSE).
