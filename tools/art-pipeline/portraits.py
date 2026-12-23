"""Dialogue portraits: 32x32 logical bust, rendered at 3x = 96x96.

Built from the front sprite head so portraits and sprites always match,
with per-expression eye/brow/mouth overlays.
"""
from pix import Canvas
import chars

BG = {'fox': ('R', 'r'), 'rowan': ('N', 'L'), 'elias': ('G', 'g'), 'alden': ('k', 'R'),
      'walter': ('n', 'N'), 'clara': ('r', 'i'), 'edgar': ('s', 'S')}
# eye pixel (left eye top) x positions & row, brow colour
EYES = {'fox': (11, 20, 18, 'o'), 'rowan': (11, 20, 18, 'K'), 'elias': (11, 20, 18, 'S'),
        'alden': (11, 19, 17, 'W'), 'walter': (11, 20, 18, 'W'), 'clara': (11, 20, 18, 'f'),
        'edgar': (11, 20, 18, 'e')}
MOUTH_Y = {'fox': 23, 'rowan': 23, 'elias': 23, 'alden': 23, 'walter': 24, 'clara': 23, 'edgar': 25}
CROP_Y = {'clara': 0}
EXPRESSIONS = ['neutral', 'surprised', 'concerned', 'angry', 'thinking', 'determined']


def portrait(key, expr='neutral'):
    s = chars.CHARS[key]
    spr = Canvas(32, 48)
    if s.get('tail'):
        pass
    chars.torso_front(spr, s, 'front', 0, 0)
    s['head'](spr, 'front', 0)
    lx, rx, ey, brow = EYES[key]
    my = MOUTH_Y[key]
    if expr == 'surprised':
        for x in (lx, rx):
            spr.rect(x, ey - 1, 2 if key != 'alden' else 2, 3, 'K'); spr.px(x, ey - 1, 'F')
        spr.rect(15, my + 1, 2, 1, 'K')
    elif expr == 'concerned':
        spr.px(lx - 1, ey - 1, brow); spr.px(lx, ey - 2, brow)
        spr.px(rx + 1, ey - 1, brow); spr.px(rx, ey - 2, brow)
    elif expr == 'angry':
        spr.px(lx - 1, ey - 2, brow); spr.px(lx, ey - 1, brow); spr.px(lx + 1, ey - 1, brow)
        spr.px(rx + 1, ey - 2, brow); spr.px(rx, ey - 1, brow); spr.px(rx - 1, ey - 1, brow)
        spr.hline(14, 17, my + 1, 'K')
    elif expr == 'thinking':
        spr.rect(lx, ey + 1, 1, 1, '.') if False else None
        spr.px(lx, ey + 1, spr.g[ey + 2, lx]); spr.px(rx, ey + 1, spr.g[ey + 2, rx])  # half-lidded
        spr.px(rx, ey - 2, brow); spr.px(rx + 1, ey - 2, brow)
        spr.rows(22, 33, ['.ss', 'sSs', 'sS.']) if False else None
    elif expr == 'determined':
        spr.hline(lx - 1, lx + 1, ey - 1, brow); spr.hline(rx - 1, rx + 1, ey - 1, brow)
        spr.px(lx + 1, ey, 'K') if key in ('fox', 'walter', 'clara', 'rowan') else None
    spr.outline('K')
    # crop bust, place on panel
    c = Canvas(32, 32)
    bg, hi = BG[key]
    c.rect(0, 0, 32, 32, bg)
    for y in range(0, 32, 4):                       # subtle wallpaper stripes
        c.hline(0, 31, y, hi) if y % 8 == 0 else None
    c.rect(0, 26, 32, 6, bg)
    oy = CROP_Y.get(key, 2)
    for y in range(32):
        for x in range(32):
            v = spr.g[y + oy, x] if y + oy < 48 else '.'
            if v != '.':
                c.px(x, y, v)
    # frame border
    c.hline(0, 31, 0, 'K'); c.hline(0, 31, 31, 'K'); c.vline(0, 0, 31, 'K'); c.vline(31, 0, 31, 'K')
    c.hline(1, 30, 1, 'B'); c.vline(1, 1, 30, 'B'); c.hline(1, 30, 30, 'b'); c.vline(30, 1, 30, 'b')
    return c
