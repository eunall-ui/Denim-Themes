# Denim Themes

GTK themes with denim pill buttons, derived from Carbonfibre (Emrah Ünal, 2008), GPL v2 or later:

* **[Denim-Beach](Denim-Beach/README.md)** — light: sand, sky turquoise selection, orange accents, ice blue denim buttons with black text.
* **[Denim-Mid](Denim-Mid/README.md)** — middle: stone grey, turquoise selection, copper accents, classic indigo denim buttons with white text.
* **[Denim-Dark](Denim-Dark/README.md)** — dark: warm dark grey, light indigo selection, copper accents, raw denim buttons with white text.
* **[Denim-Holiday](Denim-Holiday/README.md)** — *Denim - Holiday Edition*, a limited edition of Denim-Mid: warm sand, pine green selection, mulled wine accents, cranberry denim buttons with white text.

All of them cover GTK 2, GTK 3, GTK 4, GNOME Shell, Cinnamon and the Xfce window manager (Xfwm4).

![Denim-Dark, Denim-Holiday, Denim-Mid and Denim-Beach](screenshots/denim-themes-overview.png)

## Screenshots

GTK 3 widgets in each theme, on its wallpaper:

**Denim-Beach**

![Denim-Beach](screenshots/denim-beach.png)

**Denim-Mid**

![Denim-Mid](screenshots/denim-mid.png)

**Denim-Dark**

![Denim-Dark](screenshots/denim-dark.png)

**Denim-Holiday** (limited edition)

![Denim-Holiday](screenshots/denim-holiday.png)

In GNOME Shell, with its wallpaper:

![Denim-Holiday in GNOME Shell](screenshots/denim-holiday-shell.png)

## Install

    git clone <this repository> ~/denim-themes
    mkdir -p ~/.local/share/themes
    cp -r ~/denim-themes/Denim-* ~/.local/share/themes/
    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Beach'    # or 'Denim-Mid', 'Denim-Dark', 'Denim-Holiday'

The GNOME Shell part is built on your computer (see the README of each theme):

    ~/.local/share/themes/Denim-Beach/gnome-shell/install-shell-theme.sh
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Beach'

### Xfce

The window frames of Xfce (Xfwm4) are in the `xfwm4` folder of each theme: a denim title bar (grey denim for
an unfocused window) with the light and dark lines of the GTK header bars, flat title buttons, and a rounded
denim square with the glass of the buttons under the one you point at.

![Denim-Beach, Denim-Mid and Denim-Dark in Xfwm4](screenshots/xfwm4.png)

After copying the themes as above, choose them in Settings → Appearance (GTK) and Settings → Window Manager
(frames), or:

    xfconf-query -c xsettings -p /Net/ThemeName -s 'Denim-Mid'
    xfconf-query -c xfwm4 -p /general/theme -s 'Denim-Mid'

For HiDPI screens (Settings → Appearance → Window Scaling 2x) choose `Denim-Beach-xhdpi`, `Denim-Mid-xhdpi`
or `Denim-Dark-xhdpi` in Settings → Window Manager: the same frames drawn at twice the size (only Xfwm4; the
GTK part stays `Denim-Beach` etc.). A bold title font (Settings → Window Manager → Title font) looks like the header bars. The title bar is 36px
high, as high as the header bars; for a lower one, run `assets-src/xfwm4/make-xfwm4.py --height 30` in the
theme's folder (see the theme's README).

### Cinnamon

Each theme has a `cinnamon` folder for the panel, the menus, the calendar, the notifications and the dialogs. After
copying the themes as above, choose the same one in System Settings → Themes for both *Applications* and *Desktop*, or:

    gsettings set org.cinnamon.desktop.interface gtk-theme 'Denim-Dark'
    gsettings set org.cinnamon.theme name 'Denim-Dark'

The window frames come from the GTK 3 part, so they need no setting of their own.

![Denim-Dark in Cinnamon](screenshots/denim-dark-cinnamon.png)
![Denim-Beach, Denim-Mid and Denim-Holiday in Cinnamon](screenshots/denim-cinnamon.png)

## Wallpapers

`wallpapers/` has a wallpaper for each theme: the denim of its buttons with wider stripes, under a deeper tint,
a fine grain and a soft vignette. They are SVG files of about 2 KB that stay sharp on any screen (the grain is an
SVG filter, so they take a moment longer to draw: about a second at 1080p, a few seconds at 4K, once per login).
The Holiday one has small trees, gingerbread men, stars, snowflakes, candy canes and baubles scattered over it,
softly, as if printed on the fabric (about 12 KB).

    cp ~/denim-themes/wallpapers/denim-mid.svg ~/.local/share/backgrounds/    # or denim-beach, denim-dark, denim-holiday
    gsettings set org.gnome.desktop.background picture-uri "file://$HOME/.local/share/backgrounds/denim-mid.svg"
    gsettings set org.gnome.desktop.background picture-uri-dark "file://$HOME/.local/share/backgrounds/denim-mid.svg"

On Xfce choose the file in Settings → Desktop. `wallpapers/make-wallpapers.py` makes them again from the themes'
`assets-src/denim.svg` (`--tile` for the stripe width, `--grain 0` for no grain, `--motifs 0` for a plain Holiday one,
`--gold` for gift-wrap gold lines in it).

## Tested on

GNOME Shell 51 with GTK 3 and GTK 4 on Ubuntu; the Xfwm4 frames with Xfwm4 4.18 and 4.20, with and without its compositor (its shadows are as dark as
those of the GTK windows). Other GNOME versions should work (the shell part is built
from the stylesheet of the GNOME Shell you have installed), but are not tested yet: if something looks
wrong, please open an issue with a screenshot.

### Ubuntu: the Appearance panel switches the theme back to Yaru

Changing *Style* or *Accent color* in Ubuntu's Settings → Appearance sets the GTK and/or shell theme to
Yaru again. Select the Denim theme again afterwards:

    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Beach'
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Beach'

(If the second command says the schema is missing, add
`--schemadir ~/.local/share/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas`
after `gsettings`.) The dark style is fine with all four themes. For libadwaita apps, see below.

### Matching colours in libadwaita apps

Apps made with libadwaita (Settings, Files, Text Editor, ...) never use GTK themes, but they follow the
system style and accent colour. These come closest to each Denim theme: the first accent matches the
selection and the check boxes, the second the warm colour of the sliders, switches and progress bars.

| Theme         | Style         | Accent (selection) | Accent (warm) |
|---------------|---------------|--------------------|---------------|
| Denim-Beach   | light         | `teal`             | `yellow`      |
| Denim-Mid     | light or dark | `teal`             | `yellow`      |
| Denim-Dark    | dark          | `blue`             | `brown`       |
| Denim-Holiday | light         | `green`            | `red`         |

Set them with `gsettings` (on Ubuntu, changing them in Settings → Appearance switches the GTK theme back
to Yaru, see above):

    gsettings set org.gnome.desktop.interface color-scheme 'default'    # light; 'prefer-dark' for dark
    gsettings set org.gnome.desktop.interface accent-color 'teal'

(`brown` is only offered on Ubuntu; elsewhere, use `yellow`.)

### LibreOffice looks messy

LibreOffice draws much of its interface itself and does not get along with the pill buttons and the
glass of the Denim themes. To start it with GTK's own Adwaita theme while the rest of the desktop keeps
Denim, copy its launchers to your home folder and add `GTK_THEME=Adwaita` to them:

    mkdir -p ~/.local/share/applications
    for f in /usr/share/applications/libreoffice-*.desktop; do
      sed 's/^Exec=libreoffice/Exec=env GTK_THEME=Adwaita libreoffice/' "$f" > ~/.local/share/applications/"$(basename "$f")"
    done

Close LibreOffice completely and open it again. To undo, delete `~/.local/share/applications/libreoffice-*.desktop`.
(This is for LibreOffice from your distribution's packages; the Snap and Flatpak versions keep their
launchers elsewhere.)

## License

GNU General Public License version 2 or (at your option) any later version
(GPL-2.0-or-later), see [LICENSE](LICENSE).
