"""Full-size scenes composed from the traced asset library (rooms the concept boards only show as thumbnails).

Each scene is 372x140 scene px (shown at 2x like the traced rooms), assembled from traced props and tiles plus
drawn architecture, lit with warm/cool light pools, then snapped back to the 62-colour palette.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace import quantize, KEYS, render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
PNG = os.path.join(OUT, 'png')
W, H = 372, 140


def img(name):
    return Image.open(os.path.join(PNG, name + '.png')).convert('RGBA')


def put(c, name, x, base_y=None, y=None, flip=False):
    im = img(name)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    yy = y if y is not None else base_y - im.height
    c.alpha_composite(im, (int(x), int(yy)))
    return im.size


def tile(c, name, x0, y0, x1, y1, tint=None):
    t = img(name)
    if tint:
        t = Image.blend(t, Image.new('RGBA', t.size, tint + (255,)), 0.45)
    for y in range(y0, y1, t.height):
        for x in range(x0, x1, t.width):
            c.alpha_composite(t.crop((0, 0, min(t.width, x1 - x), min(t.height, y1 - y))), (x, y))


def light(c, cx, cy, r, color, strength):
    """Additive light pool."""
    a = np.asarray(c).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.3) ** 2) / r
    f = np.clip(1 - d, 0, 1) ** 1.6 * strength
    for i in range(3):
        a[..., i] = np.clip(a[..., i] + f * color[i], 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def vignette(c, k=0.55):
    a = np.asarray(c).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    f = 1 - np.clip(d - 0.65, 0, 1) * k
    a[..., :3] *= f[..., None]
    return Image.fromarray(a.astype(np.uint8))


def finish(c):
    q = quantize(c.convert('RGB'))
    return [''.join(KEYS[v] for v in row) for row in q]


# ---------------------------------------------------------------- Administration Office
def administration():
    c = Image.new('RGBA', (W, H), (33, 28, 38, 255))
    tile(c, 'tile_wallpaper_green', 0, 0, W, 52, tint=(30, 40, 36))
    d = ImageDraw.Draw(c)
    d.rectangle((0, 0, W, 4), fill=(46, 31, 28))                      # cornice
    d.rectangle((0, 4, W, 5), fill=(120, 84, 52))
    d.rectangle((0, 50, W, 70), fill=(73, 49, 38))                    # wainscot
    d.rectangle((0, 50, W, 51), fill=(129, 86, 56))
    for x in range(4, W, 24):
        d.rectangle((x, 54, x + 18, 66), outline=(52, 34, 28))
        d.line((x + 1, 55, x + 17, 55), fill=(110, 74, 48))
    d.rectangle((0, 68, W, 71), fill=(40, 26, 24))
    tile(c, 'tile_floor_parquet', 0, 71, W, H, tint=(60, 38, 28))
    # rug
    d.rectangle((108, 98, 268, 134), fill=(70, 30, 36))
    tile(c, 'tile_carpet_red', 111, 101, 265, 131)
    d.rectangle((108, 98, 268, 134), outline=(213, 180, 123))
    d.rectangle((110, 100, 266, 132), outline=(46, 22, 26))
    # back wall
    put(c, 'prop_bookshelf', 4, 71)
    put(c, 'prop_bookcase_carved', 57, 71)
    for x in (124, 160):
        put(c, 'window_square', x, y=12)
    put(c, 'prop_wall_lantern', 108, y=24)
    put(c, 'prop_wall_lantern', 194, y=24)
    put(c, 'prop_framed_document', 212, y=14)
    put(c, 'prop_grandfather_clock', 246, 71)
    put(c, 'prop_noticeboard', 280, y=12)
    put(c, 'prop_filing_cabinet', 326, 71)
    put(c, 'prop_card_catalogue', 280, 71)
    # floor furniture (back to front)
    put(c, 'prop_floor_lamp', 106, 98)
    put(c, 'prop_globe', 92, 104)
    put(c, 'prop_chair_office', 168, 92)
    put(c, 'prop_desk_with_lamp', 152, 112)
    put(c, 'prop_chair_wood', 236, 118, flip=True)
    put(c, 'prop_desk_small', 262, 124)
    put(c, 'prop_armchair_green', 44, 122)
    put(c, 'prop_table_round', 10, 132)
    put(c, 'prop_plant', 0, 140)
    put(c, 'prop_plant', 341, 140)
    put(c, 'prop_stool_red', 222, 134)
    # light
    c = light(c, 172, 80, 70, (255, 200, 120), 0.55)
    c = light(c, 117, 34, 46, (255, 190, 110), 0.5)
    c = light(c, 203, 34, 46, (255, 190, 110), 0.5)
    c = light(c, 117, 62, 30, (255, 210, 130), 0.4)
    c = light(c, 155, 25, 40, (110, 140, 200), 0.25)
    return finish(vignette(c))


# ---------------------------------------------------------------- University Entrance (exterior, night)
def entrance():
    rnd = random.Random(4)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(c)
    for y in range(0, 70):                                           # night sky gradient
        t = y / 70
        d.line((0, y, W, y), fill=(int(22 + 20 * t), int(26 + 14 * t), int(48 + 22 * t)))
    for _ in range(70):
        x, y = rnd.randrange(W), rnd.randrange(46)
        d.point((x, y), fill=(220, 226, 238) if rnd.random() < .4 else (150, 160, 190))
    d.ellipse((292, 8, 314, 30), fill=(236, 232, 214))                # moon
    d.ellipse((298, 12, 304, 18), fill=(208, 204, 190))
    d.ellipse((306, 20, 310, 24), fill=(214, 210, 196))
    c = light(c, 303, 19, 60, (120, 130, 170), 0.35)
    d = ImageDraw.Draw(c)
    # distant spires
    for x0, w, h in ((20, 14, 30), (60, 10, 22), (330, 12, 28), (352, 10, 20)):
        d.rectangle((x0, 46 - h, x0 + w, 46), fill=(30, 30, 46))
        d.polygon([(x0 - 2, 46 - h), (x0 + w // 2, 46 - h - 12), (x0 + w + 2, 46 - h)], fill=(26, 26, 40))
        d.rectangle((x0 + w // 2 - 1, 46 - h + 6, x0 + w // 2 + 1, 46 - h + 10), fill=(244, 206, 130))
    # facade
    tile(c, 'tile_wall_brick', 0, 30, W, 96, tint=(40, 42, 60))
    d = ImageDraw.Draw(c)
    for x in range(0, W, 10):                                        # crenellations
        d.rectangle((x, 24, x + 5, 30), fill=(92, 90, 104))
        d.rectangle((x, 24, x + 5, 25), fill=(130, 128, 140))
    d.rectangle((0, 30, W, 32), fill=(70, 68, 82))
    # central tower
    d.rectangle((148, 4, 224, 96), fill=(84, 82, 98))
    tile(c, 'tile_wall_brick', 150, 8, 222, 50, tint=(46, 46, 66))
    d = ImageDraw.Draw(c)
    d.polygon([(144, 8), (186, -10), (228, 8)], fill=(44, 34, 48))
    d.ellipse((176, 12, 196, 32), fill=(213, 180, 123))               # clock
    d.ellipse((179, 15, 193, 29), fill=(234, 221, 193))
    d.line((186, 22, 186, 16), fill=(33, 28, 38))
    d.line((186, 22, 190, 22), fill=(33, 28, 38))
    # gate arch
    d.rectangle((158, 52, 214, 96), fill=(170, 160, 150))
    d.ellipse((158, 38, 214, 74), fill=(170, 160, 150))
    d.ellipse((164, 44, 208, 78), fill=(40, 30, 32))
    d.rectangle((164, 60, 208, 96), fill=(40, 30, 32))
    for x in range(166, 208, 5):                                     # iron gate
        d.line((x, 52, x, 96), fill=(28, 26, 32))
    d.line((164, 70, 208, 70), fill=(28, 26, 32))
    for i, a in enumerate(range(200, 341, 20)):                       # voussoirs
        r = 26
        x, y = 186 + r * math.cos(math.radians(a)), 56 + r * 0.7 * math.sin(math.radians(a))
        d.line((186 + 22 * math.cos(math.radians(a)), 56 + 15 * math.sin(math.radians(a)), x, y), fill=(120, 112, 104))
    d.rectangle((170, 40, 202, 46), fill=(213, 180, 123))             # plaque
    d.rectangle((172, 42, 200, 44), fill=(168, 134, 79))
    # windows
    for x in (34, 84, 254, 304):
        put(c, 'window_arch', x, y=40)
    d = ImageDraw.Draw(c)
    # ground
    for y in range(96, H):
        t = (y - 96) / 44
        d.line((0, y, W, y), fill=(int(36 + 10 * t), int(52 + 10 * t), int(40 + 6 * t)))
    for _ in range(500):
        x, y = rnd.randrange(W), rnd.randrange(97, H)
        d.point((x, y), fill=(58, 84, 60) if rnd.random() < .5 else (30, 44, 34))
    # cobble path
    for y in range(96, H):
        t = (y - 96) / 44
        x0, x1 = 162 - 60 * t, 210 + 60 * t
        d.line((x0, y, x1, y), fill=(96, 92, 100))
        if y % 4 == 0:
            d.line((x0, y, x1, y), fill=(64, 60, 70))
    for y in range(96, H, 4):
        t = (y - 96) / 44
        x0, x1 = 162 - 60 * t, 210 + 60 * t
        off = 3 if (y // 4) % 2 else 0
        for x in np.arange(x0 + off, x1, 7 + 4 * t):
            d.line((x, y, x, y + 3), fill=(64, 60, 70))
    # hedges along the facade
    for x in range(0, W, 9):
        if 150 < x < 222:
            continue
        d.ellipse((x - 3, 86, x + 10, 102), fill=(40, 70, 52))
        d.ellipse((x - 1, 87, x + 6, 94), fill=(70, 104, 72))
    # lamp posts
    for x in (132, 236):
        d.rectangle((x, 62, x + 2, 118), fill=(28, 26, 34))
        d.rectangle((x - 3, 116, x + 5, 120), fill=(28, 26, 34))
        put(c, 'prop_wall_lantern', x - 7, y=46)
        d = ImageDraw.Draw(c)
    put(c, 'prop_plant', 118, 124)
    put(c, 'prop_plant', 226, 124)
    # ivy
    d = ImageDraw.Draw(c)
    for side in (range(0, 70), range(300, 372)):
        for x in side:
            if rnd.random() < 0.35:
                L = rnd.randrange(6, 44)
                for y in range(28, 28 + L, 2):
                    d.point((x + rnd.choice((-1, 0, 1)), y), fill=rnd.choice([(52, 86, 58), (88, 120, 70), (38, 60, 44)]))
    # light
    c = light(c, 136, 56, 52, (255, 196, 110), 0.7)
    c = light(c, 240, 56, 52, (255, 196, 110), 0.7)
    c = light(c, 186, 80, 34, (255, 180, 100), 0.45)
    for x in (47, 97, 267, 317):
        c = light(c, x, 58, 18, (255, 200, 120), 0.35)
    return finish(vignette(c, 0.7))


if __name__ == '__main__':
    out = {'Administration Office': administration(), 'University Entrance': entrance()}
    for n, rows in out.items():
        render(rows, 1).save(os.path.join(PNG, 'scene_' + n.replace(' ', '_') + '.png'))
    prev = Image.new('RGBA', (W * 2, H * 4 + 10), (20, 16, 24, 255))
    for i, rows in enumerate(out.values()):
        prev.alpha_composite(render(rows, 2), (0, i * (H * 2 + 10)))
    prev.save(os.path.join(OUT, 'preview_composed.png'))
    import json
    json.dump(out, open(os.path.join(OUT, 'composed_rows.json'), 'w'))
    print('ok')
