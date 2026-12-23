"""Trace every asset from the supplied concept PNGs and pack Figma upload atlases.

Outputs (art/out/):
  png/<name>.png       engine-ready RGBA sprites (1 game px = 1 px)
  atlas_<id>.png       indexed stored-deflate atlases for the Figma builder
  manifest.json        what to build where in Figma
  preview_*.png        contact sheets for review
"""
import json
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace import trace, render, PAL, KEYS  # noqa: E402
from pngio import write_indexed  # noqa: E402
from cleanup import clean, back_view  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project root (tools/art/..)
OUT = os.path.join(ROOT, 'tools', 'art', 'out')
SHEET = os.path.join(ROOT, 'reference', 'art-bible', 'Detective Game Pixel Art Asset Sheet.png')
BIBLE = os.path.join(ROOT, 'reference', 'art-bible', 'Case Closed_ Ashford University Art Bible-2.png')
ROOMS = os.path.join(ROOT, 'reference', 'art-bible', 'University Archives_ Six Pixel-Art Rooms-1.png')
IDX = {k: i + 1 for i, k in enumerate(KEYS)}

# ------------------------------------------------------------ sources
SHEET_BOXES = [(77, 25, 248, 295), (303, 10, 466, 294), (907, 10, 1091, 295), (1123, 4, 1262, 295), (505, 46, 672, 295),
               (698, 43, 882, 295), (1299, 47, 1478, 295), (51, 307, 256, 496), (274, 307, 466, 497), (482, 307, 673, 496),
               (688, 307, 880, 496), (896, 307, 1091, 496), (1107, 307, 1289, 496), (1305, 307, 1494, 496),
               (193, 506, 333, 661), (18, 517, 179, 661), (345, 520, 473, 661), (486, 525, 676, 661), (684, 532, 765, 662),
               (776, 536, 936, 659), (948, 551, 1066, 659), (1078, 537, 1144, 656), (1151, 536, 1249, 652), (1345, 546, 1414, 652),
               (1422, 520, 1520, 648), (1261, 571, 1332, 652), (32, 672, 111, 806), (131, 679, 257, 805), (274, 668, 389, 805),
               (407, 668, 517, 806), (650, 670, 820, 806), (921, 689, 1011, 795), (1013, 686, 1076, 775), (1081, 664, 1155, 803),
               (1170, 679, 1303, 790), (1311, 685, 1400, 789), (1416, 656, 1510, 805), (527, 693, 633, 806), (832, 697, 919, 795),
               (287, 808, 413, 936), (16, 814, 123, 934), (142, 814, 270, 934), (431, 810, 518, 928), (539, 825, 637, 921),
               (653, 822, 754, 921), (773, 818, 886, 930), (905, 818, 1010, 932), (1026, 818, 1138, 931), (1155, 818, 1267, 931),
               (1280, 819, 1392, 932), (1405, 817, 1520, 931), (32, 942, 160, 1021), (186, 942, 277, 1021), (314, 943, 412, 1018),
               (442, 947, 528, 1015), (553, 939, 705, 1024), (731, 938, 819, 1024), (846, 944, 960, 1021), (995, 939, 1111, 1021),
               (1136, 941, 1220, 1024), (1244, 944, 1361, 1024), (1388, 941, 1501, 1021)]
CHAR_IDX = {'fox': 0, 'rowan': 1, 'walter': 2, 'clara': 3, 'elias': 4, 'alden': 5, 'edgar': 6}
CHAR_NAME = {'fox': 'The Detective', 'rowan': 'Inspector Rowan', 'elias': 'Elias Voss', 'alden': 'Prof. Alden',
             'walter': 'Walter', 'clara': 'Clara', 'edgar': 'Edgar'}
PORT_IDX = {'fox': 7, 'rowan': 8, 'elias': 9, 'alden': 10, 'walter': 11, 'clara': 12, 'edgar': 13}
PROPS = {15: 'prop_bookshelf', 14: 'prop_bookcase_carved', 16: 'prop_archive_shelf', 17: 'prop_desk_with_lamp',
         18: 'prop_chair_office', 19: 'prop_desk_small', 20: 'prop_table_round', 21: 'prop_chair_wood',
         22: 'prop_armchair_green', 25: 'prop_stool_red', 23: 'prop_globe', 24: 'prop_plant',
         26: 'prop_filing_cabinet', 27: 'prop_card_catalogue', 28: 'prop_cabinet_glass', 29: 'prop_wardrobe',
         37: 'prop_book_cart', 30: 'prop_monitor_bank', 38: 'prop_banker_lamp', 31: 'prop_desk_lamp_brass',
         32: 'prop_wall_lantern', 33: 'prop_floor_lamp', 34: 'prop_noticeboard', 35: 'prop_framed_document',
         36: 'prop_grandfather_clock'}
ARCH = {40: 'door_wood', 41: 'door_double_glass', 39: 'door_arch_stone', 42: 'window_arch', 43: 'window_square',
        44: 'window_round'}
TILES = {45: 'tile_wall_plaster_wainscot', 46: 'tile_wall_brick', 47: 'tile_wallpaper_green', 48: 'tile_carpet_red',
         49: 'tile_floor_checker', 50: 'tile_floor_parquet'}
EVID = {51: 'ev_book_open', 52: 'ev_page', 53: 'ev_letter_sealed', 54: 'ev_envelope_airmail', 55: 'ev_visitor_register',
        56: 'ev_keyring', 57: 'ev_folder', 58: 'ev_photograph', 59: 'ev_journal', 60: 'ev_scroll_records',
        61: 'ev_photographs'}
FACE_BOXES = [(1084, 30, 1162, 106), (1176, 30, 1254, 106), (1266, 30, 1344, 106), (1358, 30, 1435, 106),
              (1447, 30, 1525, 106), (1084, 128, 1162, 204), (1176, 128, 1254, 204), (1266, 129, 1344, 205),
              (1358, 128, 1435, 204), (1448, 129, 1526, 205)]
FACE_NAMES = ['neutral', 'think', 'surprised', 'concerned', 'determined', 'smirk', 'doubtful', 'angry', 'sad', 'resolute']
NPC_BOXES = [(1082, 284, 1122, 339), (1138, 278, 1175, 339), (1188, 281, 1237, 339), (1248, 282, 1297, 339),
             (1308, 281, 1353, 339), (1365, 279, 1410, 339), (1420, 283, 1465, 339), (1475, 282, 1525, 339)]
NPC_NAMES = ['librarian_cat', 'student_deer', 'professor_fox', 'janitor_raccoon', 'student_squirrel', 'warden_wolf',
             'clerk_beaver', 'gardener_hedgehog']
ACT_BOXES = [(669, 252, 701, 288), (739, 252, 772, 288), (808, 252, 841, 287), (873, 252, 906, 288), (933, 252, 965, 288),
             (993, 252, 1026, 288), (669, 329, 719, 371), (735, 337, 773, 368), (793, 334, 834, 368), (857, 323, 908, 370),
             (926, 322, 965, 370), (995, 333, 1034, 371)]
ACT_NAMES = ['idle', 'walk', 'interact', 'examine', 'talk', 'think', 'surprised', 'writing', 'reading', 'investigate',
             'present', 'sit']
BIBLE_EV = [((1131, 443, 1173, 490), 'ev_manuscript_bound'), ((1190, 443, 1233, 490), 'ev_safety_report'),
            ((1249, 443, 1293, 490), 'ev_correspondence_burnt'), ((1308, 447, 1361, 486), 'ev_letter_wax_seal'),
            ((1377, 440, 1439, 492), 'ev_photo_ashford_1987'), ((1459, 440, 1516, 491), 'ev_keys_brass'),
            ((1132, 500, 1171, 540), 'ev_ink_bottle'), ((1191, 498, 1234, 548), 'ev_quill'),
            ((1247, 499, 1290, 547), 'ev_archive_tag'), ((1308, 498, 1351, 548), 'ev_records_ledger'),
            ((1367, 499, 1413, 548), 'ev_page_xiii'), ((1426, 499, 1468, 547), 'ev_restricted_request'),
            ((1477, 502, 1519, 544), 'ev_note_stamped')]
ROOM_BOXES = {'Library — Main Hall': (24, 34, 768, 313), 'Security Room': (821, 32, 1510, 313),
              "Archivist's Office": (24, 368, 768, 640), 'Restricted Archive': (821, 366, 1510, 636),
              'Old Records Annex': (24, 683, 768, 1002), 'Corridor & Entrance': (821, 683, 1510, 1002)}

PS_SHEET = 6.15


def pad(b, p=4):
    return (b[0] - p, b[1] - p, b[2] + p, b[3] + p)


def native(path, box, ps, cutout=True, tol=6.0, edge=None):
    w = max(1, round((box[2] - box[0]) / ps))
    h = max(1, round((box[3] - box[1]) / ps))
    if cutout and edge is None:
        edge = (4.0, 3) if path == SHEET else (5.0, 2)
    return trace(path, box, w, h, cutout=False, edge=edge if cutout else None)


def trim(rows):
    ys = [y for y, r in enumerate(rows) if r.strip('.')]
    if not ys:
        return rows
    xs = [x for r in rows for x, c in enumerate(r) if c != '.']
    x0, x1 = min(xs), max(xs)
    return [r[x0:x1 + 1] for r in rows[ys[0]:ys[-1] + 1]]


def place(rows, cw, ch, anchor='bottom'):
    rows = trim(rows)
    h, w = len(rows), len(rows[0])
    if w > cw or h > ch:
        raise ValueError((w, h, cw, ch))
    g = [['.'] * cw for _ in range(ch)]
    ox = (cw - w) // 2
    oy = ch - h - 1 if anchor == 'bottom' else (ch - h) // 2
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            g[y + oy][x + ox] = c
    return [''.join(r) for r in g]


# ---------------------------------------------------------- derivation
def grid(rows):
    return [list(r) for r in rows]


def rows_of(g):
    return [''.join(r) for r in g]


def bounds(g):
    ys = [y for y, r in enumerate(g) if any(c != '.' for c in r)]
    xs = [x for r in g for x, c in enumerate(r) if c != '.']
    return min(xs), ys[0], max(xs), ys[-1]


def is_line(c):
    return c in OUTLINE


OUTLINE = set()


def mode_fill(g, y0, y1, outline):
    """Per row, recolour interior pixels with the row's dominant interior colour.
    Only dark pixels touching transparency count as outline; eyes etc. are interior."""
    H, W = len(g), len(g[0])
    edge = lambda x, y: g[y][x] in outline and any(
        not (0 <= xx < W and 0 <= yy < H) or g[yy][xx] == '.' for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for y in range(y0, y1):
        line = [x for x in range(W) if g[y][x] != '.' and not edge(x, y)]
        cnt = {}
        for x in line:
            if g[y][x] not in outline:
                cnt[g[y][x]] = cnt.get(g[y][x], 0) + 1
        if not cnt:
            continue
        m = max(cnt, key=cnt.get)
        for x in line:
            g[y][x] = m
    return
    for y in range(y0, y1):
        cnt = {}
        for c in g[y]:
            if c != '.' and c not in outline:
                cnt[c] = cnt.get(c, 0) + 1
        if not cnt:
            continue
        m = max(cnt, key=cnt.get)
        for x, c in enumerate(g[y]):
            if c != '.' and c not in outline:
                g[y][x] = m


def back_fill(g, top, head_bot, leg_top, outline):
    H, W = len(g), len(g[0])
    edge = lambda x, y: g[y][x] in outline and any(
        not (0 <= xx < W and 0 <= yy < H) or g[yy][xx] == '.' for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    def interior(y0, y1):
        return [(x, y) for y in range(y0, y1) for x in range(W) if g[y][x] != '.' and not edge(x, y)]
    def mode(px):
        cnt = {}
        for x, y in px:
            c = g[y][x]
            if c not in outline:
                cnt[c] = cnt.get(c, 0) + 1
        return max(cnt, key=cnt.get) if cnt else None
    head = interior(top, head_bot)
    near_edge = lambda x, y: any(0 <= x + d < W and (g[y][x + d] == '.' or edge(x + d, y)) for d in (-3, -2, -1, 1, 2, 3))
    fur = mode([(x, y) for x, y in head if y >= top + (head_bot - top) * 0.45 and near_edge(x, y)]) or \
        mode([(x, y) for x, y in head if y >= top + (head_bot - top) * 0.45])
    rowm = {y: mode([(x, yy) for x, yy in head if yy == y]) for y in range(top, head_bot)}
    for x, y in head:
        keep = y < top + (head_bot - top) * 0.45 and rowm[y] and rowm[y] != fur
        g[y][x] = rowm[y] if keep else fur
    body = interior(head_bot, leg_top)
    coat = mode(body)
    for x, y in body:
        g[y][x] = coat
    # centre seam and darker shoulder line for readability
    xs = [x for x, y in body]
    if xs:
        cx = (min(xs) + max(xs)) // 2
        dark = sorted(outline)[-1]
        for x, y in body:
            if x == cx and y > head_bot + 2:
                g[y][x] = dark


def shift_region(g, x0, x1, y0, y1, dx, dy):
    src = [r[:] for r in g]
    for y in range(y0, y1):
        for x in range(x0, x1):
            g[y][x] = '.'
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = src[y][x]
            if c != '.':
                nx, ny = x + dx, y + dy
                if 0 <= nx < len(g[0]) and 0 <= ny < len(g):
                    g[ny][nx] = c


def frames_for(front, outline, key=None):
    """Build idle/walk frames for 4 directions from a traced 3/4 front sprite."""
    H = len(front)
    bx0, by0, bx1, by1 = bounds(grid(front))
    cx = (bx0 + bx1 + 1) // 2
    leg_top = by1 - 6
    head_bot = by0 + int((by1 - by0) * 0.5)
    out = {}

    def walk(base, f, side):
        g = grid(base)
        if f in (0, 2):
            # contact: body sinks 1px, one leg steps
            body = [r[:] for r in g]
            for y in range(H - 1, 0, -1):
                if y < leg_top + 1:
                    g[y] = body[y - 1][:]
            g[0] = ['.'] * len(g[0])
            if side:
                shift_region(g, bx0, cx, leg_top, by1 + 1, -1 if f == 0 else 1, 0)
                shift_region(g, cx, bx1 + 1, leg_top, by1 + 1, 1 if f == 0 else -1, 0)
            else:
                lx0, lx1 = (bx0, cx) if f == 0 else (cx, bx1 + 1)
                shift_region(g, lx0, lx1, leg_top, by1 + 1, 0, -1)
        return rows_of(g)

    def idle(base, f):
        if f == 0:
            return base
        g = grid(base)
        body = [r[:] for r in g]
        for y in range(H - 1, 0, -1):
            if y < leg_top - 2:
                g[y] = body[y - 1][:]
        g[0] = ['.'] * len(g[0])
        # the gap row under the shifted area keeps the old pixels: fine at 1px
        return rows_of(g)

    back = back_view(front, key)
    side = front
    for d, base, is_side in (('down', front, False), ('right', side, True), ('up', back, False)):
        for f in range(2):
            out[f'idle_{d}_{f:02d}'] = idle(base, f)
        for f in range(4):
            out[f'walk_{d}_{f:02d}'] = walk(base, f, is_side)
    for k in list(out):
        if '_right_' in k:
            out[k.replace('_right_', '_left_')] = [r[::-1] for r in out[k]]
    return out


# ------------------------------------------------------------- export
def save_png(name, rows, scale=1):
    os.makedirs(os.path.join(OUT, 'png'), exist_ok=True)
    render(rows, scale).save(os.path.join(OUT, 'png', name + '.png'))


class Atlas:
    def __init__(self, aid, width=1024):
        self.id, self.W = aid, width
        self.items = []
        self.x = self.y = self.rowh = 0

    def add(self, name, rows):
        h, w = len(rows), len(rows[0])
        if self.x + w > self.W:
            self.x, self.y, self.rowh = 0, self.y + self.rowh + 1, 0
        self.items.append((name, self.x, self.y, rows))
        self.x += w + 1
        self.rowh = max(self.rowh, h)
        return (self.x - w - 1, self.y)

    def write(self, meta=None):
        H = self.y + self.rowh + 1
        buf = np.zeros((H, self.W), np.uint8)
        for _, x, y, rows in self.items:
            for j, r in enumerate(rows):
                for i, c in enumerate(r):
                    if c != '.':
                        buf[y + j, x + i] = IDX[c]
        pal = [(0, 0, 0)] + [tuple(int(PAL[k][i:i + 2], 16) for i in (0, 2, 4)) for k in KEYS]
        path = os.path.join(OUT, f'atlas_{self.id}.png')
        write_indexed(path, self.W, H, [buf[y] for y in range(H)], pal, json.dumps(meta, separators=(',', ':')) if meta else None)
        return path


def main():
    os.makedirs(OUT, exist_ok=True)
    man = {'palette': PAL, 'pages': {}}
    sec = lambda page, name, x, y, w, h: man['pages'].setdefault(page, []).append(
        {'name': name, 'x': x, 'y': y, 'w': w, 'h': h, 'items': []}) or man['pages'][page][-1]
    S = 4
    previews = {}

    # ---------------- page 1: characters, NPCs, portraits
    P1 = '01 Characters & Portraits'
    a1 = Atlas('chars')
    outline = {'A', 'B', 'C'}  # three darkest palette entries act as line colours
    order = ['idle_00', 'idle_01', 'walk_00', 'walk_01', 'walk_02', 'walk_03']
    cw, chh, gap, padp = 32 * S, 48 * S, 48, 64
    sw, sh = padp * 2 + 6 * cw + 6 * gap, padp * 2 + 4 * chh + 3 * gap
    for ci, key in enumerate(CHAR_IDX):
        rows = native(SHEET, pad(SHEET_BOXES[CHAR_IDX[key]]), PS_SHEET, tol={'edgar': 3.0, 'rowan': 2.5, 'walter': 3.0}.get(key, 6.0))
        front = clean(place(rows, 32, 48))
        fr = frames_for(front, outline, key)
        s = sec(P1, f'{CHAR_NAME[key]} — char_{key}', (ci % 4) * (sw + 200), (ci // 4) * (sh + 200), sw, sh)
        for ri, d in enumerate(('down', 'left', 'right', 'up')):
            for col, o in enumerate(order):
                m, f = o.split('_')
                nm = f'char_{key}_{m}_{d}_{f}'
                r = fr[f'{m}_{d}_{f}']
                ax, ay = a1.add(nm, r)
                s['items'].append([nm, 'chars', ax, ay, 32, 48, S, padp + col * (cw + gap) + (gap if col >= 2 else 0),
                                   padp + ri * (chh + gap)])
                save_png(nm, r)
        previews.setdefault('chars', []).append(fr['idle_down_00'])
        previews.setdefault('chars', []).append(fr['idle_up_00'])
    # fox action poses + NPCs
    s = sec(P1, 'Fox — action poses (art bible §03)', 3 * (sw + 200), 1 * (sh + 200), sw, 2 * (chh + gap) + 2 * padp)
    for j, (b, n) in enumerate(zip(ACT_BOXES, ACT_NAMES)):
        rows = native(BIBLE, pad(b, 2), 1.15, tol=7)
        r = clean(place(rows, 48, 48))
        nm = f'char_fox_action_{n}'
        ax, ay = a1.add(nm, r)
        s['items'].append([nm, 'chars', ax, ay, 48, 48, S, padp + (j % 6) * (48 * S + 32), padp + (j // 6) * (48 * S + gap)])
        save_png(nm, r)
        previews.setdefault('acts', []).append(r)
    npc_y = 2 * (sh + 200)
    s = sec(P1, 'Supporting NPCs (art bible §05)', 0, npc_y, padp * 2 + 8 * (cw + gap), chh + 2 * padp)
    for j, (b, n) in enumerate(zip(NPC_BOXES, NPC_NAMES)):
        rows = native(BIBLE, pad(b, 2), 1.6, tol=7)
        r = clean(place(rows, 32, 48))
        nm = f'npc_{n}_idle_down_00'
        ax, ay = a1.add(nm, r)
        s['items'].append([nm, 'chars', ax, ay, 32, 48, S, padp + j * (cw + gap), padp])
        save_png(nm, r)
        previews.setdefault('npcs', []).append(r)
    # portraits: traced 32x32 at 3x (96x96); fox gets the 10 bible expressions
    PY = npc_y + chh + 2 * padp + 200
    pc = 32 * 3 * S
    for ci, key in enumerate(PORT_IDX):
        exprs = [('neutral', native(SHEET, SHEET_BOXES[PORT_IDX[key]], 1, cutout=False))]
        if key == 'fox':
            exprs = [(n, None) for n in FACE_NAMES]
        n_ex = len(exprs)
        s = sec(P1, f'{CHAR_NAME[key]} — portraits 96×96', 0, PY, padp * 2 + 10 * (pc + 32), pc + 2 * padp)
        PY += pc + 2 * padp + 120
        for j, (e, _) in enumerate(exprs):
            if key == 'fox':
                r = trace(BIBLE, FACE_BOXES[j], 32, 32)
            else:
                r = trace(SHEET, SHEET_BOXES[PORT_IDX[key]], 32, 32)
            nm = f'portrait_{key}_{e}'
            ax, ay = a1.add(nm, r)
            s['items'].append([nm, 'chars', ax, ay, 32, 32, 3 * S, padp + j * (pc + 32), padp])
            save_png(nm, r, 3)
            previews.setdefault('ports', []).append(r)
    p = a1.write({'page': P1, 'sections': man['pages'][P1]})
    man['atlases'] = {'chars': os.path.basename(p)}

    # ---------------- page 2: environment & evidence
    P2 = '02 Environment & Evidence'
    a2 = Atlas('env')
    y0 = 0
    for title, table, mode in (('Props & furniture — traced from asset sheet', PROPS, 'native'),
                               ('Architecture — doors & windows', ARCH, 'native'),
                               ('Tiles — 32×32', TILES, 'tile'),
                               ('Evidence & investigation items', EVID, 'native')):
        items, x, y, rowh, maxw = [], 64, 64, 0, 3000
        entries = list(table.items())
        if table is EVID:
            entries += [(('bible', bx), nm) for bx, nm in BIBLE_EV]
        for idx, nm in entries:
            if isinstance(idx, tuple):
                r = trim(clean(['.' + x + '.' for x in [''] + trim(native(BIBLE, pad(idx[1], 2), 1.35, tol=7))]))
            elif mode == 'tile':
                b = SHEET_BOXES[idx]
                r = trace(SHEET, (b[0] + 6, b[1] + 6, b[2] - 6, b[3] - 6), 32, 32)
            else:
                t0 = trim(native(SHEET, pad(SHEET_BOXES[idx], 3), PS_SHEET * 0.5))
                w0 = len(t0[0])
                r = trim(clean(['.' * (w0 + 2)] + ['.' + x + '.' for x in t0] + ['.' * (w0 + 2)]))
            w, h = len(r[0]) * S, len(r) * S
            if x + w > maxw:
                x, y, rowh = 64, y + rowh + 64, 0
            ax, ay = a2.add(nm, r)
            items.append([nm, 'env', ax, ay, len(r[0]), len(r), S, x, y])
            save_png(nm, r)
            previews.setdefault('env', []).append(r)
            x += w + 64
            rowh = max(rowh, h)
        s = sec(P2, title, 0, y0, maxw + 64, y + rowh + 64)
        s['items'] = items
        y0 += y + rowh + 64 + 160
    p = a2.write({'page': P2, 'sections': man['pages'][P2]})
    man['atlases']['env'] = os.path.basename(p)

    # ---------------- page 3: rooms (one atlas per room)
    P3 = '03 Rooms & UI'
    for i, (nm, b) in enumerate(ROOM_BOXES.items()):
        w, h = round((b[2] - b[0]) / 2), round((b[3] - b[1]) / 2)
        r = trace(ROOMS, b, w, h)
        a = Atlas(f'room{i}', width=w + 1)
        ax, ay = a.add(nm, r)
        s = sec(P3, 'Scene — ' + nm, (i % 2) * (380 * S + 400), (i // 2) * (170 * S + 400), w * S + 128, h * S + 128)
        s['items'].append(['scene_' + nm, f'room{i}', ax, ay, w, h, S, 64, 64])
        p = a.write({'page': P3, 'sections': [s]})
        man['atlases'][f'room{i}'] = os.path.basename(p)
        save_png('scene_' + nm.replace("'", '').replace(' ', '_').replace('—', '-').replace('&', 'and'), r)
        previews.setdefault('rooms', []).append(r)
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=0)

    # contact sheets
    for k, items in previews.items():
        cw_ = max(len(r[0]) for r in items) + 2
        ch_ = max(len(r) for r in items) + 2
        cols = 2 if k == 'rooms' else 10
        sc = 2 if k == 'rooms' else 4
        im = Image.new('RGBA', (cw_ * cols * sc, ch_ * ((len(items) + cols - 1) // cols) * sc), (40, 34, 46, 255))
        for j, r in enumerate(items):
            im.alpha_composite(render(r, sc), ((j % cols) * cw_ * sc, (j // cols) * ch_ * sc))
        im.save(os.path.join(OUT, f'preview_{k}.png'))
    print('ok', {k: len(v) for k, v in previews.items()})


if __name__ == '__main__':
    main()
