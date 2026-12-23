"""Tiles (32x32 floors, 32x64 walls), props and 32x32 evidence icons."""
from pix import Canvas

ASSETS = {}   # name -> (category, fn)


def asset(cat, name=None):
    def deco(fn):
        ASSETS[name or fn.__name__] = (cat, fn)
        return fn
    return deco


# ------------------------------------------------------------------ floors
@asset('tiles')
def tile_floor_wood():
    c = Canvas(32, 32)
    c.rect(0, 0, 32, 32, 'w')
    for i, y in enumerate(range(0, 32, 8)):
        c.hline(0, 31, y + 7, 'W')
        c.hline(0, 31, y, 'v')
        off = 0 if i % 2 == 0 else 12
        for x in ((off + 6) % 32, (off + 22) % 32):
            c.vline(x, y, y + 6, 'W')
        c.hline((off + 10) % 32, (off + 14) % 32, y + 3, 'U')
    return c


@asset('tiles')
def tile_floor_stone():
    c = Canvas(32, 32)
    c.rect(0, 0, 32, 32, 'S')
    for (x, y, w, h) in [(0, 0, 16, 16), (16, 0, 16, 16), (0, 16, 16, 16), (16, 16, 16, 16)]:
        c.hline(x, x + w - 1, y + h - 1, 's'); c.vline(x + w - 1, y, y + h - 1, 's')
        c.hline(x, x + w - 2, y, 't'); c.vline(x, y, y + h - 2, 't')
    for (x, y) in [(5, 6), (22, 3), (9, 24), (26, 20), (19, 27)]:
        c.px(x, y, 's')
    return c


@asset('tiles')
def tile_floor_checker():
    c = Canvas(32, 32)
    for y in range(0, 32, 8):
        for x in range(0, 32, 8):
            dark = ((x + y) // 8) % 2
            c.rect(x, y, 8, 8, 'k' if dark else 'P')
            c.hline(x, x + 7, y + 7, 'K' if dark else 'p')
    return c


@asset('tiles')
def tile_floor_carpet():
    c = Canvas(32, 32)
    c.rect(0, 0, 32, 32, 'R')
    for y in range(4, 32, 8):
        for x in range(4, 32, 8):
            o = 4 if (y // 8) % 2 else 0
            xx = (x + o) % 32
            c.px(xx, y, 'r'); c.px(xx - 1, y, 'k'); c.px(xx + 1, y, 'k'); c.px(xx, y - 1, 'r'); c.px(xx, y + 1, 'k')
    return c


@asset('tiles')
def tile_floor_concrete():
    c = Canvas(32, 32)
    c.rect(0, 0, 32, 32, 's')
    c.hline(0, 31, 15, 'k'); c.hline(0, 31, 31, 'k'); c.vline(15, 0, 31, 'k'); c.vline(31, 0, 31, 'k')
    c.hline(0, 14, 0, 'S'); c.hline(16, 30, 0, 'S'); c.hline(0, 14, 16, 'S'); c.hline(16, 30, 16, 'S')
    for (x, y) in [(4, 8), (21, 5), (10, 22), (27, 26)]:
        c.px(x, y, 'S')
    return c


# ------------------------------------------------------------------- walls
def _wall_base(c, body):
    c.rect(0, 0, 32, 4, 'K'); c.hline(0, 31, 3, 'k')
    c.rect(0, 56, 32, 8, 'W'); c.hline(0, 31, 56, 'v'); c.hline(0, 31, 63, 'K')


@asset('tiles')
def tile_wall_wood():
    c = Canvas(32, 64)
    c.rect(0, 0, 32, 64, 'W')
    for x in (1, 17):
        c.rect(x + 1, 8, 12, 20, 'w'); c.hline(x + 1, x + 12, 8, 'k'); c.vline(x + 1, 8, 27, 'k')
        c.rect(x + 1, 32, 12, 20, 'w'); c.hline(x + 1, x + 12, 32, 'k'); c.vline(x + 1, 32, 51, 'k')
        c.hline(x + 2, x + 12, 27, 'v'); c.hline(x + 2, x + 12, 51, 'v')
    _wall_base(c, 'W')
    return c


@asset('tiles')
def tile_wall_stone():
    c = Canvas(32, 64)
    c.rect(0, 0, 32, 64, 'S')
    for i, y in enumerate(range(4, 56, 8)):
        c.hline(0, 31, y + 7, 's')
        off = 0 if i % 2 == 0 else 8
        for x in (off, off + 16):
            c.vline(x % 32, y, y + 6, 's')
        c.hline(0, 31, y, 't')
    _wall_base(c, 'S')
    return c


@asset('tiles')
def tile_wall_green():
    c = Canvas(32, 64)
    c.rect(0, 0, 32, 64, 'G')
    for y in range(8, 36, 8):
        for x in range(4, 32, 8):
            xx = x + (4 if (y // 8) % 2 else 0)
            c.px(xx % 32, y, 'g'); c.px((xx - 1) % 32, y + 1, 'g'); c.px((xx + 1) % 32, y + 1, 'g'); c.px(xx % 32, y + 2, 'g')
    c.rect(0, 38, 32, 18, 'W'); c.hline(0, 31, 38, 'v'); c.hline(0, 31, 39, 'w')
    for x in (3, 19):
        c.rect(x, 42, 10, 11, 'w'); c.hline(x, x + 9, 42, 'k'); c.vline(x, 42, 52, 'k')
    _wall_base(c, 'G')
    return c


@asset('tiles')
def tile_wall_concrete():
    c = Canvas(32, 64)
    c.rect(0, 0, 32, 64, 'N')
    for y in range(4, 56, 12):
        c.hline(0, 31, y + 11, 'n'); c.hline(0, 31, y, 'L')
    c.vline(15, 4, 55, 'n')
    c.rect(0, 56, 32, 8, 's'); c.hline(0, 31, 56, 'S'); c.hline(0, 31, 63, 'K')
    c.rect(0, 0, 32, 4, 'K')
    return c


# -------------------------------------------------- doors / windows (32x64)
@asset('architecture')
def door_wood():
    c = Canvas(32, 64)
    c.rect(2, 10, 28, 46, 'W')
    c.rect(4, 12, 24, 44, 'w')
    for (y, h) in ((15, 16), (35, 18)):
        c.rect(7, y, 18, h, 'v'); c.rect(8, y + 1, 16, h - 2, 'w')
        c.hline(7, 24, y + h - 1, 'W')
    c.rect(24, 33, 2, 2, 'B'); c.px(24, 33, 'Y')
    return c.outline()


@asset('architecture')
def door_locked():
    c = door_wood()
    c.rows(20, 30, ['.bbb.', 'b...b', 'BBBBB', 'BBKBB', 'BBKBB', 'bbbbb'])
    c.rect(5, 26, 22, 2, 'S'); c.hline(5, 26, 26, 't')
    return c


@asset('architecture')
def door_open():
    c = Canvas(32, 64)
    c.rect(2, 10, 28, 46, 'W')
    c.rect(4, 12, 24, 44, 'K')
    c.rect(4, 44, 24, 12, 'k')
    c.rect(4, 12, 5, 44, 'w'); c.vline(8, 12, 55, 'v')
    return c.outline()


@asset('architecture')
def door_arch_stone():
    c = Canvas(32, 64)
    c.rect(0, 14, 32, 42, 't')
    c.ellipse(15.5, 18, 15.5, 12, 't')
    c.ellipse(15.5, 20, 11.5, 10, 'W')
    c.rect(4, 20, 24, 36, 'W')
    c.rect(6, 22, 20, 34, 'w')
    c.vline(15, 12, 55, 'W'); c.vline(16, 12, 55, 'v')
    for y in (26, 40):
        c.hline(6, 25, y, 'W')
    c.px(13, 36, 'B'); c.px(18, 36, 'B')
    for (x, y) in [(1, 20), (1, 32), (1, 44), (29, 20), (29, 32), (29, 44)]:
        c.hline(x, x + 2, y, 'S')
    return c.outline()


@asset('architecture')
def window_arch():
    c = Canvas(32, 64)
    c.rect(4, 16, 24, 34, 'W')
    c.ellipse(15.5, 18, 12, 10, 'W')
    c.rect(6, 18, 20, 30, 'n')
    c.ellipse(15.5, 19, 10, 8, 'n')
    c.ellipse(15.5, 22, 7, 6, 'N')
    c.vline(15, 10, 48, 'W'); c.vline(16, 10, 48, 'W')
    for y in (24, 34):
        c.hline(6, 25, y, 'W')
    c.px(10, 14, 'M'); c.px(21, 20, 'M'); c.px(9, 29, 'L'); c.px(20, 39, 'L'); c.px(22, 40, 'M')
    c.rect(2, 48, 28, 3, 'v'); c.hline(2, 29, 50, 'W')
    return c.outline()


@asset('architecture')
def gate_iron():
    c = Canvas(32, 64)
    c.rect(1, 8, 30, 3, 's')
    for x in range(3, 30, 4):
        c.vline(x, 10, 55, 's'); c.vline(x + 1, 10, 55, 'S')
    c.rect(1, 30, 30, 2, 's'); c.hline(1, 30, 30, 'S')
    c.rows(13, 32, ['.bbbb.', 'b....b', 'BBBBBB', 'BBYKBB', 'BBBKBB', 'bbbbbb'])
    c.rect(1, 54, 30, 2, 's')
    return c.outline()


# ------------------------------------------------------------------ props
BOOK = 'RGNBwrgLU'


class Rnd:
    """Tiny LCG shared with the Figma builder so PNGs and Figma match."""
    def __init__(self, seed):
        self.s = seed * 9301 + 49297

    def random(self):
        self.s = (self.s * 9301 + 49297) % 233280
        return self.s / 233280

    def choice(self, a):
        return a[int(self.random() * len(a))]


def _books(c, x0, x1, y_bottom, h, seed):
    rnd = Rnd(seed)
    x = x0
    while x <= x1:
        bw = rnd.choice((1, 2, 2, 2, 3))
        bh = h - rnd.choice((0, 0, 1, 2))
        col = rnd.choice(BOOK)
        if x + bw - 1 > x1:
            bw = x1 - x + 1
        c.rect(x, y_bottom - bh + 1, bw, bh, col)
        c.px(x, y_bottom - bh + 1, 'P' if col in 'NRG' else 'K')
        x += bw
        if rnd.random() < 0.12:
            x += 1


@asset('props')
def prop_bookshelf():
    c = Canvas(32, 64)
    c.rect(0, 2, 32, 62, 'W')
    c.rect(0, 0, 32, 3, 'w'); c.hline(0, 31, 0, 'v')
    for i, y in enumerate((5, 19, 33, 47)):
        c.rect(2, y, 28, 12, 'k')
        _books(c, 3, 28, y + 11, 10, i + 1)
        c.rect(2, y + 12, 28, 2, 'w'); c.hline(2, 29, y + 12, 'v')
    c.vline(1, 2, 62, 'w'); c.vline(30, 2, 62, 'K')
    return c.outline()


@asset('props')
def prop_bookcase_glass():
    c = Canvas(32, 64)
    c.rect(0, 2, 32, 62, 'W')
    c.ellipse(15.5, 4, 15, 4, 'w')
    for x in (3, 17):
        c.rect(x, 9, 12, 34, 'n')
        for i, y in enumerate((18, 30, 42)):
            _books(c, x, x + 11, y, 8, 10 + i + x)
        c.px(x + 1, 11, 'M'); c.px(x + 2, 12, 'M'); c.px(x + 9, 30, 'L')
    c.rect(2, 46, 28, 16, 'w')
    for y in (48, 55):
        c.rect(4, y, 24, 5, 'v'); c.rect(14, y + 2, 4, 1, 'B')
    return c.outline()


@asset('props')
def prop_desk_walnut():
    c = Canvas(64, 40)
    c.rect(0, 0, 64, 12, 'v'); c.hline(0, 63, 0, 'B'); c.hline(0, 63, 11, 'w')
    c.rect(0, 12, 64, 26, 'w'); c.hline(0, 63, 12, 'W')
    for x in (3, 45):
        c.rect(x, 15, 16, 21, 'W')
        for y in (16, 23, 30):
            c.rect(x + 1, y, 14, 6, 'w'); c.hline(x + 1, x + 14, y, 'v'); c.rect(x + 7, y + 3, 2, 1, 'B')
    c.rect(20, 15, 24, 6, 'W'); c.rect(21, 16, 22, 4, 'w'); c.rect(31, 17, 2, 1, 'B')
    c.rect(20, 22, 24, 16, 'K')
    return c.outline()


@asset('props')
def prop_table_reading():
    c = Canvas(64, 32)
    c.rect(0, 0, 64, 14, 'v'); c.hline(0, 63, 0, 'Y'); c.hline(0, 63, 13, 'w')
    c.rect(0, 14, 64, 5, 'w'); c.hline(0, 63, 18, 'W')
    for x in (2, 58):
        c.rect(x, 19, 4, 12, 'W'); c.vline(x, 19, 30, 'w')
    c.rect(10, 4, 10, 7, 'P'); c.hline(11, 18, 6, 'p'); c.hline(11, 17, 8, 'p')
    return c.outline()


@asset('props')
def prop_table_round():
    c = Canvas(48, 32)
    c.ellipse(23.5, 9, 23, 8.5, 'w'); c.ellipse(23.5, 8, 22, 7, 'v')
    c.rect(20, 17, 8, 10, 'W'); c.rect(14, 26, 20, 3, 'W'); c.hline(14, 33, 26, 'w')
    return c.outline()


@asset('props')
def prop_chair_wood():
    c = Canvas(24, 32)
    c.rect(4, 0, 16, 14, 'W')
    for x in (7, 11, 15):
        c.vline(x, 3, 13, 'w')
    c.hline(4, 19, 0, 'w'); c.hline(5, 18, 1, 'v')
    c.rect(2, 14, 20, 6, 'R'); c.hline(2, 21, 14, 'r')
    c.rect(2, 20, 20, 2, 'W')
    for x in (3, 18):
        c.rect(x, 22, 3, 9, 'W')
    return c.outline()


@asset('props')
def prop_chair_office():
    c = Canvas(24, 32)
    c.rect(4, 0, 16, 15, 'R'); c.hline(5, 18, 0, 'r')
    for (x, y) in [(8, 4), (15, 4), (8, 9), (15, 9), (11, 6)]:
        c.px(x, y, 'k')
    c.rect(2, 15, 20, 6, 'R'); c.hline(2, 21, 15, 'r'); c.hline(2, 21, 20, 'k')
    c.rect(11, 21, 2, 6, 's')
    c.rows(3, 27, ['ss.......ss.......ss', '.ssssssssssssssssss.', 'K........K........K'])
    return c.outline()


@asset('props')
def prop_armchair_green():
    c = Canvas(32, 32)
    c.rect(4, 0, 24, 16, 'G'); c.hline(5, 26, 0, 'g')
    c.rect(0, 8, 6, 18, 'G'); c.rect(26, 8, 6, 18, 'G'); c.hline(0, 5, 8, 'g'); c.hline(26, 31, 8, 'g')
    c.rect(6, 16, 20, 10, 'g'); c.hline(6, 25, 16, 'g'); c.hline(6, 25, 25, 'q')
    c.rect(0, 26, 32, 3, 'q')
    c.rect(2, 29, 3, 3, 'W'); c.rect(27, 29, 3, 3, 'W')
    return c.outline()


@asset('props')
def prop_sofa_red():
    c = Canvas(64, 32)
    c.rect(4, 0, 56, 16, 'R'); c.hline(5, 58, 0, 'r')
    c.vline(31, 2, 14, 'k'); c.vline(32, 2, 14, 'k')
    c.rect(0, 8, 6, 18, 'R'); c.rect(58, 8, 6, 18, 'R'); c.hline(0, 5, 8, 'r'); c.hline(58, 63, 8, 'r')
    c.rect(6, 16, 52, 10, 'r'); c.vline(31, 16, 25, 'R'); c.hline(6, 57, 25, 'k')
    c.rect(0, 26, 64, 3, 'k')
    c.rect(2, 29, 3, 3, 'W'); c.rect(59, 29, 3, 3, 'W')
    return c.outline()


@asset('props')
def prop_bench():
    c = Canvas(48, 24)
    c.rect(0, 0, 48, 8, 'w'); c.hline(0, 47, 0, 'v'); c.hline(0, 47, 4, 'W')
    c.rect(0, 10, 48, 5, 'v'); c.hline(0, 47, 14, 'w')
    for x in (2, 43):
        c.rect(x, 8, 3, 15, 'W')
    return c.outline()


@asset('props')
def prop_filing_cabinet():
    c = Canvas(24, 40)
    c.rect(0, 0, 24, 40, 'S'); c.hline(0, 23, 0, 't'); c.vline(23, 0, 39, 's')
    for y in (3, 15, 27):
        c.rect(2, y, 20, 10, 't'); c.hline(2, 21, y + 9, 's'); c.rect(9, y + 3, 6, 2, 's'); c.rect(10, y + 6, 4, 2, 'P')
    return c.outline()


@asset('props')
def prop_card_catalogue():
    c = Canvas(32, 32)
    c.rect(0, 0, 32, 28, 'w'); c.hline(0, 31, 0, 'v')
    for y in (3, 11, 19):
        for x in (2, 12, 22):
            c.rect(x, y, 8, 6, 'v'); c.hline(x, x + 7, y + 5, 'W'); c.rect(x + 3, y + 2, 2, 1, 'B')
    c.rect(1, 28, 3, 4, 'W'); c.rect(28, 28, 3, 4, 'W')
    return c.outline()


@asset('props')
def prop_wardrobe():
    c = Canvas(32, 56)
    c.rect(0, 0, 32, 4, 'v')
    c.rect(1, 4, 30, 48, 'w'); c.vline(15, 4, 51, 'W'); c.vline(16, 4, 51, 'v')
    for x in (4, 19):
        c.rect(x, 8, 9, 40, 'W'); c.rect(x + 1, 9, 7, 38, 'w')
    c.px(13, 28, 'B'); c.px(18, 28, 'B')
    c.rect(2, 52, 3, 4, 'W'); c.rect(27, 52, 3, 4, 'W')
    return c.outline()


@asset('props')
def prop_archive_rack():
    c = Canvas(32, 64)
    c.vline(0, 0, 63, 's'); c.vline(1, 0, 63, 'S'); c.vline(30, 0, 63, 'S'); c.vline(31, 0, 63, 's')
    rnd = Rnd(7)
    for y in (2, 17, 32, 47):
        c.rect(0, y + 13, 32, 2, 't'); c.hline(0, 31, y + 14, 's')
        x = 3
        while x < 28:
            bw = rnd.choice((7, 8, 8, 9))
            if x + bw > 29:
                break
            c.rect(x, y + 3, bw, 10, 'U'); c.hline(x, x + bw - 1, y + 3, 'T'); c.vline(x + bw - 1, y + 3, y + 12, 'W')
            c.rect(x + 2, y + 7, bw - 4, 2, 'P')
            x += bw + 1
    return c.outline()


@asset('props')
def prop_monitor_bank():
    c = Canvas(64, 48)
    c.rect(0, 0, 64, 40, 'k')
    for row in range(2):
        for col in range(3):
            x, y = 2 + col * 21, 2 + row * 19
            c.rect(x, y, 19, 17, 's'); c.rect(x + 2, y + 2, 15, 12, 'L')
            c.rect(x + 3, y + 3, 13, 10, 'M')
            c.hline(x + 3, x + 15, y + 9, 'L'); c.rect(x + 5 + col, y + 5, 3, 3, 'L'); c.px(x + 14, y + 3, 't')
            c.px(x + 16, y + 15, 'r' if (row + col) % 2 else 'g')
    c.rect(0, 40, 64, 8, 's'); c.hline(0, 63, 40, 'S')
    return c.outline()


@asset('props')
def prop_desk_terminal():
    c = Canvas(24, 24)
    c.rect(2, 0, 20, 16, 't'); c.rect(4, 2, 16, 11, 'L'); c.rect(5, 3, 14, 9, 'M')
    c.hline(6, 13, 5, 'L'); c.hline(6, 16, 7, 'L'); c.hline(6, 10, 9, 'L')
    c.rect(9, 16, 6, 3, 'S'); c.rect(1, 19, 22, 4, 'S'); c.hline(2, 21, 20, 't')
    return c.outline()


@asset('props')
def prop_equipment_rack():
    c = Canvas(24, 56)
    c.rect(0, 0, 24, 56, 'k'); c.hline(0, 23, 0, 's')
    for i, y in enumerate(range(3, 50, 6)):
        c.rect(2, y, 20, 5, 's'); c.hline(2, 21, y, 'S')
        c.px(4, y + 2, 'g' if i % 3 else 'Y'); c.px(6, y + 2, 'r' if i % 4 == 0 else 'g')
        c.hline(10, 19, y + 2, 'K')
    return c.outline()


@asset('props')
def prop_crate():
    c = Canvas(24, 20)
    c.rect(0, 0, 24, 6, 'T'); c.rect(0, 6, 24, 14, 'U'); c.hline(0, 23, 6, 'W')
    c.rect(8, 9, 8, 4, 'P'); c.hline(9, 14, 11, 'p')
    c.vline(23, 0, 19, 'W')
    return c.outline()


@asset('props')
def prop_book_stack():
    c = Canvas(16, 16)
    for i, (col, x, w) in enumerate([('R', 1, 13), ('G', 2, 12), ('N', 0, 14), ('w', 2, 11)]):
        y = 12 - i * 4
        c.rect(x, y, w, 3, col); c.hline(x, x + w - 1, y, 'P'); c.vline(x, y, y + 2, 'K')
    return c.outline()


@asset('props')
def prop_banker_lamp():
    c = Canvas(16, 20)
    c.rows(1, 0, ['..GGGGGGGGGG..', '.GgggggggggggG', 'GGGGGGGGGGGGGq', '.YYYYYYYYYYYY.'])
    c.rect(7, 4, 2, 11, 'B'); c.vline(8, 4, 14, 'b')
    c.rect(3, 15, 10, 3, 'B'); c.hline(3, 12, 17, 'b')
    return c.outline()


@asset('props')
def prop_floor_lamp():
    c = Canvas(16, 48)
    c.rows(2, 0, ['...YYYY...', '..YYYYYY..', '.YYYYYYYY.', 'BYYYYYYYYB', 'BBBBBBBBBB'])
    c.rect(7, 5, 2, 38, 'B'); c.vline(8, 5, 42, 'b')
    c.rect(3, 43, 10, 3, 'B'); c.hline(3, 12, 45, 'b')
    return c.outline()


@asset('props')
def prop_wall_lantern():
    c = Canvas(16, 20)
    c.rows(3, 0, ['...KK...', '..bBBb..', '.bBBBBb.', 'bBYYYYBb', 'bYYFFYYb', 'bYYFFYYb', 'bYYYYYYb', 'bBYYYYBb', '.bBBBBb.', '..bbbb..'])
    c.rect(0, 5, 3, 2, 'b')
    c.rows(6, 10, ['.BB.', 'BBBB', '.bb.'])
    return c.outline()


@asset('props')
def prop_ceiling_lamp():
    c = Canvas(24, 24)
    c.vline(11, 0, 10, 'K'); c.vline(12, 0, 10, 's')
    c.rows(2, 10, ['......bbbbbbbb......', '....bbBBBBBBBBbb....', '..bbBBBBBBBBBBBBbb..', 'bbBBBBBBBBBBBBBBBBbb',
                   '.YYYYYYYYYYYYYYYYYY.', '...YYYYYYYYYYYYYY...'])
    return c.outline()


@asset('props')
def prop_plant():
    c = Canvas(24, 32)
    for (cx, cy, rx, ry) in [(12, 8, 5, 7), (6, 12, 5, 4), (18, 12, 5, 4), (9, 5, 3, 4), (16, 4, 3, 4)]:
        c.ellipse(cx, cy, rx, ry, 'G')
    for (x, y) in [(12, 3), (11, 6), (7, 10), (17, 9), (5, 13), (19, 13), (13, 10), (15, 2), (9, 3)]:
        c.px(x, y, 'g'); c.px(x + 1, y + 1, 'g')
    c.vline(12, 10, 18, 'q')
    c.rows(5, 18, ['pppppppppppppp', 'PPPPPPPPPPPPPP', '.PPPPPPPPPPPp.', '.PPPPPPPPPPPp.', '.pPPPPPPPPPpp.',
                   '..pPPPPPPPpp..', '..pPPPPPPPpp..', '..ppPPPPPppp..', '...pppppppp...'])
    return c.outline()


@asset('props')
def prop_globe():
    c = Canvas(20, 32)
    c.ellipse(9.5, 10, 7.5, 7.5, 'N')
    for (x, y, w) in [(6, 6, 4), (5, 7, 5), (11, 9, 4), (12, 10, 3), (7, 13, 3), (8, 14, 2)]:
        c.hline(x, x + w - 1, y, 'g')
    c.px(7, 5, 'M'); c.px(6, 6, 'M')
    c.rows(1, 1, ['......BBBB...', '....BB....B..'])
    c.vline(17, 6, 14, 'B'); c.vline(2, 7, 13, 'b')
    c.rect(9, 18, 2, 7, 'B'); c.rect(4, 25, 12, 3, 'B'); c.hline(4, 15, 27, 'b')
    return c.outline()


@asset('props')
def prop_grandfather_clock():
    c = Canvas(20, 60)
    c.rect(1, 0, 18, 22, 'w'); c.hline(1, 18, 0, 'v')
    c.ellipse(9.5, 10, 7, 7, 'B'); c.ellipse(9.5, 10, 6, 6, 'P')
    c.vline(9, 6, 10, 'K'); c.hline(10, 12, 10, 'K')
    for (x, y) in [(9, 5), (14, 10), (9, 15), (4, 10)]:
        c.px(x, y, 'k')
    c.rect(3, 22, 14, 30, 'W'); c.rect(5, 24, 10, 26, 'n')
    c.vline(10, 24, 40, 'b'); c.ellipse(10, 42, 2.5, 2.5, 'B')
    c.rect(1, 52, 18, 8, 'w'); c.hline(1, 18, 52, 'v')
    return c.outline()


@asset('props')
def prop_coat_rack():
    c = Canvas(20, 52)
    c.rect(9, 4, 2, 44, 'W'); c.vline(10, 4, 47, 'w')
    c.rows(3, 2, ['WW..........WW', '..WW......WW..', '....WWWWWW....'])
    c.rows(4, 6, ['..UUU.', '.UTTTU', 'UTTTTU', 'UTTTTU', 'UTTTU.', 'UTTTU.', 'UTTTU.', 'UTTU..', 'UUU...'])
    c.rows(5, 3, ['..www.', '.wwwww', 'WWWWWW'])
    c.rows(4, 47, ['WWWWWWWWWWWW', 'W..........W'])
    return c.outline()


@asset('props')
def prop_noticeboard():
    c = Canvas(40, 28)
    c.rect(0, 0, 40, 28, 'w'); c.rect(2, 2, 36, 24, 'U')
    for (x, y, w, h, col) in [(4, 4, 9, 11, 'P'), (15, 3, 8, 8, 'F'), (25, 5, 10, 9, 'P'), (6, 17, 11, 7, 'F'), (21, 15, 8, 9, 'P'), (31, 17, 5, 6, 'M')]:
        c.rect(x, y, w, h, col)
        for yy in range(y + 2, y + h - 1, 2):
            c.hline(x + 1, x + w - 3, yy, 'p')
        c.px(x + w // 2, y, 'R')
    return c.outline()


@asset('props')
def prop_evidence_board():
    c = Canvas(64, 36)
    c.rect(0, 0, 64, 36, 'w'); c.rect(2, 2, 60, 32, 'U')
    notes = [(4, 4, 10, 12, 'P'), (17, 3, 12, 10, 'S'), (32, 5, 9, 11, 'P'), (44, 3, 14, 10, 'S'), (6, 20, 12, 10, 'F'),
             (22, 18, 10, 12, 'P'), (36, 20, 9, 10, 'F'), (49, 17, 11, 13, 'P')]
    for (x, y, w, h, col) in notes:
        c.rect(x, y, w, h, col)
        if col == 'S':
            c.rect(x + 1, y + 1, w - 2, h - 2, 'n'); c.rect(x + 3, y + 4, w - 6, h - 6, 'L')
        else:
            for yy in range(y + 2, y + h - 1, 2):
                c.hline(x + 1, x + w - 3, yy, 'p')
        c.px(x + w // 2, y, 'R')
    for (a, b) in [((9, 5), (23, 4)), ((23, 4), (37, 6)), ((37, 6), (27, 19)), ((12, 21), (27, 19)), ((51, 4), (54, 18))]:
        (x0, y0), (x1, y1) = a, b
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            c.px(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), 'r')
    return c.outline()


@asset('props')
def prop_banner():
    c = Canvas(20, 44)
    c.rect(0, 0, 20, 2, 'B')
    c.rect(2, 2, 16, 34, 'R'); c.vline(2, 2, 35, 'r'); c.vline(17, 2, 35, 'k')
    c.rows(2, 36, ['RRRRRRRRRRRRRRRR', '.RRRRRR..RRRRRR.', '..RRRR....RRRR..', '...RR......RR...'])
    c.rows(5, 12, ['...BB....', '..BBBB...', '.B.BB.B..', 'BBBBBBBB.', 'B.B..B.B.', 'BBBBBBBB.', '.BBBBBB..'])
    c.hline(4, 15, 6, 'B'); c.hline(4, 15, 31, 'B')
    return c.outline()


@asset('props')
def prop_framed_map():
    c = Canvas(36, 28)
    c.rect(0, 0, 36, 28, 'b'); c.rect(2, 2, 32, 24, 'P')
    for (x, y, w) in [(5, 6, 8), (4, 7, 11), (6, 8, 9), (19, 12, 10), (18, 13, 12), (20, 14, 7), (8, 18, 6)]:
        c.hline(x, x + w - 1, y, 'p')
    c.hline(4, 30, 10, 'L'); c.vline(16, 4, 23, 'L'); c.px(24, 8, 'R'); c.px(25, 9, 'R'); c.px(24, 9, 'R')
    return c.outline()


@asset('props')
def prop_owl_bust():
    c = Canvas(24, 40)
    c.ellipse(11.5, 8, 7, 7, 't')
    c.rows(5, 1, ['tt.........t', '.t........t.'])
    c.ellipse(9, 8, 2.5, 2.5, 'M'); c.ellipse(14, 8, 2.5, 2.5, 'M')
    c.px(9, 8, 'S'); c.px(14, 8, 'S'); c.rect(11, 10, 2, 2, 'S')
    c.ellipse(11.5, 16, 8, 4, 't'); c.hline(5, 18, 18, 'S')
    c.rect(4, 20, 16, 4, 'S'); c.hline(4, 19, 20, 't')
    c.rect(6, 24, 12, 12, 't'); c.vline(17, 24, 35, 'S')
    c.rect(3, 36, 18, 4, 'S'); c.hline(3, 20, 36, 't')
    return c.outline()


@asset('props')
def prop_ladder():
    c = Canvas(20, 56)
    c.vline(2, 0, 55, 'v'); c.vline(3, 0, 55, 'w'); c.vline(16, 0, 55, 'v'); c.vline(17, 0, 55, 'w')
    for y in range(4, 54, 7):
        c.hline(4, 15, y, 'v'); c.hline(4, 15, y + 1, 'W')
    return c.outline()


@asset('props')
def prop_book_cart():
    c = Canvas(32, 32)
    c.rect(1, 2, 30, 3, 'w'); c.rect(1, 15, 30, 3, 'w'); c.hline(1, 30, 2, 'v'); c.hline(1, 30, 15, 'v')
    _books(c, 3, 28, 14, 9, 21)
    c.rect(4, 18, 9, 7, 'U'); c.rect(15, 19, 12, 6, 'U'); c.hline(4, 12, 18, 'T'); c.hline(15, 26, 19, 'T')
    c.vline(1, 2, 26, 'W'); c.vline(30, 2, 26, 'W')
    c.rect(1, 25, 30, 2, 'W')
    for x in (2, 26):
        c.ellipse(x + 2, 29, 2, 2, 'K'); c.px(x + 2, 29, 'S')
    return c.outline()


@asset('props')
def prop_sheet_covered():
    c = Canvas(32, 32)
    c.ellipse(15.5, 10, 13, 9, 'P')
    c.rect(2, 10, 28, 20, 'P')
    c.rows(1, 28, ['.PP.PPP..PPPP.PPP..PPPP.PPP.', '..p..pp...pp...pp...pp...p..'])
    for x in (8, 15, 22):
        c.vline(x, 8, 28, 'p')
    c.hline(4, 26, 6, 'F'); c.px(10, 4, 'F')
    return c.outline()


@asset('props')
def prop_gramophone():
    c = Canvas(28, 36)
    c.rows(8, 0, ['.....bbbbbb.', '...bbBBBBBBb', '..bBBYYYYBBb', '.bBYY....YBb', 'bBY......YBb', 'bB.......YBb',
                  'bBY.....YBb.', '.bBYYYYYBb..', '..bbBBBbb...', '....bBb.....', '....bB......'])
    c.vline(12, 11, 18, 'b')
    c.rect(3, 18, 22, 4, 'k'); c.hline(3, 24, 18, 'S')
    c.rect(4, 22, 20, 12, 'w'); c.hline(4, 23, 22, 'v'); c.rect(8, 25, 12, 6, 'W'); c.rect(13, 27, 2, 2, 'B')
    return c.outline()


@asset('props')
def prop_lantern_table():
    c = Canvas(16, 20)
    c.rows(3, 0, ['..KK..', '.bBBb.', 'bYYYYb', 'bYFFYb', 'bYFFYb', 'bYYYYb', 'bYYYYb', '.bBBb.', 'bbbbbb'])
    return c.outline()


@asset('props')
def prop_rug_red():
    c = Canvas(64, 40)
    c.rect(0, 0, 64, 40, 'R')
    c.rect(2, 2, 60, 36, 'b'); c.rect(3, 3, 58, 34, 'R')
    c.rect(6, 6, 52, 28, 'k'); c.rect(7, 7, 50, 26, 'R')
    for (x, y) in [(31, 19), (15, 13), (47, 13), (15, 26), (47, 26)]:
        c.rows(x - 2, y - 2, ['..b..', '.bBb.', 'bBrBb', '.bBb.', '..b..'])
    for x in range(4, 61, 4):
        c.px(x, 4, 'B'); c.px(x, 35, 'B')
    return c


@asset('props')
def prop_desk_clutter():
    c = Canvas(48, 16)
    c.rows(0, 4, ['PPPPPPPPP.', 'PppppppPP.', 'PPPPPPPPPp', 'PpppppPPPp', 'PPPPPPPPPp', '.ppppppppp'])
    c.rect(13, 2, 9, 12, 'F'); c.hline(14, 20, 5, 'p'); c.hline(14, 19, 7, 'p'); c.hline(14, 20, 9, 'p')
    c.rows(26, 6, ['.SSSS.', 'S.tt.S', 'S.tt.S', '.SSSS.', '....SS', '.....S'])
    c.rows(36, 4, ['KKKK..', 'KMMK..', 'KMMKK.', 'KKKK.K', '......'])
    c.rows(40, 10, ['RRRR', 'RrrR', 'RRRR'])
    return c


# --------------------------------------------------------- evidence (32x32)
def _paper(c, x, y, w, h, col='P', sh='p', lines=True):
    c.rect(x, y, w, h, col); c.vline(x + w - 1, y, y + h - 1, sh); c.hline(x, x + w - 1, y + h - 1, sh)
    if lines:
        for yy in range(y + 3, y + h - 3, 3):
            c.hline(x + 2, x + w - 4, yy, sh)


@asset('evidence')
def ev_manuscript_open():
    c = Canvas(32, 32)
    c.rect(1, 7, 30, 20, 'W'); c.rect(2, 6, 13, 19, 'P'); c.rect(17, 6, 13, 19, 'P')
    c.vline(15, 6, 25, 'p'); c.vline(16, 6, 25, 'p')
    for yy in range(9, 23, 3):
        c.hline(4, 13, yy, 'p'); c.hline(19, 28, yy, 'p')
    c.hline(4, 9, 9, 'k'); c.hline(19, 25, 9, 'k')
    c.rect(26, 3, 2, 8, 'R')
    return c.outline()


@asset('evidence')
def ev_page_xiii():
    c = Canvas(32, 32)
    _paper(c, 6, 2, 20, 27)
    c.rows(9, 5, ['K.K.KKK.KKK.KKK', '.K...K...K...K.', 'K.K.KKK.KKK.KKK'])
    c.px(20, 25, 'p'); c.px(21, 24, 'p'); c.px(6, 2, '.'); c.px(25, 28, '.')
    c.rows(20, 22, ['..rr', '.rrr', 'rr..'])
    return c.outline()


@asset('evidence')
def ev_letter():
    c = Canvas(32, 32)
    c.rect(2, 8, 28, 18, 'P'); c.hline(2, 29, 25, 'p'); c.vline(29, 8, 25, 'p')
    for i in range(10):
        c.px(3 + i, 9 + i // 1 if i < 9 else 17, 'p'); c.px(28 - i, 9 + i if i < 9 else 17, 'p')
    c.ellipse(15.5, 17, 3, 3, 'R'); c.ellipse(15.5, 17, 1.5, 1.5, 'r')
    return c.outline()


@asset('evidence')
def ev_copied_research():
    c = Canvas(32, 32)
    _paper(c, 9, 2, 18, 22, 'F', 'f'); _paper(c, 6, 5, 18, 22, 'F', 'f'); _paper(c, 3, 8, 18, 22, 'P', 'p')
    c.rect(4, 10, 6, 4, 'f'); c.rows(14, 25, ['SSS', 'S.S', 'SSS'])
    return c.outline()


@asset('evidence')
def ev_restricted_request():
    c = Canvas(32, 32)
    _paper(c, 5, 2, 22, 28)
    c.hline(8, 22, 5, 'K')
    c.rows(9, 15, ['.RRRRRRRRRRR.', 'R...........R', 'R.RR.RR.R.RRR', 'R...........R', '.RRRRRRRRRRR.'])
    c.rows(18, 23, ['.KK.K', 'K..KK'])
    return c.outline()


@asset('evidence')
def ev_safety_report():
    c = Canvas(32, 32)
    c.rect(3, 4, 26, 25, 'b'); c.rect(4, 3, 10, 2, 'b')
    _paper(c, 5, 6, 22, 21, 'P', 'p')
    c.hline(8, 23, 9, 'K'); c.rect(8, 12, 7, 6, 'L'); c.hline(9, 13, 14, 'M')
    c.rows(17, 21, ['K..K.KK', '.K.K.K.', 'K.K..KK'])
    return c.outline()


@asset('evidence')
def ev_flood_records():
    c = Canvas(32, 32)
    c.rect(3, 9, 26, 15, 'P'); c.hline(3, 28, 9, 'p'); c.hline(3, 28, 23, 'p')
    c.ellipse(3, 16, 3, 7.5, 'p'); c.ellipse(28.5, 16, 3, 7.5, 'p')
    c.ellipse(3, 16, 1.5, 6, 'U'); c.ellipse(28.5, 16, 1.5, 6, 'U')
    for i, x in enumerate(range(7, 25, 2)):
        h = (3, 4, 6, 5, 7, 9, 8, 10, 11)[i]
        c.vline(x, 21 - h, 21, 'L')
    c.rect(14, 22, 4, 6, 'R'); c.rows(14, 27, ['R..R'])
    return c.outline()


@asset('evidence')
def ev_folder():
    c = Canvas(32, 32)
    c.rect(2, 6, 12, 4, 'b')
    c.rect(2, 8, 28, 20, 'b')
    c.rect(4, 7, 22, 6, 'F')
    c.rect(2, 11, 28, 17, 'B'); c.hline(2, 29, 11, 'Y'); c.hline(2, 29, 27, 'b')
    c.rect(10, 17, 12, 5, 'P'); c.hline(11, 20, 19, 'p')
    return c.outline()


@asset('evidence')
def ev_photograph():
    c = Canvas(32, 32)
    c.rect(3, 5, 26, 22, 'F'); c.rect(5, 7, 22, 15, 'p')
    c.rect(5, 15, 22, 7, 'U')
    c.rows(9, 9, ['....K....', '...KUK...', '..KUUUK..', 'KKUUUUUKK', 'UUUUUUUUU', 'UKUUKUUKU'])
    c.vline(13, 6, 8, 'U'); c.px(12, 9, 'U')
    c.hline(5, 26, 24, 'f')
    return c.outline()


@asset('evidence')
def ev_keyring():
    c = Canvas(32, 32)
    c.ellipse(11, 9, 6, 6, 'B'); c.ellipse(11, 9, 4.5, 4.5, '.')
    for (x0, y0) in [(13, 13), (8, 14)]:
        c.ellipse(x0 + 3, y0 + 3, 3, 3, 'B'); c.px(x0 + 3, y0 + 3, 'b')
        c.rect(x0 + 2 + (x0 - 8), y0 + 6, 2, 10, 'B')
        c.rect(x0 + 4 + (x0 - 8), y0 + 12, 2, 2, 'B'); c.rect(x0 + 4 + (x0 - 8), y0 + 15, 3, 1, 'B')
    c.rows(20, 4, ['.PPPPPP', 'PPPPPPP', 'PPKKKPP', 'PPPPPPP', '.PPPPPP'])
    c.rows(17, 6, ['KKK'])
    return c.outline()


@asset('evidence')
def ev_visitor_register():
    c = Canvas(32, 32)
    c.rect(4, 3, 24, 26, 'G'); c.vline(4, 3, 28, 'q'); c.vline(5, 3, 28, 'q')
    c.rect(26, 5, 3, 22, 'P')
    c.rect(10, 8, 14, 8, 'P'); c.hline(11, 22, 10, 'K'); c.hline(12, 21, 13, 'p')
    c.rect(8, 25, 3, 6, 'R')
    for (x, y) in [(9, 4), (22, 4), (9, 27), (22, 27)]:
        c.px(x, y, 'B')
    return c.outline()


@asset('evidence')
def ev_old_key():
    c = Canvas(32, 32)
    c.ellipse(8, 16, 5, 5, 'B'); c.ellipse(8, 16, 2.5, 2.5, '.')
    c.rect(13, 15, 16, 3, 'B'); c.hline(13, 28, 17, 'b')
    c.rect(22, 18, 2, 4, 'B'); c.rect(26, 18, 2, 3, 'B')
    c.rows(2, 2, ['RRRR', 'R..R', 'RRRR', '..R.'])
    return c.outline()


@asset('evidence')
def ev_magnifier():
    c = Canvas(32, 32)
    c.ellipse(12, 12, 8.5, 8.5, 'B'); c.ellipse(12, 12, 6.5, 6.5, 'M')
    c.px(9, 8, 'F'); c.px(8, 9, 'F'); c.px(10, 8, 'F')
    for i in range(8):
        c.rect(18 + i, 18 + i, 3, 3, 'W' if i > 2 else 'b')
    return c.outline()
