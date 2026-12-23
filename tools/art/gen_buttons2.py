"""Re-trace menu buttons from art/src/ref_buttons.png at 3 px per pixel (keeps bevels, octagon corners, gold rims).
Writes ui_btn2_<family>_<state>.png into art/out/png and assets/ui.  Run: python art/gen_buttons2.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ref_trace import cut_trace          # noqa: E402
from trace import render                 # noqa: E402
ROOT = os.path.dirname(os.path.dirname(HERE))   # project root (tools/art/..)
SRC = os.path.join(HERE, 'src', 'ref_buttons.png')
COLS = [152, 402, 647, 893, 1140, 1385]
STATES = ['default', 'hover', 'pressed', 'selected', 'disabled', 'locked']
ROWS = {'brown': 100, 'parchment': 210, 'red': 325, 'green': 440, 'blue': 553, 'ornate': 1210, 'ribbon': 1730}
for fam, cy in ROWS.items():
    for cx, st in zip(COLS, STATES):
        img = render(cut_trace(SRC, (cx - 122, cy - 46, cx + 122, cy + 46), 3), 1)
        img = img.crop(img.getbbox())
        for d in ('art/out/png', 'assets/ui'):
            img.save(os.path.join(ROOT, d, f'ui_btn2_{fam}_{st}.png'))
    print(fam, img.size)
# square icon frames (row of rounded squares)
for cx, st in zip(COLS[:5], STATES[:5]):
    img = render(cut_trace(SRC, (cx - 53, 624, cx + 53, 726), 3), 1); img = img.crop(img.getbbox())
    for d in ('art/out/png', 'assets/ui'):
        img.save(os.path.join(ROOT, d, f'ui_btn2_square_{st}.png'))
