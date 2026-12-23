"""Second pass: cast expressions, full NPC sheets + portraits, avatars, extra bible scenes.

Writes atlas_extra_chars.png (page 1) and atlas_extra_scenes.png (page 3) with embedded manifests.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_assets as B  # noqa: E402
from trace import trace, PAL, KEYS, to_lab  # noqa: E402
from cleanup import clean, back_view, HAT_ROWS, LABS, DARK  # noqa: E402

S = 4
P1, P3 = '01 Characters & Portraits', '03 Rooms & UI'


def near(rgb, pool=None):
    t = to_lab(np.array([rgb], float))[0]
    return min(pool or [k for k in KEYS if k not in DARK], key=lambda k: ((LABS[k] - t) ** 2).sum())


# ------------------------------------------------------------- expressions
# eye boxes (x, y, w, h) in the traced 32x32 portrait, plus the fur colour around them
EYES = {'rowan': ([(15, 15, 2, 2), (22, 15, 2, 2)], 'x'), 'elias': ([(15, 16, 4, 3), (24, 16, 4, 3)], 'S'),
        'alden': ([(13, 15, 3, 3), (22, 15, 2, 3)], '6'), 'walter': ([(14, 15, 2, 2), (23, 15, 2, 2)], 'm'),
        'clara': ([(13, 17, 2, 2), (23, 17, 2, 2)], '6'), 'edgar': ([(15, 13, 2, 3)], 'Q')}
EXPR = ['neutral', 'think', 'surprised', 'concerned', 'determined', 'angry', 'sad']
GLASSES = {'elias', 'alden'}


def express(rows, key, e):
    g = [list(r) for r in rows]
    eyes, fur = EYES[key]
    ink = 'A'
    light = max((c for r in rows for c in r), key=lambda k: LABS[k][0])
    lift = 2 if key in GLASSES else 0

    def px(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            g[y][x] = c

    def brow(ex, ey, ew, inner_dy, outer_dy, left):
        xs = list(range(ex - 1, ex + ew + 1))
        for i, x in enumerate(xs):
            t = i / max(1, len(xs) - 1)
            t = t if left else 1 - t                       # 0 at outer end, 1 at inner end
            dy = round(outer_dy + (inner_dy - outer_dy) * t)
            px(x, ey - 2 - lift + dy, ink)
    for i, (ex, ey, ew, eh) in enumerate(eyes):
        left = i == 0 and len(eyes) > 1
        if e == 'think':
            for y in range(ey, ey + eh - 1):
                for x in range(ex, ex + ew):
                    if key not in GLASSES:
                        px(x, y, fur)
            if not left:
                brow(ex, ey, ew, -1, -1, left)
        elif e == 'surprised':
            for x in range(ex, ex + ew):
                px(x, ey - 1, ink)
            px(ex, ey - 1 if key not in GLASSES else ey, light)
            brow(ex, ey - 1, ew, -1, -1, left)
        elif e == 'concerned':
            brow(ex, ey, ew, -1, 0, left)
        elif e == 'sad':
            brow(ex, ey, ew, -1, 1, left)
            if key not in GLASSES:
                for x in range(ex, ex + ew):
                    px(x, ey, fur)
        elif e == 'angry':
            brow(ex, ey, ew, 1, -1, left)
            if key not in GLASSES:
                for x in range(ex, ex + ew):
                    px(x, ey, ink)
        elif e == 'determined':
            brow(ex, ey, ew, 0, 0, left)
            brow(ex, ey + 1, ew, 0, 0, left) if key not in GLASSES else None
    return [''.join(r) for r in g]


# -------------------------------------------------------------------- NPCs
NPC_BG = {'librarian_cat': (90, 70, 95), 'student_deer': (112, 52, 60), 'professor_fox': (95, 60, 45),
          'janitor_raccoon': (70, 92, 80), 'student_squirrel': (125, 70, 55), 'warden_wolf': (52, 70, 94),
          'clerk_beaver': (100, 80, 60), 'gardener_hedgehog': (69, 92, 80)}
HAT_ROWS.update({'professor_fox': 8, 'janitor_raccoon': 5, 'clerk_beaver': 5})


def npc_portrait(box, key):
    x0, y0, x1, y1 = box
    head = (x0 - 2, y0 - 2, x1 + 2, y0 + int((y1 - y0) * 0.62))
    rows = B.trim(B.native(B.BIBLE, head, 1.25))
    rows = B.trim(clean(['.' * (len(rows[0]) + 2)] + ['.' + r + '.' for r in rows] + ['.' * (len(rows[0]) + 2)]))
    bg = near(NPC_BG[key])
    hi = near(tuple(min(255, c + 30) for c in NPC_BG[key]))
    c = [[bg] * 32 for _ in range(32)]
    for y in range(32):
        if y % 6 == 2:
            c[y] = [hi] * 32
    h, w = len(rows), len(rows[0])
    if w > 30:
        rows = [r[(w - 30) // 2:(w - 30) // 2 + 30] for r in rows]
        w = 30
    if h > 30:
        rows = rows[:30]
        h = 30
    ox, oy = (32 - w) // 2, 32 - h - 1
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                c[oy + j][ox + i] = ch
    for i in range(32):
        c[0][i] = c[31][i] = c[i][0] = c[i][31] = 'A'
    return [''.join(r) for r in c]


def main():
    items_page1, items_page3 = [], []
    a1 = B.Atlas('extra_chars')
    secs1 = []

    def sec(lst, name, x, y, w, h):
        s = {'name': name, 'x': x, 'y': y, 'w': w, 'h': h, 'items': []}
        lst.append(s)
        return s
    pc, padp = 32 * 3 * S, 64
    # cast portraits (replace the neutral-only sections, same positions)
    portraits = {}
    for ci, key in enumerate(B.PORT_IDX):
        if key == 'fox':
            continue
        base = trace(B.SHEET, B.SHEET_BOXES[B.PORT_IDX[key]], 32, 32)
        s = sec(secs1, f'{B.CHAR_NAME[key]} — portraits 96×96', 0, 3000 + ci * 632, padp * 2 + 10 * (pc + 32), pc + 2 * padp)
        for j, e in enumerate(EXPR):
            r = express(base, key, e)
            nm = f'portrait_{key}_{e}'
            ax, ay = a1.add(nm, r)
            s['items'].append([nm, 'x', ax, ay, 32, 32, 3 * S, padp + j * (pc + 32), padp])
            B.save_png(nm, r, 3)
        portraits[key] = base
    # NPC full sheets
    order = ['idle_00', 'idle_01', 'walk_00', 'walk_01', 'walk_02', 'walk_03']
    cw, chh, gap = 32 * S, 48 * S, 48
    sw, sh = padp * 2 + 6 * cw + 6 * gap, padp * 2 + 4 * chh + 3 * gap
    npc_ports = {}
    for j, (b, key) in enumerate(zip(B.NPC_BOXES, B.NPC_NAMES)):
        front = clean(B.place(B.native(B.BIBLE, B.pad(b, 2), 1.6), 32, 48))
        fr = B.frames_for(front, {'A', 'B', 'C'}, key)
        s = sec(secs1, f'NPC — {key.replace("_", " ")} — npc_{key}', (j % 4) * (sw + 200), 7600 + (j // 4) * (sh + 200), sw, sh)
        for ri, d in enumerate(('down', 'left', 'right', 'up')):
            for col, o in enumerate(order):
                m, f = o.split('_')
                nm = f'npc_{key}_{m}_{d}_{f}'
                r = fr[f'{m}_{d}_{f}']
                ax, ay = a1.add(nm, r)
                s['items'].append([nm, 'x', ax, ay, 32, 48, S, padp + col * (cw + gap) + (gap if col >= 2 else 0), padp + ri * (chh + gap)])
                B.save_png(nm, r)
        npc_ports[key] = npc_portrait(b, key)
    # NPC portraits
    s = sec(secs1, 'NPC portraits 96×96', 0, 10300, padp * 2 + 8 * (pc + 32), pc + 2 * padp)
    for j, (key, r) in enumerate(npc_ports.items()):
        nm = f'portrait_npc_{key}'
        ax, ay = a1.add(nm, r)
        s['items'].append([nm, 'x', ax, ay, 32, 32, 3 * S, padp + j * (pc + 32), padp])
        B.save_png(nm, r, 3)
    # avatars 32x32 (cast + NPCs)
    fox_port = trace(B.BIBLE, B.FACE_BOXES[0], 32, 32)
    avatars = {'fox': fox_port, **portraits, **{f'npc_{k}': v for k, v in npc_ports.items()}}
    s = sec(secs1, 'Avatars 32×32 (notebook, map, accusation)', 0, 11000, padp * 2 + 15 * (32 * S + 32), 32 * S + 2 * padp)
    for j, (key, r) in enumerate(avatars.items()):
        nm = f'avatar_{key}'
        ax, ay = a1.add(nm, r)
        s['items'].append([nm, 'x', ax, ay, 32, 32, S, padp + j * (32 * S + 32), padp])
        B.save_png(nm, r)
    p = a1.write({'page': P1, 'sections': secs1})
    print('wrote', p, a1.y + a1.rowh)

    # extra scenes (page 3)
    a3 = B.Atlas('extra_scenes', width=1024)
    secs3 = []
    LOC = {'University Entrance': (239, 606, 398, 703), 'Administration Office': (915, 606, 1050, 703)}
    SB = [((1216, 599, 1318, 665), '1 · The Report'), ((1324, 599, 1426, 665), '2 · Investigate the Office'),
          ((1432, 599, 1530, 665), '3 · Question Suspects'), ((1216, 712, 1318, 790), '4 · Find Contradictions'),
          ((1324, 712, 1426, 790), '5 · Confrontation'), ((1432, 712, 1530, 790), '6 · Resolution')]
    y = 4600
    for i, (nm, b) in enumerate(LOC.items()):
        w, h = b[2] - b[0], b[3] - b[1]
        r = trace(B.BIBLE, b, w, h)
        ax, ay = a3.add('scene_' + nm, r)
        s = sec(secs3, 'Scene — ' + nm, i * 3400, y, w * 16 + 128, h * 16 + 128)
        s['items'].append(['scene_' + nm, 'x', ax, ay, w, h, 16, 64, 64])
        B.save_png('scene_' + nm.replace(' ', '_'), r)
    cov = (0, 0, 300, 455)
    r = trace(B.BIBLE, cov, 200, 303)
    ax, ay = a3.add('keyart_title_cover', r)
    s = sec(secs3, 'Title key art (art bible cover)', 0, 6400, 200 * 8 + 128, 303 * 8 + 128)
    s['items'].append(['keyart_title_cover', 'x', ax, ay, 200, 303, 8, 64, 64])
    B.save_png('keyart_title_cover', r)
    s = sec(secs3, 'Storyboard — Original 001 key scenes', 1900, 6400, 3 * (102 * 12 + 64) + 128, 2 * (78 * 12 + 64) + 128)
    for j, (b, nm) in enumerate(SB):
        w, h = b[2] - b[0], b[3] - b[1]
        r = trace(B.BIBLE, b, w, h)
        ax, ay = a3.add('story_' + nm, r)
        s['items'].append(['story_' + nm, 'x', ax, ay, w, h, 12, 64 + (j % 3) * (102 * 12 + 64), 64 + (j // 3) * (78 * 12 + 64)])
        B.save_png('story_' + str(j + 1), r)
    p = a3.write({'page': P3, 'sections': secs3})
    print('wrote', p)


if __name__ == '__main__':
    main()
