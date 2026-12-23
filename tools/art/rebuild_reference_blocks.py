"""Build editable Figma rectangle plans from the four supplied references.

PNGs are input references only. Every output mark is a solid-color rectangle;
neighboring cells of the same color are merged without changing the drawing.
"""
from pathlib import Path
import json
import math
from itertools import product
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out' / 'reference_blocks'
OUT.mkdir(exist_ok=True)
CELL = 3
NAMES = ['ref_entrance.png', 'ref_buttons.png', 'ref_nb_open_anim.png', 'ref_nb_page_turn.png']
SOURCES = [Image.open(ROOT / 'src' / n).convert('RGBA') for n in NAMES]
STATE = json.loads((ROOT / 'out' / 'figma_replacement_state.json').read_text(encoding='utf-8'))


RGB = np.array(list(product(range(0, 256, 17), repeat=3)), dtype=np.uint8)
HEX = [''.join(f'{int(v):02X}' for v in c) for c in RGB]


def grid(im, source):
    a = np.asarray(im)
    channels = np.rint(a[:, :, :3].astype(float) / 17).astype(np.int32)
    q = channels[:, :, 0] * 256 + channels[:, :, 1] * 16 + channels[:, :, 2]
    opacity = np.rint(a[:, :, 3].astype(float) / 17).astype(np.int32)
    q = q * 16 + opacity
    q[opacity == 0] = -1
    h, w = q.shape
    pad = np.full((math.ceil(h / CELL) * CELL, math.ceil(w / CELL) * CELL), -1, dtype=np.int32)
    pad[:h, :w] = q
    cells = pad.reshape(pad.shape[0] // CELL, CELL, pad.shape[1] // CELL, CELL).transpose(0, 2, 1, 3)
    flat = cells.reshape(-1, CELL * CELL)
    counts = (flat[:, :, None] == flat[:, None, :]).sum(axis=2)
    chosen = flat[np.arange(len(flat)), counts.argmax(axis=1)]
    return chosen.reshape(cells.shape[:2])


def rectangles(g):
    result, active = [], {}
    for y, row in enumerate(g):
        next_active = {}
        x = 0
        while x < len(row):
            color = int(row[x])
            end = x + 1
            while end < len(row) and row[end] == color:
                end += 1
            if color >= 0:
                key = (x, end - x, color)
                if key in active:
                    index = active[key]
                    result[index][3] += 1
                else:
                    index = len(result)
                    result.append([x, y, end - x, 1, color])
                next_active[key] = index
            x = end
        active = next_active
    return result


def add(name, target, parent, source, box, offset, scale, preview_group):
    im = SOURCES[source].crop(box)
    g = grid(im, source)
    rs = rectangles(g)
    item = dict(name=name, target=target, parent=parent, source=NAMES[source], sourceBox=box,
                offset=offset, scale=scale, cell=CELL, rectangles=rs, group=preview_group)
    ITEMS.append(item)
    rgba = np.zeros((*g.shape, 4), dtype=np.uint8)
    valid = g >= 0
    rgba[valid, :3] = RGB[g[valid] // 16]
    rgba[valid, 3] = (g[valid] % 16) * 17
    preview = Image.fromarray(rgba).resize((g.shape[1] * CELL, g.shape[0] * CELL), Image.Resampling.NEAREST)
    preview.save(OUT / (name + '.png'))
    return preview


ITEMS = []
add('entrance', '64:4', '64:3', 0, [0, 0, 2016, 864], [0, 0], 3104 / 2016, 'entrance')
boxes = json.loads((ROOT / 'out' / 'seg_buttons.json').read_text())
columns = [26, 276, 522, 769, 1016, 1262]
button_preview = Image.new('RGBA', (1664, 2176), (25, 23, 29, 255))
for i, child in enumerate(STATE['original']['targets'][1]['children']):
    row, col = divmod(i, 6)
    six = boxes[row * 6:row * 6 + 6]
    top, bottom = min(b[1] for b in six) - 8, max(b[3] for b in six) + 8
    p = add(child[1], child[0], '54:3', 1, [columns[col], top, columns[col] + 252, bottom], [0, 0], 1, 'buttons')
    button_preview.alpha_composite(p, (64 + columns[col], 64 + top))
button_preview.save(OUT / 'preview_buttons.png')

BOUNDS = [[77,97,384,473],[568,97,983,473],[1074,75,1505,473],[1585,36,1988,473],
          [75,497,477,936],[533,513,962,936],[1001,584,1478,936],[1496,584,2031,936]]
HINGES = [[145,421],[634,421],[1139,421],[1637,421],[164,885],[645,885],[1184,885],[1726,885]]
for kind, section_index in [('opening', 2), ('page_turn', 3)]:
    sheet = Image.new('RGBA', (2464, 1120), (25, 23, 29, 255))
    for i, child in enumerate(STATE['original']['targets'][section_index]['children']):
        x, y = (i % 4) * 512, (i // 4) * 512
        box = BOUNDS[i] if kind == 'opening' else [x, y, x + 512, y + 512]
        hinge = HINGES[i] if kind == 'opening' else [x + 256, y + 388]
        offset = [210 + (box[0] - hinge[0]) * .8, 400 + (box[1] - hinge[1]) * .8]
        p = add(child[1], child[0], STATE['original']['targets'][section_index]['id'], section_index,
                box, offset, .8, kind)
        p = p.resize((round(p.width * .8), round(p.height * .8)), Image.Resampling.NEAREST)
        sheet.alpha_composite(p, (round(64 + (i % 4) * 616 + offset[0]), round(64 + (i // 4) * 560 + offset[1])))
    sheet.save(OUT / ('preview_' + kind + '.png'))

manifest = dict(palette=HEX, sourceCellPixels=CELL, items=ITEMS)
(OUT / 'blocks.json').write_text(json.dumps(manifest, separators=(',', ':')), encoding='utf-8')
summary = dict(paletteColors=len(HEX), sourceCellPixels=CELL, rectangles=sum(len(x['rectangles']) for x in ITEMS),
               groups={g: sum(len(x['rectangles']) for x in ITEMS if x['group'] == g)
                       for g in ['entrance', 'buttons', 'opening', 'page_turn']}, assets=len(ITEMS))
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary))
