#!/bin/bash
# Lets the Denim Holiday Edition theme colour Ubuntu Dock / Dash to Dock, and fixes the panel-mode ends.
# Shows the current values first, so you can put them back (gsettings set ... <old value>).
S=org.gnome.shell.extensions.dash-to-dock
echo "current dock settings:"
gsettings list-recursively $S | grep -E " (apply-custom-theme|custom-background-color|background-color|transparency-mode|background-opacity|extend-height|custom-theme-shrink|running-indicator-style) "
# the dock's own built-in theme and custom colour paint over the shell theme: turn them off
gsettings set $S apply-custom-theme false
gsettings set $S custom-background-color false
gsettings set $S transparency-mode 'DEFAULT'
echo "done: the dock now takes its colours from the theme."
