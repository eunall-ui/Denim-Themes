grain-dock.png is the ISO 100 film grain of the dock, made with
  python3 film-grain.py grain.png --grain 0.38 --amount 2.6 --seed 100 --base '#EBE9DC'
and tiled to 3840x96 (ImageMagick: convert -size 3840x96 tile:grain.png grain-dock.png).
--grain is the crystal size (ISO 200 ~0.48, ISO 400 ~0.6), --amount the strength. Needs numpy and Pillow.
After changing it, run ../install-shell-theme.sh again.
