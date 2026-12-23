"""Animated onboarding cover: key art + falling maple leaves only (seamless 12 fps loop).

Leaves are small pixel sprites in the cover's autumn palette that tumble through 4 poses while they fall
and sway. Every leaf falls a whole number of times per loop, so the loop is seamless.
Writes assets/ui/title_anim/{base.png, fx_sheet.png, anim.json, preview.gif}.  Run: python art/gen_title_anim.py
"""
import math, os, random, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import blackwater as BW                                        # noqa: E402

SRC = os.path.join(os.path.dirname(HERE), 'assets', 'ui', 'keyart_cover_case_closed.png')
LOGO = (28, 22, 245, 160)                                       # no leaf crosses the title lettering
N = 72                                                          # 6 s loop at 12 fps

im = Image.open(SRC).convert('RGB')
BW.W, BW.H = im.size
cache = {}
base = [[cache.setdefault(im.getpixel((x, y)), BW.near(im.getpixel((x, y)))) for x in range(BW.W)] for y in range(BW.H)]

# leaf colours close to the cover's foliage (light, mid, dark vein, dark-red outline that still reads on the night sky)
PALETTES = [[BW.near(c) for c in pal] for pal in (
    ((240, 132, 64), (204, 78, 42), (150, 44, 34), (110, 32, 30)),
    ((226, 104, 50), (182, 58, 36), (128, 36, 30), (96, 28, 28)),
    ((244, 168, 76), (214, 116, 50), (160, 70, 36), (118, 48, 30)),
)]
MAPLE = ["..4.4..",          # 7x7 maple leaf: lobes, vein, stem
         ".41414.",
         "4112114",
         "4122214",
         ".41314.",
         "..434..",
         "...4..."]
rot = lambda sp: [''.join(sp[len(sp) - 1 - j][i] for j in range(len(sp))) for i in range(len(sp[0]))]
EDGE = [".......", ".......", "..4444.", "4411134", "..4444.", ".......", "......."]
POSES = [MAPLE, rot(MAPLE), EDGE, rot(rot(rot(MAPLE)))]              # face-on, turned, edge-on, turned back
SMALL_LEAF = [".4.4.", "41214", "41314", ".434.", "..4.."]
SMALL = [SMALL_LEAF, rot(SMALL_LEAF), [".....", "44444", "41234", "44444", "....."], rot(rot(rot(SMALL_LEAF)))]


def make_leaves(seed):
    rnd = random.Random(seed)
    spawn = [(0, 95, 12), (330, BW.W, 11), (245, 340, 5)]       # left canopy, right canopy, over the path
    out = []
    for x0, x1, n in spawn:
        for _ in range(n):
            out.append(dict(x=rnd.uniform(x0, x1), y=rnd.uniform(0, BW.H), falls=rnd.choice((1, 1, 2)),
                            sway=rnd.uniform(4, 12), sway_cycles=rnd.choice((1, 2, 3)), phase=rnd.uniform(0, 6.28),
                            drift=rnd.uniform(-18, 6), spin=rnd.choice((2, 3, 4, 6)), pal=rnd.choice(PALETTES),
                            sprite=POSES if rnd.random() < 0.75 else SMALL))
    return out


def draw(f, sprite, x, y, pal):
    for j, row in enumerate(sprite):
        for i, ch in enumerate(row):
            if ch != '.':
                px, py = int(x) + i, int(y) + j
                if not (LOGO[0] <= px < LOGO[2] and LOGO[1] <= py < LOGO[3]):
                    f.px(px, py, pal[int(ch) - 1])


leaves = make_leaves(81)
frames = []
for t in range(N):
    f = BW.Frame(base)
    u = t / N
    for L in leaves:
        span = BW.H + 12
        y = (L['y'] + L['falls'] * span * u) % span - 6            # whole falls per loop -> seamless
        x = L['x'] + L['drift'] * math.sin(2 * math.pi * u) + L['sway'] * math.sin(2 * math.pi * L['sway_cycles'] * u + L['phase'])
        draw(f, L['sprite'][int(L['spin'] * len(L['sprite']) * u) % len(L['sprite'])], x, y, L['pal'])
    frames.append(f.ov)
BW.OUT = os.path.join(os.path.dirname(HERE), 'assets', 'ui')
print(BW.export('title_anim', base, frames, True, 'Onboarding cover - falling leaves'), N)
