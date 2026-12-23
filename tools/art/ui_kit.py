"""CASE CLOSED game UI kit: pixel-art buttons (15 types x 6 states), icons (framed + bare), dialogue parts,
the detective notebook (10 variants + opening and page-turn animations), notebook accessories, brick frame.

Everything is drawn on palette keys, text-free, centres empty for runtime text, stepped corners for 9-slice.
Writes atlas_uikit.png with an embedded Figma manifest, plus PNGs in out/png/ui_*.
"""
import json
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace import PAL, KEYS  # noqa
from trace import to_lab  # noqa: E402
import build_assets as B  # noqa: E402

LAB = {k: to_lab(np.array([[int(PAL[k][i:i + 2], 16) for i in (0, 2, 4)]], float))[0] for k in KEYS}


def C(rgb):
    t = to_lab(np.array([rgb], float))[0]
    return min(KEYS, key=lambda k: ((LAB[k] - t) ** 2).sum())


# named colours snapped to the traced palette
K = C((24, 18, 22)); OUT = K
WAL_D, WAL, WAL_L = C((52, 32, 24)), C((86, 56, 40)), C((129, 86, 56))
BR_D, BR, BR_L, BR_HI = C((150, 112, 60)), C((205, 166, 98)), C((236, 200, 124)), C((255, 233, 170))
PAR, PAR_S, PAR_D = C((234, 221, 193)), C((205, 184, 145)), C((168, 140, 100))
BUR_D, BUR, BUR_L = C((72, 34, 40)), C((112, 52, 60)), C((155, 81, 87))
GR_D, GR, GR_L = C((40, 56, 46)), C((69, 92, 80)), C((108, 138, 106))
NV_D, NV, NV_L = C((30, 38, 60)), C((52, 70, 94)), C((78, 101, 133))
PU_D, PU, PU_L = C((58, 46, 70)), C((88, 72, 104)), C((124, 106, 140))
GY_D, GY, GY_L = C((72, 72, 78)), C((112, 112, 118)), C((150, 150, 156))
CREAM = C((247, 241, 227)); RED = C((196, 60, 50)); INK = C((40, 34, 44))
GREY_MAP = {}


def grey(k):
    if k not in GREY_MAP:
        L = LAB[k][0]
        GREY_MAP[k] = min((GY_D, GY, GY_L, C((40, 38, 44)), C((185, 182, 180))), key=lambda g: abs(LAB[g][0] - (L * 0.8 + 10)))
    return GREY_MAP[k]


class Cv:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [['.'] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c:
            self.g[y][x] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, c)

    def hl(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vl(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else '.'

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r:
                    self.px(x, y, c)

    def stamp(self, x, y, rows, cmap):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.':
                    self.px(x + i, y + j, cmap.get(ch, ch))

    def outline(self, c=OUT):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] == '.' and any(self.get(x + dx, y + dy) not in ('.',) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for x, y in add:
            self.g[y][x] = c
        return self

    def rows(self):
        return [''.join(r) for r in self.g]

    def mapc(self, f):
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != '.':
                    self.g[y][x] = f(self.g[y][x])


def frame(cv, x, y, w, h, edge, hi, lo, fill, step=2):
    """Stepped-corner bevelled panel."""
    for j in range(h):
        for i in range(w):
            cut = step - min(i, j, w - 1 - i, h - 1 - j)
            dx = min(i, w - 1 - i)
            dy = min(j, h - 1 - j)
            if dx + dy < step:
                continue
            cv.px(x + i, y + j, fill)
    # outline
    for j in range(h):
        for i in range(w):
            if cv.get(x + i, y + j) == '.':
                continue
            if any(cv.get(x + i + a, y + j + b) == '.' or not (0 <= i + a < w and 0 <= j + b < h)
                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.px(x + i, y + j, edge)
    # bevel ring
    for j in range(1, h - 1):
        for i in range(1, w - 1):
            if cv.get(x + i, y + j) in (edge, '.'):
                continue
            nb_edge = any(cv.get(x + i + a, y + j + b) == edge for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if nb_edge:
                cv.px(x + i, y + j, hi if (j < h / 2 and i < w - 2) or i < 2 else lo)


# ------------------------------------------------------------------ buttons
STYLES = {  # face, face_hi, face_lo, border, border_hi, border_lo
    'primary_walnut': (WAL, WAL_L, WAL_D, BR, BR_L, BR_D),
    'secondary_parchment': (PAR, CREAM, PAR_S, WAL_D, WAL, WAL_D),
    'destructive_burgundy': (BUR, BUR_L, BUR_D, BR, BR_L, BR_D),
    'confirm_green': (GR, GR_L, GR_D, BR, BR_L, BR_D),
    'secondary_midnight': (NV, NV_L, NV_D, BR, BR_L, BR_D),
}
STATES = ['default', 'hover', 'pressed', 'selected', 'disabled', 'locked']
PADLOCK = ['.ooo.', 'o...o', 'o...o', 'ppppp', 'pp.pp', 'pp.pp', 'ppppp']


def padlock(cv, x, y):
    cv.stamp(x, y, PADLOCK, {'o': BR_D, 'p': BR})


def button(shape, style, state):
    face, fhi, flo, bd, bhi, blo = STYLES[style]
    if state == 'hover':
        if shape in ('tab', 'ribbon'):
            bd, bhi = bhi, BR_HI
        else:
            face, fhi, bd, bhi = fhi, CREAM if style == 'secondary_parchment' else fhi, bhi, BR_HI
    W_, H_ = {'std': (64, 20), 'square': (20, 20), 'circle': (20, 20), 'wide': (96, 20), 'choice': (88, 14),
              'premium': (100, 28), 'ghost': (64, 20), 'context': (40, 14), 'tab': (48, 18), 'ribbon': (68, 18),
              'locked': (64, 20)}[shape]
    pad = 2
    cv = Cv(W_ + pad * 2, H_ + pad * 2 + 1)
    ox, oy = pad, pad + (1 if state == 'pressed' else 0)
    if shape == 'circle':
        r = W_ / 2
        cv.disc(ox + r, oy + r, r, bd)
        cv.disc(ox + r, oy + r, r - 2, face)
        cv.disc(ox + r - 1, oy + r - 1, r - 4, fhi if state != 'pressed' else flo)
        cv.disc(ox + r, oy + r, r - 5, face)
    elif shape == 'tab':
        frame(cv, ox, oy, W_, H_ + 3, bd, bhi, blo, face, step=3)
        cv.rect(ox, oy + H_, W_, 4, '.')
        cv.hl(ox, ox + W_ - 1, oy + H_ - 1, blo)
    elif shape == 'ribbon':
        frame(cv, ox + 4, oy, W_ - 8, H_, bd, bhi, blo, face, step=1)
        for k in range(H_):                                     # notched swallow-tail ends
            d = abs(k - H_ // 2)
            for i in range(0, 5):
                if i >= 4 - (4 - d // 2):
                    cv.px(ox + i + (H_ // 2 - d) // 3, oy + k, face if 0 < k < H_ - 1 else bd)
                    cv.px(ox + W_ - 1 - i - (H_ // 2 - d) // 3, oy + k, face if 0 < k < H_ - 1 else bd)
        cv.outline(OUT)
    elif shape == 'ghost':
        frame(cv, ox, oy, W_, H_, bd, bhi, blo, '.', step=2)
        for j in range(oy + 2, oy + H_ - 2):
            for i in range(ox + 2, ox + W_ - 2):
                if cv.get(i, j) in (face, '.'):
                    cv.px(i, j, '.')
    elif shape == 'premium':
        frame(cv, ox, oy, W_, H_, OUT, bhi, blo, bd, step=3)
        frame(cv, ox + 3, oy + 3, W_ - 6, H_ - 6, blo, fhi, flo, face, step=2)
        for cx_, cy_ in ((ox + 2, oy + 2), (ox + W_ - 3, oy + 2), (ox + 2, oy + H_ - 3), (ox + W_ - 3, oy + H_ - 3)):
            cv.px(cx_, cy_, BR_HI)
        for cx_ in (ox + W_ // 2 - 6, ox + W_ // 2 + 5):     # filigree studs on top/bottom rails
            cv.px(cx_, oy + 1, BR_HI); cv.px(cx_, oy + H_ - 2, BR_HI)
        cv.hl(ox + W_ // 2 - 3, ox + W_ // 2 + 2, oy + 1, BR_L)
    else:
        step = 1 if shape in ('context', 'choice') else 2
        frame(cv, ox, oy, W_, H_, OUT, bhi, blo, bd, step=step)
        frame(cv, ox + 2, oy + 2, W_ - 4, H_ - 4, blo, fhi, flo, face, step=1)
    if state == 'pressed' and shape not in ('circle', 'ghost'):
        for i in range(cv.w):                                   # recessed: darker lower edge, no top sheen
            for j in range(cv.h):
                if cv.get(i, j) == fhi:
                    cv.px(i, j, flo)
    if state == 'selected':
        sel = Cv(cv.w, cv.h)
        sel.g = [r[:] for r in cv.g]
        for y in range(cv.h):
            for x in range(cv.w):
                if cv.get(x, y) == '.' and any(cv.get(x + a, y + b) not in ('.',) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    sel.g[y][x] = BR_HI
        cv = sel
    if state in ('disabled', 'locked'):
        cv.mapc(grey)
    if state == 'locked' or shape == 'locked':
        padlock(cv, ox + W_ - 10 if shape != 'square' and shape != 'circle' else ox + W_ // 2 - 2, oy + H_ // 2 - 3)
        if state != 'locked' and shape == 'locked':
            pass
    return cv


BUTTON_SET = [('primary_walnut', 'std'), ('secondary_parchment', 'std'), ('destructive_burgundy', 'std'),
              ('confirm_green', 'std'), ('secondary_midnight', 'std'), ('primary_walnut', 'square'),
              ('primary_walnut', 'circle'), ('primary_walnut', 'wide'), ('secondary_parchment', 'choice'),
              ('primary_walnut', 'premium'), ('primary_walnut', 'ghost'), ('primary_walnut', 'context'),
              ('primary_walnut', 'tab'), ('destructive_burgundy', 'ribbon'), ('primary_walnut', 'locked')]
BUTTON_NAMES = ['primary', 'secondary_parchment', 'destructive', 'confirm', 'secondary_midnight', 'icon_square',
                'icon_circle', 'menu_wide', 'dialogue_choice', 'case_select_premium', 'ghost_brass', 'context_small',
                'tab', 'ribbon', 'locked_padlock']

# ------------------------------------------------------------------ icons (14x14, '#' main, '=' mid, '-' dark, 'r' red)
ICONS = {
 'back': ['.....#........', '....##........', '...###........', '..############', '.#############', '..############', '...###........', '....##........', '.....#........'],
 'forward': ['........#.....', '........##....', '........###...', '############..', '#############.', '############..', '........###...', '........##....', '........#.....'],
 'updown': ['......#.......', '.....###......', '....#####.....', '...#######....', '......#.......', '......#.......', '......#.......', '...#######....', '....#####.....', '.....###......', '......#.......'],
 'close': ['##.........##.', '###.......###.', '.###.....###..', '..###...###...', '...###.###....', '....#####.....', '.....###......', '....#####.....', '...###.###....', '..###...###...', '.###.....###..', '###.......###.', '##.........##.'],
 'home': ['......##......', '.....####.....', '....######....', '...########...', '..##########..', '.############.', '..##======##..', '..##======##..', '..##==--==##..', '..##==--==##..', '..##==--==##..', '..##########..'],
 'pause': ['..####..####..'] * 11,
 'play': ['..#...........', '..###.........', '..#####.......', '..#######.....', '..#########...', '..##########..', '..#########...', '..#######.....', '..#####.......', '..###.........', '..#...........'],
 'settings': ['.....####.....', '..##.####.##..', '..##########..', '...###==###...', '.####====####.', '.###==--==###.', '.###==--==###.', '.####====####.', '...###==###...', '..##########..', '..##.####.##..', '.....####.....'],
 'magnifier': ['...#####......', '..##===##.....', '.##=====##....', '.#==---==#....', '.#=-----=#....', '.#==---==#....', '.##=====##....', '..##===###....', '...#####.##...', '.........###..', '..........###.', '...........##.'],
 'fingerprint': ['....######....', '..##......##..', '.#..######..#.', '#..##....##..#', '#.#..####..#.#', '#.#.#....#.#.#', '#.#.#.##.#.#.#', '#.#.#.##.#.#.#', '..#.#....#.#..', '..#..####..#..', '...##....##...', '.....####.....'],
 'eye': ['....######....', '..##======##..', '.#===####===#.', '#===##--##===#', '#==##----##==#', '#===##--##===#', '.#===####===#.', '..##======##..', '....######....'],
 'hand': ['.....#.#.#....', '....#=#=#=#...', '....#=#=#=#.#.', '....#=#=#=##=#', '.##.#=====#=#.', '#==##=======#.', '.#==========#.', '..#=========#.', '...#=======#..', '....#=====#...', '.....#####....'],
 'question': ['....######....', '...########...', '..###....###..', '.........###..', '........###...', '......###.....', '.....###......', '.....###......', '..............', '.....###......', '.....###......'],
 'exclaim': ['.....####.....', '.....####.....', '.....####.....', '.....####.....', '.....####.....', '......##......', '......##......', '..............', '.....####.....', '.....####.....'],
 'folder': ['.#####........', '#=====#.......', '#============#', '#############.', '#============#', '#============#', '#====----====#', '#============#', '#============#', '##############'],
 'notebook': ['.###########..', '#r=========#..', '#r===---===#..', '#r=========#..', '#r===---===#..', '#r=========#..', '#r=========#..', '#r===###===#..', '#r=========#..', '#r=========#..', '.###########..'],
 'quill': ['...........##.', '.........####.', '........###=#.', '.......###=#..', '......###=#...', '.....###=#....', '....###=#.....', '...###=#......', '...##=#.......', '...#=#........', '..#-#.........', '.#-...........'],
 'key': ['..####........', '.#====#.......', '#==--==#######', '#==--======###', '#==--==#..#.##', '.#====#.......', '..####........'],
 'padlock': ['....####......', '...##..##.....', '...#....#.....', '...#....#.....', '.##########...', '.#========#...', '.#===--===#...', '.#===--===#...', '.#========#...', '.##########...'],
 'unlocked': ['....####......', '...##..##.....', '...#....#.....', '........#.....', '.##########...', '.#========#...', '.#===--===#...', '.#===--===#...', '.#========#...', '.##########...'],
 'clock': ['....######....', '..##======##..', '.#====-=====#.', '#=====-======#', '#=====-======#', '#=====----===#', '#============#', '.#==========#.', '..##======##..', '....######....'],
 'map': ['#####.####.###', '#===##==##===#', '#=-==#=r=#===#', '#==-=#==r#==-#', '#===-#===#=-=#', '#====#r==#-==#', '#===##=r##===#', '#####.####.###'],
 'compass': ['....######....', '..##======##..', '.#=====r====#.', '#=====rrr====#', '#====rrrrr===#', '#=====###====#', '#=====###====#', '.#====###===#.', '..##===#===##.', '....######....'],
 'photo': ['##############', '#============#', '#=--===---==##', '#==---=-----=#', '#=-----------#', '#------------#', '#============#', '##############'],
 'document': ['.#######......', '.#=====##.....', '.#======##....', '.#=----===#...', '.#========#...', '.#=------=#...', '.#========#...', '.#=------=#...', '.#========#...', '.##########...'],
 'speech': ['.##########...', '#==========#..', '#=--------=#..', '#==========#..', '#=------===#..', '#==========#..', '.####==#####..', '.....#=#......', '.....##.......'],
 'sound': ['.....##.......', '....###...#...', '.######.#..#..', '.######..#.#..', '.######..#.#..', '.######.#..#..', '....###...#...', '.....##.......'],
 'mute': ['.....##.......', '....###.......', '.######.#...#.', '.######..#.#..', '.######...#...', '.######..#.#..', '....###.#...#.', '.....##.......'],
 'music': ['....#########.', '....#########.', '....#.......#.', '....#.......#.', '....#.......#.', '..###.....###.', '.####....####.', '.####....####.', '..##......##..'],
 'fullscreen': ['####....####..', '###......###..', '##........##..', '#..........#..', '..............', '#..........#..', '##........##..', '###......###..', '####....####..'],
 'save': ['###########...', '#=######==##..', '#=######==#=#.', '#=######====#.', '#===========#.', '#=########==#.', '#=#------#==#.', '#=########==#.', '#############.'],
 'load': ['.....##.......', '.....##.......', '.....##.......', '..########....', '...######.....', '....####......', '.....##.......', '#...........#.', '#############.'],
 'restart': ['....######....', '..##......##..', '.#..........#.', '#...........##', '#.........####', '#..........##.', '#.............', '.#..........#.', '..##......##..', '....######....'],
 'info': ['....######....', '..##======##..', '.#====##====#.', '#============#', '#====###====#.', '#=====##=====#', '#=====##=====#', '.#===####===#.', '..##======##..', '....######....'],
 'tick': ['...........##.', '..........###.', '.........###..', '........###...', '##.....###....', '###...###.....', '.###.###......', '..#####.......', '...###........'],
 'warning': ['......##......', '.....####.....', '.....#--#.....', '....##--##....', '....#=--=#....', '...##=--=##...', '...#==--==#...', '..##======##..', '..#===--===#..', '.##========##.', '.############.'],
}
ICON_COL = {'#': BR_L, '=': PAR, '-': WAL_D, 'r': RED}


def icon(name, color_main=None):
    cv = Cv(18, 18)
    rows = ICONS[name]
    h, w = len(rows), max(len(r) for r in rows)
    ox, oy = (18 - w) // 2, (18 - h) // 2
    cmap = dict(ICON_COL)
    if color_main:
        cmap['#'] = color_main
    cv.stamp(ox, oy, rows, cmap)
    return cv.outline(OUT)


def icon_button(name):
    cv = Cv(34, 34)
    frame(cv, 1, 1, 32, 32, OUT, BR_L, BR_D, BR, step=2)
    frame(cv, 3, 3, 28, 28, BR_D, WAL_L, WAL_D, WAL, step=1)
    ic = icon(name)
    for y in range(18):
        for x in range(18):
            c = ic.g[y][x]
            if c != '.':
                cv.px(8 + x, 8 + y, c)
    return cv


# ------------------------------------------------------------------ dialogue parts
def dialogue_parts():
    P = {}
    cv = Cv(164, 52)                                           # large dialogue panel
    frame(cv, 0, 0, 164, 52, OUT, WAL_L, WAL_D, WAL, step=3)
    frame(cv, 4, 4, 156, 44, WAL_D, CREAM, PAR_S, PAR, step=1)
    for cx_, cy_ in ((2, 2), (161, 2), (2, 49), (161, 49)):
        cv.disc(cx_ + .5, cy_ + .5, 2.2, BR); cv.px(cx_, cy_, BR_HI)
    P['ui_dialogue_panel'] = cv
    cv = Cv(70, 14); frame(cv, 0, 0, 70, 14, OUT, BUR_L, BUR_D, BUR, step=2)
    for x in (3, 66): cv.px(x, 6, BR_L); cv.px(x, 7, BR)
    P['ui_name_plaque'] = cv
    cv = Cv(44, 44); frame(cv, 0, 0, 44, 44, OUT, WAL_L, WAL_D, WAL, step=2); cv.rect(4, 4, 36, 36, '.')
    for cx_, cy_ in ((0, 0), (36, 0), (0, 36), (36, 36)):
        cv.rect(cx_, cy_, 8, 8, BR); cv.rect(cx_ + 1, cy_ + 1, 6, 6, BR_L); cv.px(cx_ + 3, cy_ + 3, BR_HI)
        cv.rect(cx_ + (4 if cx_ == 0 else 0), cy_ + (4 if cy_ == 0 else 0), 4, 4, '.') if False else None
    cv.outline(OUT); P['ui_portrait_frame'] = cv
    bars = {'ui_choice_bar': (PAR, CREAM, PAR_S, WAL_D), 'ui_choice_bar_highlight': (CREAM, CREAM, PAR, BR_D),
            'ui_choice_bar_disabled': (GY_L, GY_L, GY, GY_D), 'ui_choice_bar_confront': (BUR, BUR_L, BUR_D, BR_D),
            'ui_choice_bar_bluff': (PU, PU_L, PU_D, BR_D), 'ui_choice_bar_evidence': (GR, GR_L, GR_D, BR_D)}
    for n, (f, hi, lo, ed) in bars.items():
        cv = Cv(150, 14); frame(cv, 0, 0, 150, 14, OUT, hi, lo, f, step=1)
        cv.vl(1, 2, 11, ed); cv.vl(2, 2, 11, ed)
        if 'highlight' in n:
            cv.stamp(4, 4, ['#..', '##.', '###', '##.', '#..'], {'#': BUR})
        if 'evidence' in n:
            ic = icon('folder', BR_L)
            for y in range(18):
                for x in range(18):
                    if ic.g[y][x] != '.' and 2 <= y < 16:
                        cv.px(130 + x // 1 - 4, y - 2, ic.g[y][x]) if 0 <= y - 2 < 14 else None
        P[n] = cv
    cv = Cv(9, 7); cv.stamp(1, 1, ['#####', '.###.', '..#..'], {'#': BUR}); cv.outline(); P['ui_continue_arrow'] = cv
    cv = Cv(9, 7); cv.stamp(1, 2, ['#####', '.###.', '..#..'], {'#': BUR}); cv.outline(); P['ui_continue_arrow_f2'] = cv
    cv = Cv(40, 30); frame(cv, 0, 0, 40, 22, OUT, CREAM, PAR_S, PAR, step=3)
    cv.stamp(8, 21, ['####', '.###', '..##', '...#'], {'#': PAR}); cv.outline(); P['ui_speech_bubble'] = cv
    cv = Cv(40, 32); cv.disc(20, 11, 11, PAR); cv.disc(10, 12, 8, PAR); cv.disc(30, 12, 8, PAR); cv.disc(20, 7, 7, CREAM)
    cv.disc(9, 25, 3, PAR); cv.disc(5, 29, 2, PAR); cv.outline(); P['ui_thought_bubble'] = cv
    cv = Cv(14, 20); frame(cv, 0, 0, 14, 16, OUT, CREAM, PAR_S, PAR, step=2); cv.stamp(4, 3, ['.##.', '#..#', '..#.', '.#..', '....', '.#..'], {'#': BUR})
    cv.stamp(5, 15, ['###', '.#.'], {'#': PAR}); cv.outline(); P['ui_indicator_question'] = cv
    cv = Cv(14, 20); frame(cv, 0, 0, 14, 16, OUT, BR_HI, BR_D, BR_L, step=2); cv.stamp(6, 3, ['#', '#', '#', '#', '#', '.', '#'], {'#': WAL_D})
    cv.vl(7, 3, 7, WAL_D); cv.px(7, 9, WAL_D); cv.stamp(5, 15, ['###', '.#.'], {'#': BR_L}); cv.outline(); P['ui_indicator_exclaim'] = cv
    cv = Cv(16, 16); frame(cv, 0, 0, 16, 16, OUT, CREAM, PAR_S, PAR, step=2); cv.hl(2, 13, 13, PAR_D); cv.hl(2, 13, 14, WAL_D)
    P['ui_key_prompt'] = cv
    cv = Cv(80, 22); frame(cv, 0, 0, 80, 18, OUT, WAL_L, WAL_D, WAL_D, step=2); frame(cv, 2, 2, 76, 14, BR_D, WAL, WAL_D, WAL_D, step=1)
    cv.stamp(36, 17, ['#######', '.#####.', '..###..', '...#...'], {'#': WAL_D}); cv.outline(); P['ui_tooltip'] = cv
    cv = Cv(96, 7)
    cv.hl(6, 89, 3, BR_D); cv.hl(6, 89, 2, BR); cv.stamp(42, 0, ['..#..', '.###.', '#####', '.###.', '..#..'], {'#': BR_L})
    cv.stamp(0, 1, ['.##', '###', '.##'], {'#': BR}); cv.stamp(93, 1, ['##.', '###', '##.'], {'#': BR}); cv.outline(); P['ui_divider'] = cv
    corner = ['########', '#BBBBBB.', '#B##....', '#B#.....', '#B#.....', '#B......', '#.......', '#.......']
    for n, f in (('tl', lambda r: r), ('tr', lambda r: r[::-1]), ('bl', None), ('br', None)):
        rows = corner if n in ('tl', 'tr') else corner[::-1]
        rows = [r[::-1] for r in rows] if n in ('tr', 'br') else rows
        cv = Cv(10, 10); cv.stamp(1, 1, rows, {'#': BR, 'B': BR_L}); cv.outline(); P['ui_panel_corner_' + n] = cv
    cv = Cv(8, 64); frame(cv, 0, 0, 8, 64, OUT, WAL_D, WAL, WAL_D, step=1); P['ui_scroll_track'] = cv
    cv = Cv(8, 16); frame(cv, 0, 0, 8, 16, OUT, BR_HI, BR_D, BR, step=1); cv.hl(2, 5, 7, BR_D); cv.hl(2, 5, 9, BR_D); P['ui_scroll_handle'] = cv
    return P


# ------------------------------------------------------------------ notebook
NB_W, NB_H = 64, 84                                         # one cover / page size


def _leather(cv, x0, y0, w, h, base, lt, dk, seed=3):
    import random
    rnd = random.Random(seed)
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            r = rnd.random()
            cv.px(x, y, lt if r < 0.05 else dk if r < 0.13 else base)
    for k in range(w * h // 90):                              # short grain creases
        x, y = rnd.randrange(x0 + 2, x0 + w - 4), rnd.randrange(y0 + 2, y0 + h - 2)
        cv.hl(x, x + rnd.randrange(1, 3), y, dk)


def nb_cover(strap=True, back=False):
    cv = Cv(NB_W + 6, NB_H + 6)
    X0, Y0 = 2, 2
    _leather(cv, X0, Y0, NB_W, NB_H, BUR, BUR_L, BUR_D)
    for k in range(2):                                        # worn, darkened outer edge
        cv.hl(X0, X0 + NB_W - 1, Y0 + NB_H - 1 - k, BUR_D); cv.vl(X0 + NB_W - 1 - k, Y0, Y0 + NB_H - 1, BUR_D)
    cv.hl(X0 + 10, X0 + NB_W - 2, Y0, BUR_L); cv.vl(X0 + 10, Y0, Y0 + NB_H - 2, BUR_L)
    for (x, y) in ((X0 + NB_W - 2, Y0 + 20), (X0 + NB_W - 2, Y0 + 21), (X0 + 30, Y0 + NB_H - 1), (X0 + 31, Y0 + NB_H - 1)):
        cv.px(x, y, PAR_S)                                    # scuffs showing through
    # spine with raised bands
    _leather(cv, X0, Y0, 10, NB_H, WAL, WAL_L, WAL_D, seed=5)
    cv.vl(X0 + 9, Y0, Y0 + NB_H - 1, WAL_D)
    for y in range(Y0 + 6, Y0 + NB_H - 4, 14):
        cv.hl(X0, X0 + 8, y, WAL_L); cv.hl(X0, X0 + 8, y + 1, WAL); cv.hl(X0, X0 + 8, y + 2, WAL_D)
        cv.hl(X0 + 1, X0 + 7, y - 2, BR_D); cv.hl(X0 + 1, X0 + 7, y + 4, BR_D)
    # gilt-tooled border, dotted
    bx0, by0_, bx1, by1_ = X0 + 15, Y0 + 5, X0 + NB_W - 6, Y0 + NB_H - 6
    for x in range(bx0, bx1 + 1):
        cv.px(x, by0_, BR_D if x % 2 else BR); cv.px(x, by1_, BR_D if x % 2 else BR)
    for y in range(by0_, by1_ + 1):
        cv.px(bx0, y, BR_D if y % 2 else BR); cv.px(bx1, y, BR_D if y % 2 else BR)
    for cx_, cy_, sx, sy in ((bx0, by0_, 1, 1), (bx1, by0_, -1, 1), (bx0, by1_, 1, -1), (bx1, by1_, -1, -1)):
        for k in range(1, 5):                                 # corner flourishes
            cv.px(cx_ + sx * k, cy_ + sy * 2, BR); cv.px(cx_ + sx * 2, cy_ + sy * k, BR)
        cv.px(cx_ + sx * 3, cy_ + sy * 3, BR_L)
    if not back:                                              # gilt crest: magnifier in a laurel cartouche
        cx_, cy_ = X0 + 38, Y0 + 36
        for t in range(0, 360, 6):
            a = math.radians(t)
            cv.px(int(cx_ + 12 * math.cos(a)), int(cy_ + 15 * math.sin(a)), BR_D)
        for k in range(-10, 11, 2):                           # laurel leaves
            yy = cy_ + k
            dx = int(9 - abs(k) * 0.4)
            cv.px(cx_ - dx - 1, yy, BR); cv.px(cx_ - dx, yy - 1, BR_L)
            cv.px(cx_ + dx + 1, yy, BR); cv.px(cx_ + dx, yy - 1, BR_L)
        for t in range(0, 360, 10):
            a = math.radians(t)
            cv.px(int(cx_ - 1 + 4.5 * math.cos(a)), int(cy_ - 2 + 4.5 * math.sin(a)), BR)
        cv.disc(cx_ - 1, cy_ - 2, 3.2, BUR_D); cv.px(cx_ - 3, cy_ - 4, BR_HI)
        for k in range(5):
            cv.px(cx_ + 2 + k, cy_ + 1 + k, BR_L); cv.px(cx_ + 3 + k, cy_ + 1 + k, BR_D)
        cv.hl(cx_ - 8, cx_ + 8, cy_ + 20, BR_D); cv.hl(cx_ - 5, cx_ + 5, cy_ + 22, BR_D)
    # brass corner protectors, three-tone with rivet
    for cx_, cy_, fx, fy in ((X0 + NB_W - 8, Y0, 1, 0), (X0 + NB_W - 8, Y0 + NB_H - 8, 1, 1)):
        rows = ['########', '.#######', '..######', '...#####', '....####', '.....###', '......##', '.......#']
        if fy:
            rows = rows[::-1]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == '#':
                    edge = (j == 0 and not fy) or (j == 7 and fy) or i == 7
                    cv.px(cx_ + i, cy_ + j, BR_L if edge else BR if (i + j) % 3 else BR_D)
        cv.px(cx_ + 5, cy_ + (2 if not fy else 5), BR_HI)
    # page block peeking at fore-edge and tail
    cv.vl(X0 + NB_W, Y0 + 2, Y0 + NB_H - 1, PAR); cv.vl(X0 + NB_W + 1, Y0 + 3, Y0 + NB_H, PAR_S)
    cv.hl(X0 + 11, X0 + NB_W, Y0 + NB_H, PAR_S)
    if strap:
        cv.rect(X0 + NB_W - 10, Y0 + 38, 14, 8, WAL); cv.hl(X0 + NB_W - 10, X0 + NB_W + 3, Y0 + 38, WAL_L)
        cv.hl(X0 + NB_W - 10, X0 + NB_W + 3, Y0 + 45, WAL_D)
        for x in range(X0 + NB_W - 9, X0 + NB_W + 3, 2):
            cv.px(x, Y0 + 40, WAL_L); cv.px(x, Y0 + 43, WAL_L)   # stitching
        cv.rect(X0 + NB_W - 6, Y0 + 37, 5, 10, BR); cv.rect(X0 + NB_W - 5, Y0 + 39, 3, 6, WAL_D); cv.px(X0 + NB_W - 6, Y0 + 37, BR_HI)
    else:
        cv.rect(X0 + NB_W + 1, Y0 + 39, 3, 6, WAL); cv.vl(X0 + NB_W + 3, Y0 + 39, Y0 + 44, WAL_D)
    cv.stamp(X0 + 28, Y0 + NB_H, ['rR', 'rR', 'rR', 'r.'], {'r': BUR_L, 'R': BUR_D})   # ribbon tail
    if back:
        cv.g = [r[::-1] for r in cv.g]
    return cv.outline(OUT)


def nb_three_quarter():
    base = nb_cover()
    cv = Cv(NB_W + 18, NB_H + 14)
    for y in range(base.h):                                  # shear to suggest 3/4 view
        off = int((base.h - y) * 0.15)
        for x in range(base.w):
            c = base.g[y][x]
            if c != '.' and c != OUT:
                cv.px(x + off, y, c)
    for y in range(8, NB_H + 6):                             # page block thickness
        for k in range(1, 6):
            cv.px(NB_W + 3 + int((base.h - y) * 0.15) - 1 + k, y + k, PAR if k % 2 else PAR_S)
    for x in range(4, NB_W + 4):
        for k in range(1, 6):
            cv.px(x + k, NB_H + 2 + k, PAR if k % 2 else PAR_S)
    return cv.outline(OUT)


def nb_open(left_stack=4, right_stack=4, w=NB_W, h=NB_H, blank=True):
    import random
    rnd = random.Random(11)
    W2 = w * 2 + 12
    cv = Cv(W2, h + 10)
    _leather(cv, 0, 2, W2, h + 6, BUR, BUR_L, BUR_D, seed=9)         # cover boards behind pages
    for k in range(2):
        cv.hl(0, W2 - 1, h + 7 - k, BUR_D)
    _leather(cv, w + 2, 0, 8, h + 10, WAL, WAL_L, WAL_D, seed=4)      # spine
    cv.vl(w + 5, 0, h + 9, WAL_D)
    for side, stack in ((0, left_stack), (1, right_stack)):
        x0 = 3 if side == 0 else w + 9
        for k in range(stack, 0, -1):                                 # page edges: alternating leaves + gilt
            ox_ = -k if side == 0 else k
            cv.rect(x0 + ox_, 3 + k // 2, w, h, PAR_S if k % 2 else PAR)
            if k == stack:
                for y in range(3 + k // 2, 3 + k // 2 + h):
                    cv.px(x0 + ox_ + (0 if side == 0 else w - 1), y, BR_D)
        cv.rect(x0, 3, w, h, PAR)
        for y in range(3, 3 + h):                                     # aged margins + gutter shadow
            for x in range(x0, x0 + w):
                outer = (x - x0) if side == 0 else (x0 + w - 1 - x)
                inner = (x0 + w - 1 - x) if side == 0 else (x - x0)
                edge_y = min(y - 3, 3 + h - 1 - y)
                if inner < 2:
                    cv.px(x, y, PAR_D if inner == 0 else PAR_S)
                elif outer < 2 or edge_y < 2:
                    cv.px(x, y, PAR_S if (x + y) % 2 == 0 else PAR)
        for _ in range(10):                                           # faint foxing, kept to margins
            fx = rnd.choice((rnd.randrange(x0 + 2, x0 + 7), rnd.randrange(x0 + w - 7, x0 + w - 2)))
            fy = rnd.randrange(5, h)
            cv.px(fx, fy, PAR_S)
    for cx_, cy_ in ((0, 0), (W2 - 6, 0), (0, h + 4), (W2 - 6, h + 4)):  # brass corners
        cv.rect(cx_, cy_, 6, 6, BR); cv.rect(cx_ + 1, cy_ + 1, 4, 4, BR_L); cv.px(cx_ + 2, cy_ + 2, BR_HI)
        cv.px(cx_ + 5, cy_ + 5, BR_D)
    cv.rect(w + 4, h + 3, 3, 11, BUR_L); cv.vl(w + 6, h + 3, h + 13, BUR_D); cv.px(w + 5, h + 13, '.')   # bookmark
    return cv.outline(OUT)


def nb_partial():
    cv = Cv(NB_W * 2 + 14, NB_H + 12)
    open_ = nb_open(2, 8)
    for y in range(open_.h):
        for x in range(NB_W + 8, open_.w):
            if open_.g[y][x] != '.':
                cv.px(x, y + 1, open_.g[y][x])
    cover = nb_cover()
    for y in range(cover.h):                                 # cover lifted, foreshortened to ~60%
        for x in range(cover.w):
            sx = int(x * 0.6)
            c = cover.g[y][x]
            if c != '.':
                cv.px(NB_W + 8 - sx - 2, y - int(sx * 0.12), c)
    return cv


def nb_anim_frame(theta, strap=True, page_turn=None):
    """Fixed 140x100 canvas, spine pivot at x=70. theta: cover angle 0..180. page_turn: page angle 0..180."""
    W_, H_ = 2 * NB_W + 14, NB_H + 16
    cv = Cv(W_, H_)
    sp = NB_W + 6
    if theta > 0:
        op = nb_open(4, 4)
        for y in range(op.h):
            for x in range(op.w):
                c = op.g[y][x]
                if c != '.' and (x >= sp or theta >= 180):
                    cv.px(x, y + 2, c)
                elif c != '.' and theta > 90 and x < sp:
                    frac = (theta - 90) / 90
                    if x >= sp - int(frac * (NB_W + 6)):
                        cv.px(x, y + 2, c)
    cover = nb_cover(strap=strap)
    ang = math.radians(theta)
    proj = math.cos(ang)
    lift = math.sin(ang)
    for y in range(cover.h):
        for x in range(cover.w):
            c = cover.g[y][x]
            if c == '.':
                continue
            if theta == 0:
                cv.px(sp - 2 + x - 8, y + 2, c)
                continue
            if theta >= 180:
                continue
            px_ = sp + int((x - 8) * proj)
            py_ = y + 2 - int(lift * (x - 8) * 0.10)
            if proj < 0:                                     # we now see the inside of the cover: lining
                c = {BUR: WAL_D, BUR_L: WAL, BUR_D: WAL_D}.get(c, c)
                if 13 <= x <= NB_W - 3 and 7 <= y <= NB_H - 3:
                    c = PAR_S
            cv.px(px_, py_, c)
            if abs(proj) < 0.25:
                cv.px(px_ + (1 if proj >= 0 else -1), py_, c)
    if page_turn is not None:
        a = math.radians(page_turn)
        pj = math.cos(a)
        for y in range(5, 5 + NB_H):
            curl = int(math.sin(a) * 4 * math.sin((y - 5) / NB_H * math.pi))
            span = int(NB_W * pj)
            x0, x1 = (sp + 3, sp + 3 + span) if span >= 0 else (sp - 3 + span, sp - 3)
            for x in range(min(x0, x1), max(x0, x1)):
                edge = (x >= max(x0, x1) - 3) if span >= 0 else (x <= min(x0, x1) + 2)
                cv.px(x + (curl if span >= 0 else -curl), y - int(abs(math.sin(a)) * 3), PAR_S if edge else PAR)
            if span >= 0:
                cv.px(x1 + curl, y - int(abs(math.sin(a)) * 3), PAR_D)
            else:
                cv.px(x0 - curl, y - int(abs(math.sin(a)) * 3), PAR_D)
    return cv.outline(OUT)


# ------------------------------------------------------------------ accessories
def accessories():
    A = {}

    def one(name, w, h, rows, cmap, ol=True):
        cv = Cv(w, h); cv.stamp(1, 1, rows, cmap)
        A[name] = cv.outline(OUT) if ol else cv
    for n, c in (('burgundy', BUR), ('green', GR), ('navy', NV)):
        one('acc_bookmark_' + n, 7, 26, ['#####'] * 20 + ['##.##', '#...#'], {'#': c})
    one('acc_paperclip', 8, 20, ['.##.', '#..#', '#..#', '#.##', '#.##', '#.##', '#.##', '#.##', '#..#', '#..#', '#..#', '.##.'], {'#': BR_L})
    one('acc_pencil', 40, 7, ['-wwwwwwwwwwwwwwwwwwwwwwwwwwwwwww####pp', '--wwwwwwwwwwwwwwwwwwwwwwwwwwwwww####pp', '-wwwwwwwwwwwwwwwwwwwwwwwwwwwwwww####pp'],
        {'-': INK, 'w': C((222, 170, 80)), '#': BR, 'p': C((220, 140, 150))})
    one('acc_fountain_pen', 40, 7, ['-=bbbbbbbbbbbbbbbbbbb####kkkkkkkkkkkk', '-==bbbbbbbbbbbbbbbbbb####kkkkkkkkkkkk', '-=bbbbbbbbbbbbbbbbbbb####kkkkkkkkkkkk'],
        {'-': INK, '=': BR_L, 'b': BUR, '#': BR, 'k': INK})
    A['acc_quill'] = icon('quill', CREAM)
    one('acc_ink_bottle', 14, 16, ['..####..', '..####..', '.######.', '########', '#kkkkkk#', '#kkkkkk#', '#kkkkkk#', '########'], {'#': GY_L, 'k': INK})
    A['acc_magnifier'] = icon('magnifier', BR_L)
    one('acc_folded_corner', 26, 26, ['####################..', '####################..', '#################.....', '##################.....'[0:22]] +
        ['##################ss..'] * 0 + ['######################'] * 18, {'#': PAR, 's': PAR_S})
    one('acc_torn_corner', 22, 22, ['############', '###########.', '##########..', '#########.#.', '########....', '#######.#...', '######......', '#####.#.....', '####........', '###.........', '##..........', '#...........'], {'#': PAR})
    one('acc_underline', 52, 6, ['...####.......######.......####.......#####.......', '###....#######......#######....#######.....######'], {'#': INK})
    one('acc_annotation_box', 44, 24, ['#' * 42] + ['#' + '.' * 40 + '#'] * 20 + ['#' * 42], {'#': INK})
    cv = Cv(30, 24)
    for t in range(0, 360, 4):
        x = 15 + 13 * math.cos(math.radians(t)); y = 12 + 10 * math.sin(math.radians(t)) - (1 if 200 < t < 260 else 0)
        cv.px(int(x), int(y), RED)
    A['acc_red_circle'] = cv
    one('acc_arrow', 24, 12, ['................#...', '.................#..', '###################.', '.................#..', '................#...'], {'#': RED}, ol=False)
    one('acc_paper_divider', 66, 10, ['#' * 62, '#' + '=' * 60 + '#', '#' * 62], {'#': PAR_S, '=': PAR})
    one('acc_leather_divider', 66, 10, ['#' * 62, '#' + '=' * 60 + '#', '#' * 62], {'#': WAL_D, '=': WAL})
    def tab(name, face, hi, icon_name=None):
        cv = Cv(28, 20); frame(cv, 0, 0, 28, 22, OUT, hi, face, face, step=3); cv.rect(0, 18, 28, 4, '.')
        if icon_name:
            ic = icon(icon_name, BR_L)
            for y in range(18):
                for x in range(18):
                    if ic.g[y][x] != '.' and y < 17:
                        cv.px(5 + x, y, ic.g[y][x])
        A[name] = cv
    tab('acc_index_tab_blank', PAR, CREAM)
    tab('acc_index_tab_selected', BR_L, BR_HI)
    tab('acc_index_tab_unselected', PAR_S, PAR)
    tab('acc_tab_evidence', BUR, BUR_L, 'document')
    sil = {'suspect': ['....####......', '...######.....', '...######.....', '....####......', '..########....', '.##########...', '.##########...', '.##########...']}
    ICONS['silhouette'] = sil['suspect']
    tab('acc_tab_suspects', NV, NV_L, 'silhouette')
    tab('acc_tab_timeline', GR, GR_L, 'clock')
    tab('acc_tab_locations', WAL, WAL_L, 'map')
    tab('acc_tab_notes', PU, PU_L, 'quill')
    cv = Cv(30, 30); frame(cv, 0, 2, 28, 26, OUT, CREAM, PAR_S, CREAM, step=1); cv.rect(4, 6, 20, 14, GY_D)
    cv.rect(4, 15, 20, 5, GY); cv.stamp(9, 8, ['..#..', '.###.', '#####'], {'#': GY_L}); cv.disc(14, 3, 2.2, RED); A['acc_pinned_photo'] = cv
    cv = Cv(60, 20)
    for x in range(60):
        cv.px(x, int(10 + 6 * math.sin(x / 9)), RED)
    A['acc_red_string'] = cv
    one('acc_brass_pin', 9, 10, ['.###.', '#####', '#=###', '.###.', '..#..', '..#..'], {'#': BR, '=': BR_HI})
    return A


# ------------------------------------------------------------------ brick scene frame
def brick_pieces():
    P = {}
    MORT, BRK, BRK_L, BRK_D = C((48, 40, 44)), C((112, 100, 92)), C((150, 136, 120)), C((80, 70, 66))

    def bricks(cv, w, h, off=0):
        cv.rect(0, 0, w, h, MORT)
        for row, y in enumerate(range(0, h, 5)):
            sh = (row % 2) * 5 + off
            for x in range(-10 + sh, w, 10):
                cv.rect(max(0, x), y, min(9, w - max(0, x)) - (0 if x >= 0 else -x), 4, BRK)
                cv.hl(max(0, x), min(w - 1, x + 8), y, BRK_L)
                cv.hl(max(0, x), min(w - 1, x + 8), y + 3, BRK_D)
    cv = Cv(40, 16); bricks(cv, 40, 16); cv.hl(0, 39, 15, OUT); P['frame_brick_top'] = cv
    cv = Cv(40, 16); bricks(cv, 40, 16, 5); cv.hl(0, 39, 0, OUT); P['frame_brick_bottom'] = cv
    cv = Cv(16, 40); bricks(cv, 16, 40); cv.vl(15, 0, 39, OUT); P['frame_brick_left'] = cv
    cv = Cv(16, 40); bricks(cv, 16, 40, 5); cv.vl(0, 0, 39, OUT); P['frame_brick_right'] = cv
    cv = Cv(16, 16); bricks(cv, 16, 16)
    cv.rect(3, 3, 10, 10, C((170, 160, 150))); cv.rect(4, 4, 8, 8, BRK_L); cv.rect(5, 5, 6, 6, BRK); cv.px(5, 5, CREAM)
    P['frame_brick_corner'] = cv
    return P


def main():
    S = 4
    a = B.Atlas('uikit', width=1024)
    secs = []
    Y = 14200
    # buttons
    s = {'name': 'UI kit — Buttons (default / hover / pressed / selected / disabled / locked)', 'x': 0, 'y': Y, 'w': 0, 'h': 0, 'items': []}
    yy = 64
    for (style, shape), nm in zip(BUTTON_SET, BUTTON_NAMES):
        xx = 64
        for st in STATES:
            cv = button(shape, style, st)
            name = f'btn_{nm}_{st}'
            r = cv.rows(); ax, ay = a.add(name, r)
            s['items'].append([name, 'u', ax, ay, cv.w, cv.h, S, xx, yy]); B.save_png('ui_' + name, r)
            xx += (cv.w + 10) * S
        s['w'] = max(s['w'], xx + 64); yy += (34) * S
    s['h'] = yy + 64; secs.append(s)
    # icons
    s2 = {'name': 'UI kit — Icon buttons (framed) + bare icons', 'x': s['w'] + 400, 'y': Y, 'w': 0, 'h': 0, 'items': []}
    names = list(ICONS)
    for i, n in enumerate(names):
        cv = icon_button(n); r = cv.rows(); ax, ay = a.add('icbtn_' + n, r)
        s2['items'].append(['icbtn_' + n, 'u', ax, ay, cv.w, cv.h, S, 64 + (i % 10) * 40 * S, 64 + (i // 10) * 40 * S]); B.save_png('ui_icbtn_' + n, r)
    base = 64 + ((len(names) + 9) // 10) * 40 * S + 80
    for i, n in enumerate(names):
        cv = icon(n); r = cv.rows(); ax, ay = a.add('icon_' + n, r)
        s2['items'].append(['icon_' + n, 'u', ax, ay, cv.w, cv.h, S, 64 + (i % 10) * 40 * S, base + (i // 10) * 26 * S]); B.save_png('ui_icon_' + n, r)
    s2['w'] = 64 * 2 + 10 * 40 * S; s2['h'] = base + 4 * 26 * S + 64; secs.append(s2)
    # dialogue
    s3 = {'name': 'UI kit — Dialogue components', 'x': 0, 'y': Y + s['h'] + 300, 'w': 0, 'h': 0, 'items': []}
    xx, yy, rowh = 64, 64, 0
    for n, cv in dialogue_parts().items():
        if xx + cv.w * S > 3400:
            xx, yy, rowh = 64, yy + rowh + 48, 0
        r = cv.rows(); ax, ay = a.add(n, r)
        s3['items'].append([n, 'u', ax, ay, cv.w, cv.h, S, xx, yy]); B.save_png(n, r)
        xx += cv.w * S + 48; rowh = max(rowh, cv.h * S)
    s3['w'] = 3500; s3['h'] = yy + rowh + 64; secs.append(s3)
    # notebook
    s4 = {'name': 'UI kit — Detective notebook (variants)', 'x': 3800, 'y': Y + s['h'] + 300, 'w': 0, 'h': 0, 'items': []}
    nb = {'nb_closed_top': nb_cover(), 'nb_closed_three_quarter': nb_three_quarter(), 'nb_closed_strap_open': nb_cover(strap=False),
          'nb_partially_open': nb_partial(), 'nb_open_blank': nb_open(4, 4), 'nb_open_beginning': nb_open(1, 9),
          'nb_open_middle': nb_open(5, 5), 'nb_open_end': nb_open(9, 1), 'nb_back_cover': nb_cover(back=True)}
    ic = Cv(18, 18); ic.rect(3, 2, 11, 14, BUR); ic.rect(3, 2, 2, 14, WAL); ic.rect(12, 8, 3, 3, BR); ic.px(9, 6, BUR_L); ic.px(9, 7, BUR_L)
    ic.px(13, 2, BR); ic.px(13, 15, BR); nb['nb_inventory_icon'] = ic.outline(OUT)
    xx, yy, rowh = 64, 64, 0
    for n, cv in nb.items():
        if xx + cv.w * S > 3600:
            xx, yy, rowh = 64, yy + rowh + 64, 0
        r = cv.rows(); ax, ay = a.add(n, r)
        s4['items'].append([n, 'u', ax, ay, cv.w, cv.h, S, xx, yy]); B.save_png('ui_' + n, r)
        xx += cv.w * S + 64; rowh = max(rowh, cv.h * S)
    s4['w'] = 3700; s4['h'] = yy + rowh + 64; secs.append(s4)
    # animations 4x2 each
    for title, frames, nm in (('UI kit — Notebook opening animation (8 frames, fixed pivot)',
                               [nb_anim_frame(0), nb_anim_frame(0, strap=False), nb_anim_frame(25, False), nb_anim_frame(45, False),
                                nb_anim_frame(90, False), nb_anim_frame(125, False), nb_anim_frame(160, False), nb_anim_frame(180, False)], 'nb_open_anim'),
                              ('UI kit — Page-turn animation (8 frames)',
                               [nb_anim_frame(180, False, t) for t in (6, 25, 50, 80, 100, 130, 155, 178)], 'nb_page_turn')):
        cw_, ch_ = frames[0].w * S + 48, frames[0].h * S + 48
        s5 = {'name': title, 'x': 0 if 'opening' in title else 4 * cw_ + 300, 'y': Y + s['h'] + 300 + max(s3['h'], s4['h']) + 300,
              'w': 4 * cw_ + 128, 'h': 2 * ch_ + 128, 'items': []}
        for i, cv in enumerate(frames):
            r = cv.rows(); n = f'{nm}_{i:02d}'; ax, ay = a.add(n, r)
            s5['items'].append([n, 'u', ax, ay, cv.w, cv.h, S, 64 + (i % 4) * cw_, 64 + (i // 4) * ch_]); B.save_png('ui_' + n, r)
        secs.append(s5)
    ybase = secs[-1]['y'] + secs[-1]['h'] + 300
    # accessories + bricks
    s6 = {'name': 'UI kit — Notebook accessories', 'x': 0, 'y': ybase, 'w': 3600, 'h': 0, 'items': []}
    xx, yy, rowh = 64, 64, 0
    for n, cv in {**accessories(), **brick_pieces()}.items():
        if xx + cv.w * S > 3500:
            xx, yy, rowh = 64, yy + rowh + 48, 0
        r = cv.rows(); ax, ay = a.add(n, r)
        s6['items'].append([n, 'u', ax, ay, cv.w, cv.h, S, xx, yy]); B.save_png('ui_' + n, r)
        xx += cv.w * S + 48; rowh = max(rowh, cv.h * S)
    s6['h'] = yy + rowh + 64; secs.append(s6)
    p = a.write({'page': '03 Rooms & UI', 'sections': secs})
    print(p, sum(len(x['items']) for x in secs))


if __name__ == '__main__':
    main()
