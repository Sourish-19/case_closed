"""Bring the user's evidence designs in line with the script (script/evidence/*.md is the authority).

Only the wrong text is touched: its ink is lifted off the paper (inpainted from the surrounding paper) and the
script's words are painted back in a matching style, rendered small and scaled up so they share the art's pixel look.
Sources stay untouched in assets/evidence/; results go to assets/evidence/art/<key>.png (height 480, like the others).
    python art/fix_evidence.py            # all
    python art/fix_evidence.py roster     # one, by key fragment
"""
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project root (tools/art/..)
SRC, OUT, PREV = (os.path.join(ROOT, p) for p in ('assets/evidence', 'assets/evidence/art', 'art/evidence_fix'))
F = 'C:/Windows/Fonts/'
SERIF, SERIF_B, SERIF_I, SERIF_BI = F + 'BOOKOS.TTF', F + 'BOOKOSB.TTF', F + 'BOOKOSI.TTF', F + 'BOOKOSBI.TTF'
SLAB, SLAB_B, MONO, MONO_B, HAND = F + 'ROCK.TTF', F + 'ROCKB.TTF', F + 'cour.ttf', F + 'courbd.ttf', F + 'LHANDW.TTF'


def lift(img, box, dark=60, grow=3):
    """remove ink (pixels clearly darker than the paper) inside box, filling from the paper around it"""
    rgb = np.array(img.convert('RGB')); a = np.array(img.split()[-1]) if img.mode == 'RGBA' else None
    x0, y0, x1, y1 = box
    reg = rgb[y0:y1, x0:x1].astype(int); lum = reg.mean(2)
    paper = np.percentile(lum, 80)
    m = np.zeros(rgb.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = (lum < paper - dark).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))
    m[:y0] = 0; m[y1:] = 0; m[:, :x0] = 0; m[:, x1:] = 0
    out = cv2.inpaint(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), m, 7, cv2.INPAINT_TELEA)
    res = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    if a is not None: res.putalpha(Image.fromarray(a))
    return res


def ink(img, box):
    """the colour of the existing writing in box (median of its darkest pixels)"""
    reg = np.array(img.convert('RGB').crop(box)).reshape(-1, 3).astype(int)
    lum = reg.mean(1); return tuple(int(v) for v in np.median(reg[lum <= np.percentile(lum, 6)], 0))


def write(img, xy, text, font, size, color, px=2, angle=0.0, anchor='la', spacing=1.25):
    """paint text rendered at 1/px and scaled up with hard pixels; multi-line with \\n"""
    f = ImageFont.truetype(font, max(6, round(size / px)))
    lines = text.split('\n'); lh = round(f.size * spacing)
    w = max(round(f.getlength(l)) for l in lines) + 4; h = lh * len(lines) + 4
    t = Image.new('L', (w, h), 0); d = ImageDraw.Draw(t)
    d.fontmode = '1'                                   # no anti-aliasing: crisp pixels
    for i, l in enumerate(lines): d.text((2, 2 + i * lh), l, font=f, fill=255)
    t = t.resize((w * px, h * px), Image.NEAREST)
    if angle: t = t.rotate(angle, resample=Image.NEAREST, expand=True)
    x, y = xy
    if anchor == 'ma': x -= t.width // 2
    layer = Image.new('RGBA', t.size, color + (255,)); layer.putalpha(t)
    img.alpha_composite(layer, (x, y))
    return img


def save(key, img):
    a = img.split()[-1]; bb = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    img = img.crop(bb); h = 480; w = round(img.width * h / img.height)
    img.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, f'{key}.png'))
    img.save(os.path.join(PREV, f'{key}_full.png'))
    print('wrote', key, (w, h))


def load(name): return Image.open(os.path.join(SRC, name)).convert('RGBA')


JOBS = {}
def job(key):
    def deco(fn): JOBS[key] = fn; return fn
    return deco


@job('preview_roster')               # E03: Edgar 18:00 (row 1), Clara 19:15 (row 2); the rest of the sheet is unused
def _(im):
    c = ink(im, (715, 520, 840, 570))
    im = lift(im, (716, 592, 838, 634)); write(im, (777, 588), '19:15', SLAB_B, 40, c, anchor='ma')
    for y0, y1 in ((654, 706), (722, 776), (792, 842)):
        for x0, x1 in ((482, 684), (716, 838), (858, 1044)): im = lift(im, (x0, y0, x1, y1), grow=2)
    return im


@job('publication_agreement')        # E06: Author Elias Voss, signed by Elias
def _(im):
    c = ink(im, (520, 525, 790, 590))
    im = lift(im, (500, 515, 800, 592)); write(im, (525, 522), 'Elias Voss', HAND, 46, c, px=2)
    im = lift(im, (320, 828, 545, 898)); write(im, (335, 836), 'E. Voss', HAND, 46, c, px=2)
    return im


@job('old_plan')                     # E13: annex adjoining the east archive corridor, inactive on the current directory
def _(im):
    c = ink(im, (1100, 770, 1400, 815))
    im = lift(im, (180, 422, 335, 470))
    im = lift(im, (1062, 805, 1465, 892), dark=50)
    write(im, (1098, 808), '• Adjoins the east\n   archive corridor', SERIF_BI, 29, c, angle=-2, spacing=1.12)
    return im


@job('catalogue_crosswalk')          # E14: B-series -> U-series, B-13 = U-47
def _(im):
    c = ink(im, (280, 580, 410, 612))
    rows = [(595, 'B-11', 'U-45'), (652, 'B-12', 'U-46'), (721, 'B-13', 'U-47'), (800, 'B-14', 'U-48'), (858, 'B-15', 'U-49')]
    for y, old, new in rows:
        im = lift(im, (275 if y != 721 else 280, y - 22, 415 if y != 721 else 410, y + 22))
        im = lift(im, (540, y - 22, 735, y + 22))
        write(im, (345, y - 17), old, SERIF, 34, c, anchor='ma'); write(im, (637, y - 17), new, SERIF, 34, c, anchor='ma')
    return im


@job('newspaper_clipping')           # E04: Edgar's redevelopment-land investigation, discontinued by the Gazette; byline Edgar
def _(im):
    c = ink(im, (190, 400, 740, 620))
    im = lift(im, (172, 402, 770, 640), dark=55)
    write(im, (186, 404), 'Redevelopment\nLand Inquiry\nDiscontinued', SERIF_B, 50, c, angle=-1.5, spacing=1.15)
    im = lift(im, (165, 600, 520, 662), dark=35); im = lift(im, (420, 392, 705, 432), dark=35)   # stray ink left under and above the old headline
    write(im, (192, 588), 'By Edgar', SERIF_I, 28, c, angle=-1.5)
    return im


@job('scene_observation')            # E19: found near a storage fixture; disturbance; does not establish who
def _(im):
    c = ink(im, (270, 360, 760, 470))
    im = lift(im, (366, 390, 520, 432)); im = lift(im, (340, 434, 565, 480))
    write(im, (372, 440), 'Rowan', MONO_B, 32, c, angle=1)
    im = lift(im, (300, 930, 880, 1125), dark=55)
    write(im, (306, 938), 'Found near a storage fixture.\nSigns of a disturbance.\nDoes not establish who caused it.', MONO_B, 28, c, angle=1, spacing=1.68)
    return im


@job('medical_report')               # E20: subject Elias Voss
def _(im):
    c = ink(im, (440, 455, 660, 590))
    im = lift(im, (432, 496, 680, 540)); write(im, (440, 500), 'Elias Voss', SERIF, 30, c)
    im = lift(im, (432, 542, 640, 585)); write(im, (440, 546), 'Tonight', SERIF, 30, c)
    return im


@job('technician_statement')         # E21: the statement, word for word
def _(im):
    c = ink(im, (230, 670, 940, 950))
    im = lift(im, (222, 660, 955, 960), dark=55)
    write(im, (236, 672), '“I saw Alden and Elias arguing at\nthe annex. I saw the confrontation\nand Elias fall. I was called away\nand did not realize how serious\nit was. I recognized both men.”', SLAB_B, 33, c, spacing=1.45)
    return im


@job('alden_admission')              # E22: the admission, word for word
def _(im):
    c = ink(im, (110, 630, 1030, 1070))
    im = lift(im, (366, 436, 640, 478)); im = lift(im, (366, 526, 640, 570))
    im = lift(im, (105, 618, 1045, 1080), dark=55)
    write(im, (116, 700), 'Detective:', MONO_B, 30, c); write(im, (312, 700), 'What happened at the annex?', MONO_B, 30, c)
    write(im, (116, 800), 'Alden:', MONO_B, 30, c)
    write(im, (312, 800), 'I confronted him about\npublication. We struggled.\nHe fell.\nI never intended this.', MONO_B, 30, c, spacing=1.6)
    return im


@job('walter_handover')              # E23: removed page thirteen at 19:45 because it implicated his father; recovered from him
def _(im):
    c = ink(im, (295, 640, 730, 830))
    im = lift(im, (285, 630, 740, 840), dark=55)
    write(im, (298, 642), 'I removed page\nthirteen at 19:45.\nIt implicated\nmy father.', HAND, 36, c, spacing=1.32)
    return im


NAMES = {'preview_roster': 'Pixel-Art Attendance Roster Clipboard-3.png', 'publication_agreement': 'Pixel Art Publication Agreement-5.png',
         'old_plan': 'Ashford University Campus Map-3.png', 'catalogue_crosswalk': 'Ashford University Archive Crosswalk-4.png',
         'newspaper_clipping': 'The Ashford Gazette_ Blackwater Flood-4.png', 'scene_observation': 'Pixel Art Scene Observation Report-5.png',
         'medical_report': 'Vintage Pixel Art Medical Report-6.png', 'technician_statement': 'Ashford University Evidence Statement-2.png',
         'alden_admission': 'Ashford University Evidence Transcript-3.png', 'walter_handover': 'Pixel-Art Evidence Handover Collage-4.png'}

if __name__ == '__main__':
    os.makedirs(PREV, exist_ok=True)
    pick = sys.argv[1:]
    for key, fn in JOBS.items():
        if pick and not any(p in key for p in pick): continue
        save(key, fn(load(NAMES[key])))
