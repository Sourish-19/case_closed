"""Blackwater historical sequence (BW01-BW08): traced key frames + seamless 12 fps effect loops.

For each scene writes art/out/blackwater/<BWxx>/:
  base.png            traced key frame (480x270, x4 = 1920x1080)
  fx_sheet.png        transparent effects-only frames (composite over base in engine: cheapest, no lag)
  full_sheet.png      flattened frames (base + fx)
  anim.json           fps, frame size/count, grid, loop flag
  preview.gif / .webp 2x previews at the real frame rate
"""
import json
import math
import os
import random
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace import PAL, KEYS, to_lab, trace  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project root (tools/art/..)
OUT = os.path.join(ROOT, 'tools', 'art', 'out', 'blackwater')
W, H, FPS = 480, 270, 12
# letterbox bars removed: crop of each 1920x1080 reference (16:9, sides trimmed, no stretch)
CROP = {'BW01': (111, 62, 1809, 1017), 'BW02': (121, 68, 1799, 1012), 'BW03': (120, 67, 1800, 1012),
        'BW04': (114, 64, 1805, 1015), 'BW05': (0, 0, 1920, 1080), 'BW06': (107, 60, 1812, 1019)}
RGB = {k: tuple(int(PAL[k][i:i + 2], 16) for i in (0, 2, 4)) for k in KEYS}
LAB = {k: to_lab(np.array([RGB[k]], float))[0] for k in KEYS}


def near(rgb):
    t = to_lab(np.array([rgb], float))[0]
    return min(KEYS, key=lambda k: ((LAB[k] - t) ** 2).sum())


def lighter(k, dl):
    t = LAB[k] + np.array([dl, 0, 0])
    return min(KEYS, key=lambda q: ((LAB[q] - t) ** 2).sum())


LIGHT = {k: [k] + [lighter(k, 9 * s) for s in (1, 2, 3, 4)] for k in KEYS}
RAIN_A, RAIN_B, RAIN_C = near((150, 165, 200)), near((110, 125, 165)), near((190, 205, 230))
SPLASH = near((200, 214, 236))
FOAM = near((214, 224, 240))
BOLT, BOLT_CORE = near((190, 196, 255)), near((246, 246, 255))
LEAF = [near((176, 52, 40)), near((214, 104, 44)), near((150, 40, 36))]
PLANK, PLANK_D = near((120, 80, 50)), near((70, 46, 32))


class Frame:
    def __init__(self, base):
        self.base = base
        self.ov = [[None] * W for _ in range(H)]

    def px(self, x, y, k):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H and k:
            self.ov[y][x] = k

    def lit(self, x, y, steps):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            src = self.ov[y][x] or self.base[y][x]
            self.ov[y][x] = LIGHT[src][min(steps, 4)]


# ------------------------------------------------------------------ masks
def masks(base, water_box=None, sky_box=None, glass_box=None):
    m = {'warm': [], 'water': [], 'sky': [], 'glass': []}
    for y in range(H):
        for x in range(W):
            k = base[y][x]
            L, a, b = LAB[k]
            if L > 60 and b > 28 and a > -2:
                m['warm'].append((x, y))
            if water_box and water_box[0] <= x < water_box[2] and water_box[1] <= y < water_box[3] and b < -4 and 12 < L < 70:
                m['water'].append((x, y))
            if sky_box and sky_box[0] <= x < sky_box[2] and sky_box[1] <= y < sky_box[3] and b < -6 and L < 50:
                m['sky'].append((x, y))
            if glass_box and glass_box[0] <= x < glass_box[2] and glass_box[1] <= y < glass_box[3] and b < -4 and L < 48:
                m['glass'].append((x, y))
    m['glass_set'] = set(m['glass'])
    return m


# ------------------------------------------------------------------ effects (all periodic in N frames)
def fx_rain(f, t, N, seed, density, layers=((RAIN_A, 6, 3, 2), (RAIN_B, 4, 2, 1), (RAIN_C, 8, 4, 3)), clip=None, slant=2, xr=(0, W), yr=(0, H)):
    rnd = random.Random(seed)
    for li, (col, length, k_speed, dx_ratio) in enumerate(layers):
        n = int(density * (0.6 + 0.4 * li))
        span = H + length
        for i in range(n):
            x0, y0 = rnd.randrange(-40, W + 40), rnd.randrange(span)
            travel = k_speed * span                      # whole number of wraps per loop => seamless
            y = (y0 + travel * t / N) % span - length
            x = x0 - (y + length) * slant / 6
            for j in range(length):
                xx, yy = x - j * slant / 6, y + j
                if (clip is None or (int(xx), int(yy)) in clip) and xr[0] <= xx < xr[1] and yr[0] <= yy < yr[1]:
                    f.px(xx, yy, col)


def fx_splash(f, t, N, seed, area, n):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(area[0], area[2]), rnd.randrange(area[1], area[3])
        ph = (rnd.randrange(N) + t) % N
        life = 3
        if ph < life:
            r = ph + 1
            f.px(x, y - r // 2, SPLASH)
            f.px(x - r, y, SPLASH)
            f.px(x + r, y, SPLASH)


def fx_shimmer(f, t, N, pts, strength=1, cycles=2, scale=0.35):
    for (x, y) in pts:
        v = math.sin((x * scale + y * 1.7) + 2 * math.pi * cycles * t / N) + 0.6 * math.sin(x * 0.11 - y * 0.9 - 2 * math.pi * t / N)
        if v > 1.15:
            f.lit(x, y, strength + (1 if v > 1.45 else 0))


def fx_crests(f, t, N, area, rows, seed, k=1):
    rnd = random.Random(seed)
    for i in range(rows):
        y = rnd.randrange(area[1], area[3])
        x0 = rnd.randrange(W)
        L = rnd.randrange(10, 30)
        sh = int((x0 + k * W * t / N) % (W + 60)) - 30
        for j in range(L):
            yy = y + int(1.5 * math.sin((sh + j) * 0.3))
            if area[0] <= sh + j < area[2]:
                f.px(sh + j, yy, FOAM if j % 3 else SPLASH)


def fx_flicker(f, t, N, pts, seed, depth=1):
    rnd = random.Random(seed)
    phase = {}
    for (x, y) in pts:
        cell = (x // 6, y // 6)
        if cell not in phase:
            phase[cell] = (rnd.random() * 2 * math.pi, rnd.choice((1, 2, 3)))
        p, m = phase[cell]
        v = math.sin(p + 2 * math.pi * m * t / N)
        if v > 0.55:
            f.lit(x, y, depth)


def fx_leaves(f, t, N, seed, n, area=(0, 0, W, H)):
    rnd = random.Random(seed)
    for i in range(n):
        x0, y0 = rnd.randrange(area[0], area[2]), rnd.randrange(area[1], area[3])
        span = area[3] - area[1]
        y = area[1] + (y0 - area[1] + span * t / N) % span
        x = x0 + 18 * t / N * (1 + i % 2) + 4 * math.sin(2 * math.pi * (t / N * 3 + i / 7))
        col = LEAF[i % 3]
        f.px(x % W, y, col)
        if (t + i) % 4 < 2:
            f.px((x + 1) % W, y, col)
        else:
            f.px(x % W, y + 1, col)


def fx_lightning(f, t, N, at, sky, seed, bolt_x=None):
    """Two-beat flash on frames at, at+1 (bright) and at+3 (afterglow), seamless because it is frame-indexed."""
    d = t - at
    if d not in (0, 1, 3):
        return
    steps = {0: 3, 1: 2, 3: 1}[d]
    for (x, y) in sky:
        if (x + y + d) % (1 if steps >= 2 else 2) == 0:
            f.lit(x, y, steps)
    if d in (0, 1) and bolt_x is not None:
        rnd = random.Random(seed)
        x, y = bolt_x, 0
        while y < 90:
            ny = y + rnd.randrange(4, 9)
            nx = x + rnd.randrange(-6, 7)
            for s in range(ny - y):
                xx = x + (nx - x) * s / max(1, ny - y)
                f.px(xx, y + s, BOLT_CORE)
                f.px(xx + 1, y + s, BOLT)
            if rnd.random() < 0.3:                       # small branch
                bx, by = nx, ny
                for s in range(8):
                    f.px(bx + s, by + s // 2, BOLT)
            x, y = nx, ny


def fx_debris(f, t, N, area, seed, n=5):
    rnd = random.Random(seed)
    for i in range(n):
        y = rnd.randrange(area[1] + 6, area[3] - 4)
        x0 = rnd.randrange(W)
        L = rnd.randrange(6, 12)
        x = (x0 + W * t / N * (1 if i % 2 else 2)) % (W + 20) - 10
        bob = int(1.2 * math.sin(2 * math.pi * (2 * t / N + i / 5)))
        for j in range(L):
            f.px(x + j, y + bob, PLANK)
            f.px(x + j, y + bob + 1, PLANK_D)
        f.px(x - 1, y + bob + 1, FOAM)
        f.px(x + L, y + bob + 1, FOAM)


def fx_ripples(f, t, N, pts_area, seed, n=8):
    rnd = random.Random(seed)
    for i in range(n):
        cx, cy = rnd.randrange(pts_area[0], pts_area[2]), rnd.randrange(pts_area[1], pts_area[3])
        ph = (rnd.randrange(N) + t) % N
        r = ph % 8
        if r < 6:
            for a in range(0, 360, 20):
                f.px(cx + (r + 1) * math.cos(math.radians(a)), cy + (r + 1) * 0.4 * math.sin(math.radians(a)), SPLASH if r < 3 else RAIN_A)


# ------------------------------------------------------------------ scene definitions
def scene_frames(name, base, N):
    if name == 'BW01':
        m = masks(base, water_box=(127, 192, W, H))
        def fx(f, t):
            fx_shimmer(f, t, N, m['water'], 1, cycles=2)
            fx_flicker(f, t, N, m['warm'], 11, 1)
            fx_leaves(f, t, N, 3, 10, (0, 0, 195, H))
    elif name == 'BW02':
        m = masks(base, glass_box=(203, 6, 380, 84))
        def fx(f, t):
            fx_rain(f, t, N, 5, 30, clip=m['glass_set'], slant=1)
            fx_flicker(f, t, N, m['warm'], 12, 1)
            fx_lightning(f, t, N, 30, m['glass'], 7)
    elif name == 'BW03':
        m = masks(base, water_box=(0, 215, W, H), sky_box=(0, 0, W, 118))
        def fx(f, t):
            fx_lightning(f, t, N, 20, m['sky'], 9, bolt_x=400)
            fx_shimmer(f, t, N, m['water'], 1, cycles=3)
            fx_rain(f, t, N, 21, 120)
            fx_splash(f, t, N, 22, (0, 227, W, H), 70)
            fx_flicker(f, t, N, m['warm'], 13, 1)
            fx_leaves(f, t, N, 4, 8, (0, 0, W, 210))
    elif name == 'BW04':
        m = masks(base, water_box=(0, 130, W, H), sky_box=(0, 0, W, 84))
        def fx(f, t):
            fx_lightning(f, t, N, 34, m['sky'], 10, bolt_x=444)
            fx_shimmer(f, t, N, m['water'], 1, cycles=3, scale=0.25)
            fx_crests(f, t, N, (0, 152, W, H), 22, 30, k=1)
            fx_debris(f, t, N, (0, 163, W, 266), 31, 5)
            fx_rain(f, t, N, 32, 120)
            fx_splash(f, t, N, 33, (0, 152, W, H), 60)
            fx_flicker(f, t, N, m['warm'], 14, 1)
    elif name == 'BW05':
        m = masks(base, water_box=(0, 140, W, H), sky_box=(20, 0, 300, 70))
        def fx(f, t):
            fx_shimmer(f, t, N, m['water'], 1, cycles=2, scale=0.3)
            fx_crests(f, t, N, (0, 200, W, H), 20, 40, k=1)
            fx_debris(f, t, N, (0, 160, 220, 250), 42, 4)
            fx_rain(f, t, N, 41, 110)
            fx_splash(f, t, N, 43, (0, 165, W, H), 55)
            fx_flicker(f, t, N, m['warm'], 15, 1)
            fx_leaves(f, t, N, 6, 7, (330, 40, W, 200))
    elif name == 'BW06':
        m = masks(base, water_box=(0, 214, W, H))
        def fx(f, t):
            fx_shimmer(f, t, N, m['water'], 1, cycles=1)
            fx_ripples(f, t, N, (15, 225, W - 20, H - 4), 51, 10)
            fx_rain(f, t, N, 52, 22, layers=((RAIN_A, 4, 1, 1), (RAIN_B, 3, 1, 1)))
            fx_flicker(f, t, N, m['warm'], 16, 1)
            fx_leaves(f, t, N, 5, 6, (262, 0, W, 186))
    frames = []
    for t in range(N):
        f = Frame(base)
        fx(f, t)
        frames.append(f.ov)
    return frames


# ------------------------------------------------------------------ export
def to_img(rows_or_ov, base=None):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    p = img.load()
    for y in range(H):
        for x in range(W):
            k = rows_or_ov[y][x]
            if k is None and base is not None:
                k = base[y][x]
            if k and k != '.':
                p[x, y] = RGB[k] + (255,)
    return img


def export(name, base, ovs, loop=True, title=None):
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    N = len(ovs)
    cols = 8
    gw, gh = cols, (N + cols - 1) // cols
    fx_sheet = Image.new('RGBA', (W * gw, H * gh), (0, 0, 0, 0))
    full_sheet = Image.new('RGBA', (W * gw, H * gh), (0, 0, 0, 0))
    full_frames = []
    for i, ov in enumerate(ovs):
        fi = to_img(ov)
        fu = to_img(ov, base)
        fx_sheet.paste(fi, ((i % cols) * W, (i // cols) * H))
        full_sheet.paste(fu, ((i % cols) * W, (i // cols) * H))
        full_frames.append(fu)
    to_img(base).save(os.path.join(d, 'base.png'))
    fx_sheet.save(os.path.join(d, 'fx_sheet.png'))
    full_sheet.save(os.path.join(d, 'full_sheet.png'))
    json.dump({'scene': name, 'title': title, 'fps': FPS, 'frameWidth': W, 'frameHeight': H, 'frames': N,
               'columns': cols, 'rows': gh, 'loop': loop, 'scale': 4,
               'usage': 'Draw base.png once, then play fx_sheet.png frames over it at fps (or play full_sheet.png alone).'},
              open(os.path.join(d, 'anim.json'), 'w'), indent=1)
    pal = Image.new('P', (16, 16))
    flat = []
    for k in KEYS:
        flat += list(RGB[k])
    pal.putpalette(flat + [0] * (768 - len(flat)))
    gif = [f.convert('RGB').resize((W * 2, H * 2), Image.NEAREST).quantize(palette=pal, dither=Image.Dither.NONE) for f in full_frames]
    gif[0].save(os.path.join(d, 'preview.gif'), save_all=True, append_images=gif[1:], duration=83, loop=0 if loop else 1,
                optimize=False, disposal=1)
    big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in full_frames]
    big[0].save(os.path.join(d, 'preview.webp'), save_all=True, append_images=big[1:], duration=83, loop=0, lossless=True)
    return d


TITLES = {'BW01': 'Blackwater before the flood', 'BW02': 'The historical warnings', 'BW03': 'The storm',
          'BW04': 'The flood', 'BW05': "Thomas's rescue", 'BW06': 'The aftermath'}
LENGTH = {'BW01': 24, 'BW02': 48, 'BW03': 48, 'BW04': 48, 'BW05': 24, 'BW06': 24}

if __name__ == '__main__':
    bases = json.load(open(os.path.join(OUT, 'bases.json')))
    only = sys.argv[1:] or list(LENGTH)
    for n in only:
        ovs = scene_frames(n, bases[n], LENGTH[n])
        print(export(n, bases[n], ovs, True, TITLES[n]), len(ovs))
