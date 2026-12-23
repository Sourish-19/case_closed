"""Planted-foot walk cycles for every character, generated from its idle frame.

Legs = the bottom rows that split into two separate runs under the coat hem.
4-frame cycle @ 12 fps (contact A, passing, contact B, passing):
  side views : legs swing +/-2 px, lifted foot +1 px on passing, body bobs up 1 px on passing
  front/back : forward leg 1 px longer, back leg 1 px shorter, body bob on passing
Ground speed that keeps the planted foot still: STRIDE px per 2 frames -> SPEED below (1x pixels/second).
Overwrites art/out/png/<prefix>_walk_<dir>_0N.png; then run art/build_delivery.py.
"""
import glob, os, re
from PIL import Image

PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'png')
FPS, STRIDE = 12, 2
SPEED = {'side': STRIDE * FPS, 'vertical': 18}       # 24 px/s side, 18 px/s up/down at 1x


def runs(row):
    out, s = [], None
    for x, a in enumerate(row + [0]):
        if a and s is None:
            s = x
        if not a and s is not None:
            out.append((s, x)); s = None
    return out


def legs(im):
    w, h = im.size
    A = im.getchannel('A').load()
    bot = max(y for y in range(h) if any(A[x, y] for x in range(w)))
    y, rows = bot, []
    while y > 0:
        r = runs([1 if A[x, y] else 0 for x in range(w)])
        if len(r) == 2 and all(b - a <= 10 for a, b in r):
            rows.append(y); y -= 1
        else:
            break
    r = runs([1 if A[x, bot - 1] else 0 for x in range(w)])
    if len(rows) >= 2:
        return min(rows), bot, (r[0][1] + r[1][0]) // 2
    # long coat / dress: shuffle only the feet (bottom 3 rows), split at the centre of the hem
    xs = [x for x in range(w) if A[x, bot]]
    return bot - 2, bot, (r[0][1] + r[-1][0]) // 2 if len(r) >= 2 else (min(xs) + max(xs) + 1) // 2


def frame(base, info, side, f, facing):
    top, bot, split = info
    w, h = base.size
    body = base.copy()
    body.paste((0, 0, 0, 0), (0, top, w, h))
    L = base.crop((0, top, split, h)); R = base.crop((split, top, w, h))
    bob = -1 if f in (1, 3) else 0
    if side:
        near_is_R = facing == 'right'
        swing = [2, 0, -2, 0][f] * (1 if facing == 'right' else -1)
        dxR, dxL = (swing, -swing)
        lift = (0, -1) if f == 1 else ((-1, 0) if f == 3 else (0, 0))     # (L, R) lift on passing frames
        dyL, dyR = lift
    else:
        dxL = dxR = 0
        dyL, dyR = [(1, -1), (0, 0), (-1, 1), (0, 0)][f]
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def put(img, x0, dx, dy):
        if dy > 0:                                   # longer leg: repeat its top row to close the gap
            img2 = Image.new('RGBA', (img.width, img.height + dy), (0, 0, 0, 0))
            img2.paste(img, (0, dy))
            for k in range(dy):
                img2.paste(img.crop((0, 0, img.width, 1)), (0, k))
            out.alpha_composite(img2, (x0 + dx, top + bob))
        else:
            out.alpha_composite(img, (x0 + dx, top + dy + bob))
    order = [(R, split, dxR, dyR), (L, 0, dxL, dyL)]
    if side and facing == 'left':
        order.reverse()
    for img, x0, dx, dy in order:                    # far leg first, near leg on top
        put(img, x0, dx, dy)
    out.alpha_composite(body, (0, bob))               # coat hem overlaps the top of the legs
    return out


if __name__ == '__main__':
    done = []
    for f in sorted(glob.glob(os.path.join(PNG, '*_walk_*_00.png'))):
        m = re.match(r'(.+)_walk_(down|up|left|right)_00\.png$', os.path.basename(f))
        if not m:
            continue
        pre, d = m.groups()
        src = os.path.join(PNG, f'{pre}_idle_{d}_00.png')
        base = Image.open(src if os.path.exists(src) else f).convert('RGBA')
        info = legs(base)
        if not info:
            print('skip (no legs found)', pre, d); continue
        for k in range(4):
            frame(base, info, d in ('left', 'right'), k, d).save(os.path.join(PNG, f'{pre}_walk_{d}_{k:02d}.png'))
        done.append(f'{pre}:{d}')
    print(len(done), 'walk cycles regenerated')
