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

## License

GNU GPL version 2 or (at your option) any later version, see [LICENSE](LICENSE).
