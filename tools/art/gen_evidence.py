"""Evidence close-up templates (pixel art) with text regions the game fills with exact script wording.

Writes assets/evidence/docs/<template>.png and assets/evidence/docs/templates.json:
  { template: { file, w, h, regions: { body: [x, y, w, h], ... }, ink, font } }
No story text is drawn into the art: headers, stamps and lines are decorative only.
Run:  python art/gen_evidence.py
"""
import json, os, random, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blackwater as BW                     # palette helpers (near / RGB)

OUT = os.path.join(os.path.dirname(HERE), 'assets', 'evidence', 'docs')
P = lambda rgb: BW.RGB[BW.near(rgb)]        # snap every colour to the project palette
INK, PAPER, PAPER_D, PAPER_L = P((40, 28, 30)), P((234, 216, 180)), P((200, 170, 128)), P((246, 236, 212))
OUTLINE, BROWN, BROWN_D, RED, RED_D = P((20, 14, 18)), P((120, 80, 50)), P((70, 46, 32)), P((150, 40, 36)), P((96, 28, 30))
BRASS, BRASS_L, BLUE, BLUE_L, GREEN, GREY = P((196, 146, 60)), P((240, 202, 110)), P((40, 66, 110)), P((150, 180, 220)), P((70, 110, 70)), P((120, 112, 104))
T = {}


def canvas(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def paper(d, box, base=PAPER, shade=PAPER_D, light=PAPER_L, seed=1, torn=False):
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    d.rectangle(box, fill=base)
    for _ in range((x1 - x0) * (y1 - y0) // 40):           # paper grain
        x, y = rnd.randrange(x0 + 1, x1), rnd.randrange(y0 + 1, y1)
        d.point((x, y), fill=shade if rnd.random() < .5 else light)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=light)
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=shade)
    d.line([(x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=shade)
    if torn:                                                # jagged top/bottom edges
        for x in range(x0, x1 + 1):
            for y in range(rnd.randrange(0, 3)):
                d.point((x, y0 + y), fill=(0, 0, 0, 0))
                d.point((x, y1 - y), fill=(0, 0, 0, 0))
    d.rectangle(box, outline=OUTLINE)


def rules(d, x0, x1, y0, y1, step=8, col=PAPER_D):
    for y in range(y0, y1, step):
        d.line([(x0, y), (x1, y)], fill=col)


def shadow(img, dx=2, dy=2):
    a = img.getchannel('A')
    sh = Image.new('RGBA', img.size, (20, 14, 18, 0))
    sh.putalpha(a.point(lambda v: 90 if v else 0))
    out = canvas(img.width + dx, img.height + dy)
    out.alpha_composite(sh, (dx, dy)); out.alpha_composite(img)
    return out


def save(name, img, regions, ink=INK, font='serif'):
    img = shadow(img)
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, name + '.png'))
    T[name] = dict(file=f'evidence/docs/{name}.png', w=img.width, h=img.height, regions=regions,
                   ink='#%02x%02x%02x' % ink[:3], font=font)


# ------------------------------------------------------------------ templates
def poster():
    w, h = 120, 160; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=RED_D, outline=OUTLINE)
    d.rectangle((4, 4, w - 5, h - 5), outline=BRASS)
    paper(d, (8, 8, w - 9, h - 9), seed=2)
    for cx, cy in ((4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)):
        d.rectangle((cx - 2, cy - 2, cx + 2, cy + 2), fill=BRASS_L, outline=OUTLINE)
    d.rectangle((14, 14, w - 15, 54), fill=P((60, 50, 70)))           # illustration panel (river skyline silhouette)
    for i, x in enumerate(range(16, w - 16, 9)):
        d.rectangle((x, 40 - (i * 7) % 18, x + 6, 54), fill=P((30, 26, 40)))
    d.line([(14, 50), (w - 15, 50)], fill=BLUE_L)
    save('poster', im, {'body': [14, 60, w - 28, h - 74]}, font='display')


def bound_report():
    w, h = 120, 160; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=BROWN_D, outline=OUTLINE)
    d.rectangle((0, 0, 9, h - 1), fill=P((50, 32, 24)), outline=OUTLINE)     # spine
    for y in (12, h - 14):
        d.line([(10, y), (w - 2, y)], fill=BRASS)
    paper(d, (18, 26, w - 10, h - 30), base=PAPER_L, seed=3)                 # cover label
    d.rectangle((16, 24, w - 8, h - 28), outline=BRASS)
    save('bound_report', im, {'body': [24, 32, w - 40, h - 68]})


def form(name='form', stamp=False, seed=4):
    w, h = 140, 170; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w - 1, h - 1), seed=seed)
    d.rectangle((8, 8, w - 9, 22), fill=P((214, 192, 150)), outline=PAPER_D)   # header band (blank)
    for x in range(14, w - 14, 6):
        d.line([(x, 13), (x + 3, 13)], fill=PAPER_D)
        d.line([(x, 17), (x + 2, 17)], fill=PAPER_D)
    rules(d, 10, w - 11, 34, h - 24, 9)
    d.line([(24, 28), (24, h - 20)], fill=P((200, 120, 110)))                 # margin
    for y in (40, 84, 128):
        d.ellipse((3, y, 6, y + 3), fill=(0, 0, 0, 0), outline=PAPER_D)       # punch holes
    if stamp:
        cx, cy = w - 30, h - 34
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=RED)
        d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), outline=RED)
        for k in range(-8, 9, 4):
            d.line([(cx - 9, cy + k), (cx + 9, cy + k)], fill=RED)
    save(name, im, {'body': [28, 30, w - 40, h - (80 if stamp else 56)]})


def clipping():
    w, h = 130, 112; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w - 1, h - 1), base=P((222, 214, 196)), shade=P((180, 172, 156)), light=P((240, 234, 220)), seed=5, torn=True)
    d.rectangle((6, 6, w - 7, 18), fill=P((60, 56, 56)))                       # masthead bar (blank)
    d.line([(6, 22), (w - 7, 22)], fill=GREY)
    d.line([(w // 2, 26), (w // 2, h - 8)], fill=P((180, 172, 156)))
    save('clipping', im, {'body': [8, 26, w - 16, h - 36]}, font='serif')


def manuscript_page(name='manuscript_page', seed=6, corner=True):
    w, h = 130, 170; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w - 1, h - 1), base=P((232, 210, 168)), seed=seed)
    d.line([(14, 6), (14, h - 7)], fill=P((200, 150, 120)))
    if corner:                                                                  # folded corner
        d.polygon([(w - 16, 0), (w - 1, 15), (w - 16, 15)], fill=PAPER_D, outline=OUTLINE)
        d.polygon([(w - 15, 0), (w - 1, 0), (w - 1, 14)], fill=(0, 0, 0, 0))
    for _ in range(4):                                                          # age spots
        r = random.Random(seed + _); x, y = r.randrange(20, w - 20), r.randrange(20, h - 20)
        d.ellipse((x, y, x + 3, y + 2), fill=P((210, 180, 130)))
    save(name, im, {'body': [20, 14, w - 34, h - 30]})


def agreement():
    w, h = 130, 170; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w - 1, h - 1), base=PAPER_L, seed=7)
    d.rectangle((5, 5, w - 6, h - 6), outline=BRASS)
    d.rectangle((7, 7, w - 8, h - 8), outline=PAPER_D)
    d.line([(16, h - 28), (70, h - 28)], fill=INK)                             # signature line
    cx, cy = w - 26, h - 26                                                     # wax seal
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=RED, outline=RED_D)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=RED_D)
    d.polygon([(cx - 6, cy + 9), (cx - 10, cy + 20), (cx - 2, cy + 14)], fill=RED_D)
    save('agreement', im, {'body': [14, 14, w - 28, h - 52]})


def notebook_page():
    w, h = 130, 160; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 6, w - 1, h - 1), base=P((238, 228, 200)), seed=8)
    rules(d, 6, w - 7, 22, h - 8, 8, P((170, 190, 210)))
    d.line([(18, 10), (18, h - 4)], fill=P((200, 110, 100)))
    for x in range(8, w - 8, 10):                                               # spiral binding
        d.ellipse((x, 0, x + 5, 10), outline=GREY)
    save('notebook_page', im, {'body': [22, 15, w - 32, h - 28]}, font='hand')


def note():
    w, h = 104, 84; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 4, w - 1, h - 1), base=P((240, 224, 150)), shade=P((210, 190, 110)), light=P((250, 240, 190)), seed=9)
    d.rectangle((w // 2 - 12, 0, w // 2 + 12, 8), fill=P((220, 214, 190)), outline=PAPER_D)   # tape
    save('note', im, {'body': [8, 14, w - 16, h - 22]}, font='hand')


def recorder():
    w, h = 140, 150; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 0, w - 11, 60), 4, fill=BROWN_D, outline=OUTLINE)            # dictation device
    d.rectangle((18, 8, 80, 26), fill=P((40, 60, 40)), outline=OUTLINE)                   # LCD
    for x in range(88, w - 20, 4):
        for y in range(10, 26, 4):
            d.point((x, y), fill=OUTLINE)                                                 # speaker grille
    for i, x in enumerate((20, 38, 56, 74)):                                              # buttons
        d.rectangle((x, 36, x + 12, 46), fill=GREY if i else RED, outline=OUTLINE)
    d.ellipse((w - 34, 34, w - 20, 48), fill=BRASS, outline=OUTLINE)
    paper(d, (0, 66, w - 1, h - 1), base=PAPER_L, seed=10)                                # transcript card
    rules(d, 8, w - 9, 80, h - 6, 9)
    save('recorder', im, {'lcd': [20, 10, 58, 14], 'body': [8, 70, w - 16, h - 78]}, font='mono')


def letter(name='letter', seed=11):
    w, h = 130, 170; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w - 1, h - 1), base=P((236, 222, 192)), seed=seed)
    for y in (h // 3, 2 * h // 3):                                                         # fold creases
        d.line([(1, y), (w - 2, y)], fill=PAPER_D)
        d.line([(1, y + 1), (w - 2, y + 1)], fill=PAPER_L)
    save(name, im, {'body': [12, 12, w - 24, h - 24]}, font='hand')


def plan():
    w, h = 170, 124; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=BLUE, outline=OUTLINE)
    for x in range(6, w - 4, 8):
        d.line([(x, 2), (x, h - 3)], fill=P((52, 80, 126)))
    for y in range(6, h - 4, 8):
        d.line([(2, y), (w - 3, y)], fill=P((52, 80, 126)))
    for r in ((12, 10, 70, 44), (70, 10, 120, 30), (120, 10, 158, 60), (12, 44, 50, 70), (90, 44, 120, 70)):   # abstract wings
        d.rectangle(r, outline=BLUE_L)
    d.rectangle((50, 44, 90, 70), outline=BLUE_L)
    for x in range(52, 89, 4):
        d.line([(x, 46), (x + 2, 46)], fill=BLUE_L)                                         # dashed = inactive
    d.rectangle((6, 76, w - 7, h - 7), fill=P((48, 74, 118)), outline=BLUE_L)              # legend box
    save('plan', im, {'body': [10, 79, w - 20, h - 90]}, ink=P((230, 238, 250)), font='mono')


def ledger():
    w, h = 170, 124; im = canvas(w, h); d = ImageDraw.Draw(im)
    paper(d, (0, 0, w // 2, h - 1), base=P((228, 220, 190)), seed=12)
    paper(d, (w // 2, 0, w - 1, h - 1), base=P((228, 220, 190)), seed=13)
    for x0 in (0, w // 2):
        d.rectangle((x0 + 4, 4, x0 + w // 2 - 5, 12), fill=P((170, 196, 160)))
        rules(d, x0 + 4, x0 + w // 2 - 5, 18, h - 6, 7, P((170, 196, 160)))
    rnd = random.Random(21)                                  # right page: decorative ledger entries (no readable text)
    for y in range(20, h - 8, 7):
        d.line([(w // 2 + 6, y), (w // 2 + 6 + rnd.randrange(14, 34), y)], fill=P((120, 112, 104)))
        d.line([(w - 30, y), (w - 30 + rnd.randrange(6, 18), y)], fill=P((120, 112, 104)))
    d.line([(w - 34, 4), (w - 34, h - 6)], fill=P((200, 110, 100)))
    d.line([(w // 2, 0), (w // 2, h - 1)], fill=OUTLINE)
    save('ledger', im, {'body': [7, 16, w // 2 - 14, h - 26]}, font='mono')


def case_file():
    w, h = 140, 170; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.polygon([(0, 10), (40, 10), (48, 0), (w - 1, 0), (w - 1, h - 1), (0, h - 1)], fill=P((210, 170, 100)), outline=OUTLINE)  # manila
    paper(d, (8, 14, w - 9, h - 7), base=PAPER_L, seed=14)
    d.rectangle((w - 30, 6, w - 24, 30), fill=GREY, outline=OUTLINE)                       # paper clip
    d.rectangle((14, 20, w - 15, 30), fill=P((214, 192, 150)))                             # blank header band
    save('case_file', im, {'body': [16, 36, w - 32, h - 50]}, font='mono')


if __name__ == '__main__':
    poster(); bound_report(); form(); form('stamped_report', stamp=True, seed=15); clipping()
    manuscript_page(); manuscript_page('page_leaf', seed=16, corner=False); agreement(); notebook_page(); note()
    recorder(); letter(); letter('official_letter', seed=17); plan(); ledger(); case_file()
    json.dump(T, open(os.path.join(OUT, 'templates.json'), 'w'), indent=1)
    sheet = canvas(180 * 8, 180 * 2)
    for i, n in enumerate(T):
        im = Image.open(os.path.join(OUT, n + '.png')); sheet.alpha_composite(im, ((i % 8) * 180, (i // 8) * 180))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(OUT, 'preview_templates.png'))
    print(len(T), 'templates ->', OUT)
