#!/usr/bin/env python3
# Makes ../../gtk-3.0/thumbnail.png, the preview that Cinnamon shows for the theme on its Themes page:
# a button, a check box and a radio button, drawn by GTK 3 with the theme itself. Cinnamon shows it 125px wide;
# it is made at twice that size for HiDPI screens.
# Needs PyGObject with GTK 3 and a display (or: xvfb-run python3 make-thumbnail.py).
import os, sys
THEME = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
if 'DENIM_THUMBNAIL' not in os.environ:      # GTK reads these when it starts, so start again with them
    import tempfile, subprocess
    with tempfile.TemporaryDirectory() as tmp:
        os.mkdir(os.path.join(tmp, 'themes'))
        os.symlink(THEME, os.path.join(tmp, 'themes', 'Denim-Thumbnail'))
        env = dict(os.environ, DENIM_THUMBNAIL='1', XDG_DATA_HOME=tmp, GTK_THEME='Denim-Thumbnail',
                   GDK_SCALE='2', GDK_BACKEND='x11')
        sys.exit(subprocess.call([sys.executable, os.path.abspath(__file__)], env=env))

import cairo, gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib
W, H = 125, 37

box = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
radio = Gtk.RadioButton()                    # the first of a group is the chosen one
for widget in (Gtk.Button(label='OK'), Gtk.CheckButton(active=True), radio):
    box.add(widget)
window = Gtk.Window(decorated=False, resizable=False)
window.set_size_request(W, H)
window.add(box)
window.show_all()
window.set_focus(None)

def draw():
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 2 * W, 2 * H)
    surface.set_device_scale(2, 2)
    window.draw(cairo.Context(surface))
    surface.write_to_png(os.path.join(THEME, 'gtk-3.0', 'thumbnail.png'))
    Gtk.main_quit()

GLib.timeout_add(400, draw)
Gtk.main()
