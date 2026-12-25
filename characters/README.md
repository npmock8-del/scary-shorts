# Characters

Ten original monsters, 1080x1920 PNG, detailed dark silhouette style.

The drawing code is in `art-code/`. Each picture is one function:

- `make.py`: usher, wick, nan, stair
- `make2.py`: sentry, diver (Captain Drip), straw (Hollow Hank), molar, chalk, copycat

To redraw: `pip install cairocffi opencv-python-headless numpy`, then
`python3 make2.py sentry` (no name draws the whole set). Pictures are written
to the folder you run it from. Helpers for glow, fog, rim light and hands are
in `lib.py` and `make.py`.
