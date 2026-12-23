"""BW07 (the official history) and BW08 (present-day Ashford): composed sequences in the traced palette.

BW07: newspapers and an official inquiry land on a lamp-lit desk; sepia halftone photos made from the traced
flood/rescue/university art. Nothing reveals Alden's responsibility or Thomas's false safety report.
BW08: sepia-to-colour dissolve into the present-day Moonlit Cloister with "37 YEARS LATER", plus an ambient loop.
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blackwater as BW  # noqa: E402
from trace import trace  # noqa: E402

W, H = BW.W, BW.H
near, RGB, LAB = BW.near, BW.RGB, BW.LAB

FONT = {  # 5x7
 'A': '01110100011000111111100011000110001', 'B': '11110100011000111110100011000111110', 'C': '01111100001000010000100001000001111',
 'D': '11110100011000110001100011000111110', 'E': '11111100001000011110100001000011111', 'F': '11111100001000011110100001000010000',
 'G': '01111100001000010111100011000101111', 'H': '10001100011000111111100011000110001', 'I': '11111001000010000100001000010011111',
 'J': '00111000100001000010100101001001100', 'K': '10001100101010011000101001001010001', 'L': '10000100001000010000100001000011111',
 'M': '10001110111010110101100011000110001', 'N': '10001110011010110011100011000110001', 'O': '01110100011000110001100011000101110',
 'P': '11110100011000111110100001000010000', 'Q': '01110100011000110001101011001001101', 'R': '11110100011000111110101001001010001',
 'S': '01111100001000001110000010000111110', 'T': '11111001000010000100001000010000100', 'U': '10001100011000110001100011000101110',
 'V': '10001100011000110001100010101000100', 'W': '10001100011000110101101011101110001', 'X': '10001100010101000100010101000110001',
 'Y': '10001100010101000100001000010000100', 'Z': '11111000010001000100010001000011111',
 '0': '01110100011001110101110011000101110', '1': '00100011000010000100001000010001110', '2': '01110100010000100010001000100011111',
 '3': '11110000010000101110000010000111110', '4': '00010001100101010010111110001000010', '5': '11111100001111000001000011000101110',
 '6': '00110010001000011110100011000101110', '7': '11111000010001000100010000100001000', '8': '01110100011000101110100011000101110',
 '9': '01110100011000101111000010001001100', ' ': '0' * 35, '.': '00000000000000000000000000110001100',
 ',': '00000000000000000000001100010001000', '-': '00000000000000011111000000000000000', ':': '00000011000110000000011000110000000',
 "'": '00100001000100000000000000000000000', '—': '00000000000000011111000000000000000', '·': '00000000000010001110001000000000000',
}


def text(g, s, x, y, col, scale=1, bold=False):
    cx = x
    for ch in s.upper():
        bits = FONT.get(ch, FONT[' '])
        for j in range(7):
            for i in range(5):
                if bits[j * 5 + i] == '1':
                    for a in range(scale):
                        for b in range(scale):
                            for bb in ((0, 1) if bold else (0,)):
                                px(g, cx + i * scale + b + bb, y + j * scale + a, col)
        cx += 6 * scale + (1 if bold else 0)
    return cx


def text_w(s, scale=1, bold=False):
    return len(s) * (6 * scale + (1 if bold else 0))


def px(g, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


SEPIA = [near(c) for c in ((52, 36, 28), (96, 70, 48), (146, 112, 78), (196, 164, 120), (232, 214, 180))]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def sepia_photo(src_rows, x0, y0, w, h):
    """Downsample a traced scene to w x h and render it as an ordered-dither sepia halftone."""
    Hs, Ws = len(src_rows), len(src_rows[0])
    out = [['.'] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            k = src_rows[int(y0 + y * (Hs - y0) / h)][int(x0 + x * (Ws - x0) / w)] if False else src_rows[min(Hs - 1, y * Hs // h)][min(Ws - 1, x * Ws // w)]
            L = LAB[k][0] / 100
            v = L * 4 + (BAYER[y % 4][x % 4] / 16 - 0.5) * 0.9
            out[y][x] = SEPIA[max(0, min(4, int(round(v))))]
    return out


PAPER, PAPER_S, PAPER_D, INK, INK_L, RED = near((232, 220, 190)), near((205, 188, 150)), near((160, 138, 100)), near((44, 36, 40)), near((110, 96, 90)), near((150, 46, 42))
WOOD = [near(c) for c in ((70, 44, 30), (92, 60, 40), (118, 80, 52), (56, 36, 26))]
SHADOW = near((30, 22, 22))


def desk():
    import random
    rnd = random.Random(8)
    g = [[WOOD[1]] * W for _ in range(H)]
    for row in range(0, H, 27):                          # horizontal planks, per-plank tone, long grain lines
        tone = rnd.choice((0, 1, 1, 2))
        ends = sorted(rnd.sample(range(60, W - 60), 2))
        grains = [(rnd.randrange(row + 3, row + 24), rnd.random() * 6.28, rnd.choice((0.02, 0.03, 0.045))) for _ in range(6)]
        for y in range(row, min(H, row + 27)):
            for x in range(W):
                c = WOOD[tone]
                for gy, ph, fr in grains:
                    if y == int(gy + 1.6 * math.sin(x * fr + ph)):
                        c = WOOD[3] if tone < 2 else WOOD[0]
                g[y][x] = c
            for e in ends:
                if abs(y - row) > 1:
                    g[y][e] = WOOD[3]
        for x in range(W):
            if row + 26 < H:
                g[row + 26][x] = WOOD[3]
            g[row][x] = WOOD[min(2, tone + 1)]
        for _ in range(2):                               # knots
            kx, ky = rnd.randrange(20, W - 20), rnd.randrange(row + 6, row + 21)
            for t in range(0, 360, 30):
                g[int(ky + 2 * math.sin(math.radians(t)))][int(kx + 4 * math.cos(math.radians(t)))] = WOOD[3]
    return g


def doc(w, h, masthead, date, headline, sub, photo=None, stamp=None, typed=False):
    g = [[PAPER] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if x in (0, w - 1) or y in (0, h - 1):
                g[y][x] = PAPER_D
            elif (x * 31 + y * 17) % 97 == 0:
                g[y][x] = PAPER_S                        # paper tooth
    def T(s, x, y, c, sc=1, bold=False):
        cx = x
        for ch in s.upper():
            bits = FONT.get(ch, FONT[' '])
            for j in range(7):
                for i in range(5):
                    if bits[j * 5 + i] == '1':
                        for a in range(sc):
                            for b in range(sc):
                                for bb in ((0, 1) if bold else (0,)):
                                    xx, yy = cx + i * sc + b + bb, y + j * sc + a
                                    if 0 <= xx < w and 0 <= yy < h:
                                        g[yy][xx] = c
            cx += 6 * sc + (1 if bold else 0)
    y = 4
    if masthead:
        T(masthead, (w - text_w(masthead, 1, True)) // 2, y, INK, 1, True); y += 9
        for x in range(4, w - 4):
            g[y][x] = INK; g[y + 2][x] = INK_L
        y += 4
    T(date, 4, y, INK_L); y += 10
    T(headline, (w - text_w(headline, 1, True)) // 2, y, INK, 1, True); y += 10
    if sub:
        T(sub, (w - text_w(sub)) // 2, y, INK_L); y += 10
    if photo:
        ph = photo
        px0 = (w - len(ph[0])) // 2
        for j, r in enumerate(ph):
            for i, c in enumerate(r):
                g[y + j][px0 + i] = c
        for i in range(-1, len(ph[0]) + 1):
            g[y - 1][px0 + i] = INK; g[y + len(ph)][px0 + i] = INK
        for j in range(-1, len(ph) + 1):
            g[y + j][px0 - 1] = INK; g[y + j][px0 + len(ph[0])] = INK
        y += len(ph) + 4
    while y < h - 6:                                     # body columns: greyed type lines (no readable text)
        for col in range(2):
            x0 = 5 + col * (w // 2)
            L = (w // 2) - 9 - ((y * 7 + col * 3) % 9)
            for x in range(x0, x0 + L):
                if (x // 3 + y) % 7 != 0:
                    g[y][x] = INK_L if typed else PAPER_D
        y += 4
    if stamp:
        sx, sy = w - text_w(stamp, 1, True) - 12, h - 22
        for x in range(sx - 3, sx + text_w(stamp, 1, True) + 2):
            g[sy - 3][x] = RED; g[sy + 9][x] = RED
        for yy in range(sy - 3, sy + 10):
            g[yy][sx - 3] = RED; g[yy][sx + text_w(stamp, 1, True) + 1] = RED
        T(stamp, sx, sy, RED, 1, True)
    return g


def blit(g, d, x0, y0, shadow=True):
    if shadow:
        for j in range(len(d)):
            for i in range(len(d[0])):
                xx, yy = x0 + i + 3, y0 + j + 3
                if 0 <= xx < W and 0 <= yy < H:
                    g[yy][xx] = SHADOW
    for j, r in enumerate(d):
        for i, c in enumerate(r):
            if c != '.':
                px(g, x0 + i, y0 + j, c)


def lamp_glow(g, cx, cy, r):
    for y in range(max(0, cy - r), min(H, cy + r)):
        for x in range(max(0, cx - r), min(W, cx + r)):
            d = math.hypot(x - cx, (y - cy) * 1.2) / r
            if d < 1:
                steps = 2 if d < 0.45 else (1 if d < 0.8 or (x + y) % 2 == 0 else 0)
                for _ in range(steps):
                    g[y][x] = BW.LIGHT[g[y][x]][1]


def vignette(g, n=26):
    for y in range(H):
        for x in range(W):
            d = min(x, y, W - 1 - x, H - 1 - y)
            if d < n and ((x + y) % 2 == 0 or d < n // 2):
                L = LAB[g[y][x]][0]
                g[y][x] = min(BW.KEYS, key=lambda q: ((LAB[q] - (LAB[g[y][x]] - np.array([10, 0, 0]))) ** 2).sum())


def bw07():
    bases = json.load(open(os.path.join(BW.OUT, 'bases.json')))
    cover = trace(os.path.join(BW.ROOT, 'tools', 'art', 'src', 'cover_key_art.png'), (836, 0, 1672, 470), 240, 135)
    docs = [
        (doc(150, 150, 'THE ASHFORD COURIER', '14 OCTOBER 1989', 'BLACKWATER FLOODED', 'RECORD RAIN SWAMPS TOWN',
             sepia_photo(bases['BW04'], 0, 0, 134, 66)), (10, 14), 12),
        (doc(150, 150, 'THE ASHFORD COURIER', '16 OCTOBER 1989', 'THOMAS HAILED A HERO', 'LEADS NIGHT RESCUES',
             sepia_photo(bases['BW05'], 0, 0, 116, 66)), (168, 26), 30),
        (doc(142, 170, None, 'MUNICIPAL INQUIRY 1990', 'BLACKWATER FINDINGS', 'CAUSE: RECORD RAINFALL', None, 'FILED', True),
         (328, 12), 48),
        (doc(180, 150, 'THE ASHFORD COURIER', 'SEPTEMBER 1994', 'ASHFORD UNIVERSITY OPENS', 'NEW CAMPUS ON BLACKWATER SITE',
             sepia_photo(cover, 0, 0, 150, 72)), (140, 116), 66),
    ]
    N = 100
    base = desk()
    lamp_glow(base, 430, 30, 150)
    vignette(base)
    frames = []
    for t in range(N):
        g = [r[:] for r in base]
        for d, (x, y), at in docs:
            if t < at:
                continue
            k = min(1.0, (t - at) / 5)                  # 5-frame ease-out drop
            ease = 1 - (1 - k) ** 3
            blit(g, d, x, int(y - 40 * (1 - ease)), shadow=k >= 1)
        frames.append(g)
    return base, frames


def bw08():
    cl = trace(os.path.join(BW.ROOT, 'tools', 'art', 'src', 'scene_cloister.png'), (0, 0, 1672, 941), W, H)
    sep = sepia_photo(cl, 0, 0, W, H)
    m = BW.masks(cl, water_box=(0, 150, W, H))
    N = 72
    frames = []
    for t in range(N):
        thr = max(0, min(16, (t - 6) * 16 / 24))         # dissolve frames 6..30
        g = [[cl[y][x] if BAYER[y % 4][x % 4] < thr else sep[y][x] for x in range(W)] for y in range(H)]
        f = BW.Frame(g)
        if t >= 24:
            BW.fx_shimmer(f, t, 24, m['water'], 1, cycles=1)
            BW.fx_flicker(f, t, 24, m['warm'], 61, 1)
            BW.fx_leaves(f, t, 24, 62, 6, (300, 0, W, 200))
        for y in range(H):
            for x in range(W):
                if f.ov[y][x]:
                    g[y][x] = f.ov[y][x]
        a = 0 if t < 20 else (min(1, (t - 20) / 8) if t < 60 else max(0, 1 - (t - 60) / 8))
        if a > 0:                                          # title card, dithered fade
            for s, y, sc in (('ASHFORD UNIVERSITY', 45, 2), ('37 YEARS LATER', 64, 1)):   # below the HUD ribbon/buttons (end y=39)
                tw = text_w(s, sc, True)
                tmp = [[None] * W for _ in range(H)]
                class _G(list):
                    pass
                layer = [[None] * W for _ in range(H)]
                text(layer, s, (W - tw) // 2 + 1, y + 1, BW.near((20, 14, 18)), sc, True)
                text(layer, s, (W - tw) // 2, y, BW.near((244, 226, 186)), sc, True)
                for yy in range(H):
                    for xx in range(W):
                        if layer[yy][xx] and BAYER[yy % 4][xx % 4] < a * 16:
                            g[yy][xx] = layer[yy][xx]
        frames.append(g)
    # ambient loop (no title)
    loop = []
    for t in range(24):
        f = BW.Frame(cl)
        BW.fx_shimmer(f, t, 24, m['water'], 1, cycles=1)
        BW.fx_flicker(f, t, 24, m['warm'], 61, 1)
        BW.fx_leaves(f, t, 24, 62, 6, (300, 0, W, 200))
        loop.append(f.ov)
    return cl, frames, loop


def as_ov(base, frames):
    """Convert full frames to overlays (only pixels that differ from base)."""
    return [[[g[y][x] if g[y][x] != base[y][x] else None for x in range(W)] for y in range(H)] for g in frames]


if __name__ == '__main__':
    b7, f7 = bw07()
    print(BW.export('BW07', b7, as_ov(b7, f7), False, 'The official history'))
    if 'bw07' in sys.argv:
        sys.exit()
    b8, f8, loop8 = bw08()
    print(BW.export('BW08', b8, as_ov(b8, f8), False, 'Present-day Ashford'))
    print(BW.export('BW08_ambient', b8, loop8, True, 'Present-day Ashford (ambient loop)'))
