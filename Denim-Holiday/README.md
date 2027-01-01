# Denim-Holiday (Denim - Holiday Edition)

A limited holiday edition of Denim-Mid for the end of the year: a warm sand background (#CFC8AC) with dark
brown text, cranberry denim buttons (#955252) with white text, a pine green selection (#22671C) and mulled wine
accents (#8E3B44) on sliders, switches, progress bars and the tab marker. The text of the suggested buttons is a
light gold (#FFE2A8).

It is Denim-Mid with other colours: the shapes, the glass and the button artwork are the same, so everything in
the [Denim-Mid README](../Denim-Mid/README.md) applies here too.

![Denim-Holiday](../screenshots/denim-holiday.png)

## Trying colours and pattern scale

* **Pattern**: a cranberry denim, flat 45° stripes in a 6px seamless SVG tile (`assets-src/denim.svg`, #955252
  with #a05d5d ribs and #904c4c grooves). `assets-src/denim.sh` regenerates it in all three GTK folders.
  The disabled buttons and the title bars of unfocused windows use the pattern in grey with 10% cranberry over it
  (`INSENSITIVE_TINT` and `INSENSITIVE_TINT_OPACITY` in `denim.sh`).
* **Palette**: the `@define-color` lines at the top of `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css`.
* Test without switching the desktop theme: `GTK_THEME=Denim-Holiday gtk3-widget-factory` or
  `GTK_THEME=Denim-Holiday gtk4-widget-factory`.

## Install

    cp -r Denim-Holiday ~/.local/share/themes/
    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Holiday'

## GNOME Shell

A cranberry denim top bar, sand menus (#DDD7C0 / #CFC8AC) with dark text, pine green toggles and selection,
mulled wine sliders and today in the calendar, cranberry denim pill buttons in the dialogs.

    ~/.local/share/themes/Denim-Holiday/gnome-shell/install-shell-theme.sh
    # enable the "User Themes" extension (Extensions app), then:
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Holiday'

![Denim-Holiday in GNOME Shell, with its wallpaper](../screenshots/denim-holiday-shell.png)

![The calendar of Denim-Holiday in GNOME Shell](../screenshots/denim-holiday-calendar.png)

The denim images in `gnome-shell/assets` are tiles of `gtk-3.0/assets/denim.png` (the hover one under 15%
white); the dock twill is made with `gnome-shell/assets-src/twill.py --base '#CFC8AC'`.

## Xfce window frames (Xfwm4)

Made by `assets-src/xfwm4/make-xfwm4.py`, as in the other themes; it also writes `../Denim-Holiday-xhdpi/xfwm4`
for HiDPI screens. Choose the frames in Settings → Window Manager, or
`xfconf-query -c xfwm4 -p /general/theme -s 'Denim-Holiday'`.

## Cinnamon

`cinnamon/` (the stylesheet and its images) is made by `assets-src/cinnamon/make-cinnamon.py` from the colours of
`gtk-3.0/gtk.css`, the denim of `gtk-3.0/assets` and the menu and top bar colours of `gnome-shell/overrides.css`; the
script is the same in all the Denim themes. After a change of colours or denim, run it again instead of
editing the results:

    python3 assets-src/cinnamon/make-cinnamon.py        # needs Pillow and sassc

* `_denim.scss`: the look: cranberry denim panel and buttons, mulled wine lines under open windows, pine green selection. The
  buttons are the GTK ones: their edge, lines and glass are SVGs that the script draws from the `@button_*` colours.
* `upstream/`: the stylesheet of Cinnamon's default theme, unchanged; it gives every element its shape and size.
* `_legacy.scss`: names that only older Cinnamon versions use.

`cinnamon/thumbnail.png` (the picture in System Settings → Themes) is a screenshot, not made by the script.
Tried in Cinnamon 6.6.9. Choose it with `gsettings set org.cinnamon.theme name 'Denim-Holiday'`.

## License

GNU GPL version 2 or (at your option) any later version, see [LICENSE](LICENSE).
