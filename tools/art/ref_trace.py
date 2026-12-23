"""Trace items off reference sheets with an outline-aware cutout (keeps dark parts inside black outlines)."""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import color

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_assets as B  # noqa: E402
from trace import trace, edge_mask  # noqa: E402
from cleanup import clean  # noqa: E402

_L = {}


def lum(path):
    if path not in _L:
        _L[path] = color.rgb2lab(np.asarray(Image.open(path).convert('RGB')))[..., 0]
    return _L[path]


def cut_trace(path, box, ps, keep_largest=True, line=9, near=22):
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = lum(path)[y0:y1, x0:x1]
    lab, n = ndi.label(sub >= line)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    barrier = ~np.isin(lab, list(border))
    em = edge_mask(path, (x0, y0, x1, y1), 5.0, 3)
    obj = em | (barrier & ndi.binary_dilation(em, iterations=near))
    obj = ndi.binary_fill_holes(obj)
    obj = ndi.binary_opening(obj, iterations=2)
    if keep_largest:
        lb, nb = ndi.label(obj)
        if nb > 1:
            sizes = ndi.sum(obj, lb, range(1, nb + 1))
            keep = [i + 1 for i, s in enumerate(sizes) if s >= 0.08 * max(sizes)]
            obj = np.isin(lb, keep)
    w, h = max(1, round((x1 - x0) / ps)), max(1, round((y1 - y0) / ps))
    r = trace(path, (x0, y0, x1, y1), w, h)
    H, W = obj.shape
    rows = [''.join(r[ty][tx] if obj[int(ty * H / h):max(int((ty + 1) * H / h), int(ty * H / h) + 1),
                                  int(tx * W / w):max(int((tx + 1) * W / w), int(tx * W / w) + 1)].mean() > 0.45 else '.'
                    for tx in range(w)) for ty in range(h)]
    rows = ['.' * (w + 2)] + ['.' + x + '.' for x in rows] + ['.' * (w + 2)]
    return clean(rows, keep_rare=1)
