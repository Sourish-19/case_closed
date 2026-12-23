"""Trace the supplied concept PNGs onto a pixel grid in the CASE CLOSED palette.

For each target pixel, every source pixel in its cell is snapped to the
nearest palette colour and the most frequent one wins (a mode filter), which
keeps hard pixel edges instead of blurring.
"""
import json
import os
import re
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project root (tools/art/..)
PAL = json.load(open(os.path.join(ROOT, 'tools', 'art', 'palette.json')))
KEYS = list(PAL)
RGB = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in PAL.values()], float)


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


LAB = to_lab(RGB)


def quantize(img):
    a = np.asarray(img.convert('RGB'), float)
    lab = to_lab(a.reshape(-1, 3))
    d = ((lab[:, None, :] - LAB[None, :, :]) ** 2).sum(-1)
    return d.argmin(1).reshape(a.shape[:2])


def edge_mask(path, box, thr=4.0, dil=3):
    """Object mask from edge density (robust when the object is as dark as the backdrop)."""
    from scipy import ndimage as ndi
    from skimage import filters, morphology, color
    im = np.asarray(Image.open(path).convert('RGB').crop(box))
    e = filters.sobel(color.rgb2lab(im)[..., 0])
    m = morphology.binary_dilation(e > thr, morphology.disk(dil))
    m = ndi.binary_fill_holes(m)
    m = morphology.binary_erosion(m, morphology.disk(dil + 1))
    lab, n = ndi.label(m)
    if n > 1:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    return m


def trace(path, box, tw, th, bg_keys=(), inset=0.2, cutout=False, tol=6.0, smooth=True, refd=16, edge=None):
    """Returns list of strings (rows of palette keys, '.' = transparent).
    edge=(thr, dil) cuts the object out with an edge-density mask instead of colour flood."""
    src = Image.open(path).convert('RGB').crop(box)
    q = quantize(src)
    lab = to_lab(np.asarray(src, float))
    H, W = q.shape
    out = []
    for ty in range(th):
        row = ''
        for tx in range(tw):
            x0, x1 = tx * W / tw, (tx + 1) * W / tw
            y0, y1 = ty * H / th, (ty + 1) * H / th
            dx, dy = (x1 - x0) * inset, (y1 - y0) * inset
            cell = q[int(y0 + dy):max(int(y1 - dy), int(y0 + dy) + 1), int(x0 + dx):max(int(x1 - dx), int(x0 + dx) + 1)]
            k = KEYS[np.bincount(cell.ravel(), minlength=len(KEYS)).argmax()]
            row += '.' if k in bg_keys else k
        out.append(row)
    if smooth:
        out = despeckle(out)
    if edge:
        m = edge_mask(path, box, *edge)
        res = []
        for ty in range(th):
            row = ''
            for tx in range(tw):
                cell = m[int(ty * H / th):max(int((ty + 1) * H / th), int(ty * H / th) + 1),
                         int(tx * W / tw):max(int((tx + 1) * W / tw), int(tx * W / tw) + 1)]
                row += out[ty][tx] if cell.mean() > 0.5 else '.'
            res.append(row)
        return res
    if cutout:
        # mean Lab per cell, flood from the border through smooth gradient
        means = np.zeros((th, tw, 3))
        for ty in range(th):
            for tx in range(tw):
                c = lab[int(ty * H / th):int((ty + 1) * H / th), int(tx * W / tw):int((tx + 1) * W / tw)]
                means[ty, tx] = c.reshape(-1, 3).mean(0)
        bg = np.zeros((th, tw), bool)
        from collections import deque
        seeds = [(x, y) for x in range(tw) for y in (0, th - 1)] + [(x, y) for y in range(th) for x in (0, tw - 1)]
        ref = np.median(np.array([means[y, x] for x, y in seeds]), 0)
        dq = deque()
        for x, y in seeds:
            if np.sqrt(((means[y, x] - ref) ** 2).sum()) < 18:
                bg[y, x] = True
                dq.append((x, y))
        while dq:
            x, y = dq.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < tw and 0 <= ny < th and not bg[ny, nx]:
                    if (np.sqrt(((means[ny, nx] - means[y, x]) ** 2).sum()) < tol
                            and np.sqrt(((means[ny, nx] - ref) ** 2).sum()) < refd * tol / 6):
                        bg[ny, nx] = True
                        dq.append((nx, ny))
        out = [''.join('.' if bg[y, x] else out[y][x] for x in range(tw)) for y in range(th)]
    return out


def despeckle(rows):
    """Replace isolated pixels (no 4-neighbour of the same colour) by the majority neighbour."""
    h, w = len(rows), len(rows[0])
    g = [list(r) for r in rows]
    for y in range(h):
        for x in range(w):
            c = rows[y][x]
            nb = [rows[yy][xx] for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= xx < w and 0 <= yy < h]
            if c not in nb and len(nb) == 4:
                cnt = {}
                for n in nb:
                    cnt[n] = cnt.get(n, 0) + 1
                best = max(cnt, key=cnt.get)
                if cnt[best] >= 3:
                    g[y][x] = best
    return [''.join(r) for r in g]


def render(rows, scale=4):
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    p = im.load()
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != '.':
                hx = PAL[k]
                p[x, y] = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)
    return im.resize((w * scale, h * scale), Image.NEAREST)
