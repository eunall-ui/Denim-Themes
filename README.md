# Denim Themes

Two GTK themes with denim pill buttons, derived from Carbonfibre (Emrah Ünal, 2008), GPL v2:

* **[Denim-Beach](Denim-Beach/README.md)** — light: sand, sky turquoise selection, orange accents, ice blue denim buttons with black text.
* **[Denim-Dark](Denim-Dark/README.md)** — dark: warm dark grey, light indigo selection, copper accents, raw denim buttons with white text.

Both cover GTK 2, GTK 3, GTK 4 and GNOME Shell.

## Install

    git clone <this repository> ~/denim-themes
    mkdir -p ~/.local/share/themes
    cp -r ~/denim-themes/Denim-Beach ~/denim-themes/Denim-Dark ~/.local/share/themes/
    gsettings set org.gnome.desktop.interface gtk-theme 'Denim-Beach'    # or 'Denim-Dark'

The GNOME Shell part is built on your computer (see the README of each theme):

    ~/.local/share/themes/Denim-Beach/gnome-shell/install-shell-theme.sh
    gsettings set org.gnome.shell.extensions.user-theme name 'Denim-Beach'

## License

GPL v2, see [LICENSE](LICENSE).
