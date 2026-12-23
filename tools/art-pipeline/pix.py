"""Core pixel canvas + palette for CASE CLOSED art.

Every asset is drawn on a small grid of palette keys, then exported both as
PNG (for Phaser) and as rectangle runs (for Figma).
"""
import numpy as np
from PIL import Image

# Fixed production palette. First 12 entries are the art-bible core colours.
PALETTE = {
    'K': '#211C26',  # noir shadow / outline
    'k': '#3A2A32',  # deep plum shadow
    'W': '#493126',  # walnut
    'w': '#815638',  # wood
    'v': '#A0703F',  # wood light
    'O': '#C47C40',  # fox orange
    'o': '#94552F',  # fox orange shade
    'y': '#E3A35F',  # fox orange light
    'B': '#D5B47B',  # brass
    'b': '#A8864F',  # brass shade
    'P': '#EADDC1',  # parchment
    'p': '#C9B48E',  # parchment shade
    'F': '#F7F1E3',  # off-white
    'f': '#D8D0C2',  # off-white shade
    'G': '#455C50',  # archive green
    'g': '#6C8A6A',  # archive green light
    'q': '#33453C',  # archive green dark
    'N': '#34465E',  # midnight blue
    'n': '#252F45',  # midnight blue dark
    'L': '#4E6585',  # midnight blue light
    'R': '#703D42',  # burgundy
    'r': '#9B5157',  # burgundy light
    'S': '#777B83',  # stone
    's': '#55585F',  # stone dark
    't': '#A4A8AE',  # stone light
    'Y': '#F4CE82',  # lamplight
    'M': '#B8C6CE',  # moonlight
    'T': '#BC9461',  # trench tan
    'U': '#8E6A43',  # trench tan shade
    'H': '#A8713E',  # shepherd tan
    'h': '#6E4528',  # shepherd shade
    'i': '#E4A0A2',  # rabbit pink
    'c': '#2F2B3B',  # crow dark
    'd': '#474159',  # crow mid
    'e': '#77728A',  # crow light / beak
    'a': '#C79A68',  # bear muzzle
}
KEYS = list(PALETTE.keys())


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = np.full((h, w), '.', dtype='<U1')

    # --- primitives -------------------------------------------------------
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c:
            self.g[y, x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def hline(self, x0, x1, y, c):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def rows(self, x, y, lines, mirror=False):
        """Stamp an ASCII block ('.' = skip)."""
        for j, line in enumerate(lines):
            for i, ch in enumerate(line):
                if ch != '.':
                    self.px(x + i, y + j, ch)

    def recolor(self, src, dst, region=None):
        x0, y0, x1, y1 = region or (0, 0, self.w, self.h)
        sub = self.g[y0:y1, x0:x1]
        sub[sub == src] = dst

    def paste(self, other, dx=0, dy=0):
        for y in range(other.h):
            for x in range(other.w):
                c = other.g[y, x]
                if c != '.':
                    self.px(x + dx, y + dy, c)

    def mirrored(self):
        c = Canvas(self.w, self.h)
        c.g = self.g[:, ::-1].copy()
        return c

    def outline(self, color='K', skip_bottom=False):
        """Add a 1px outline (4-neighbour) around every filled pixel."""
        filled = self.g != '.'
        add = np.zeros_like(filled)
        add[1:, :] |= filled[:-1, :]
        add[:-1, :] |= filled[1:, :]
        add[:, 1:] |= filled[:, :-1]
        add[:, :-1] |= filled[:, 1:]
        add &= ~filled
        self.g[add] = color
        return self

    # --- export -----------------------------------------------------------
    def to_image(self, scale=1):
        img = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        p = img.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.g[y, x]
                if c != '.':
                    p[x, y] = hex_rgb(PALETTE[c]) + (255,)
        if scale != 1:
            img = img.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return img

    def to_rects(self):
        """Greedy rectangle merge: horizontal runs, then extend downward."""
        g = self.g.copy()
        used = np.zeros(g.shape, bool)
        out = []
        for y in range(self.h):
            x = 0
            while x < self.w:
                c = g[y, x]
                if c == '.' or used[y, x]:
                    x += 1
                    continue
                x1 = x
                while x1 + 1 < self.w and g[y, x1 + 1] == c and not used[y, x1 + 1]:
                    x1 += 1
                y1 = y
                while y1 + 1 < self.h and all(g[y1 + 1, xx] == c and not used[y1 + 1, xx]
                                              for xx in range(x, x1 + 1)):
                    y1 += 1
                used[y:y1 + 1, x:x1 + 1] = True
                out.append((x, y, x1 - x + 1, y1 - y + 1, c))
                x = x1 + 1
        return out


B64 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/'


def encode_rects(rects):
    """5 chars per rect: x y w-1 h-1 colour. Values 0..63."""
    s = []
    for x, y, w, h, c in rects:
        assert max(x, y, w - 1, h - 1) < 64, (x, y, w, h)
        s.append(B64[x] + B64[y] + B64[w - 1] + B64[h - 1] + c)
    return ''.join(s)


def sheet(items, cols, scale=4, pad=2, bg=(40, 34, 46, 255)):
    """items: list of Canvas. Returns preview PIL image."""
    cw = max(c.w for c in items)
    ch = max(c.h for c in items)
    rows_n = (len(items) + cols - 1) // cols
    img = Image.new('RGBA', ((cw + pad) * cols * scale + pad * scale,
                             (ch + pad) * rows_n * scale + pad * scale), bg)
    for i, c in enumerate(items):
        x = (i % cols) * (cw + pad) + pad
        y = (i // cols) * (ch + pad) + pad
        im = c.to_image(scale)
        img.alpha_composite(im, (x * scale, y * scale))
    return img
