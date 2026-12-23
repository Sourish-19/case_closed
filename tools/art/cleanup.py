"""Sprite cleanup and back-view construction for traced characters."""
import numpy as np
from trace import PAL, KEYS, to_lab

LABS = {k: to_lab(np.array([[int(PAL[k][i:i + 2], 16) for i in (0, 2, 4)]], float))[0] for k in KEYS}
LINE = 'A'
DARK = {k for k in KEYS if LABS[k][0] < 6}
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def G(rows):
    return [list(r) for r in rows]


def R(g):
    return [''.join(r) for r in g]


def at(g, x, y):
    return g[y][x] if 0 <= y < len(g) and 0 <= x < len(g[0]) else '.'


def tone(c, dl):
    """Nearest palette colour to c shifted dl in lightness, keeping hue."""
    t = LABS[c] + np.array([dl, 0, 0])
    best = min((k for k in KEYS if k not in DARK), key=lambda k: ((LABS[k] - t) ** 2).sum())
    return best


def fill_holes(g):
    """Transparent pockets not connected to the border become the surrounding colour."""
    H, W = len(g), len(g[0])
    ext = set()
    st = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
    st = [p for p in st if g[p[1]][p[0]] == '.']
    ext.update(st)
    while st:
        x, y = st.pop()
        for dx, dy in N4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in ext and g[ny][nx] == '.':
                ext.add((nx, ny))
                st.append((nx, ny))
    for _ in range(4):
        for y in range(H):
            for x in range(W):
                if g[y][x] == '.' and (x, y) not in ext:
                    nb = [at(g, x + dx, y + dy) for dx, dy in N8 if at(g, x + dx, y + dy) != '.']
                    if nb:
                        g[y][x] = max(set(nb), key=nb.count)


def clean(rows, keep_rare=2):
    g = G(rows)
    H, W = len(g), len(g[0])
    fill_holes(g)
    # 1. specks outside the outline: light pixels on the silhouette edge with almost no light neighbours
    for _ in range(3):
        rm = []
        for y in range(H):
            for x in range(W):
                c = g[y][x]
                if c == '.' or c in DARK:
                    continue
                if any(at(g, x + dx, y + dy) == '.' for dx, dy in N4):
                    light = sum(1 for dx, dy in N8 if at(g, x + dx, y + dy) not in DARK and at(g, x + dx, y + dy) != '.')
                    if light <= 1:
                        rm.append((x, y))
        for x, y in rm:
            g[y][x] = '.'
    # 2. peel the ragged outer dark layer (twice), and dark specks with no light neighbour
    for _ in range(2):
        rm = [(x, y) for y in range(H) for x in range(W) if g[y][x] in DARK and any(at(g, x + dx, y + dy) == '.' for dx, dy in N4)]
        for x, y in rm:
            g[y][x] = '.'
    for _ in range(2):
        rm = [(x, y) for y in range(H) for x in range(W) if g[y][x] in DARK
              and not any(at(g, x + dx, y + dy) not in DARK and at(g, x + dx, y + dy) != '.' for dx, dy in N8)]
        for x, y in rm:
            g[y][x] = '.'
    # 3. rare colours -> nearest common colour (removes blotchy noise)
    cnt = {}
    for r in g:
        for c in r:
            if c != '.':
                cnt[c] = cnt.get(c, 0) + 1
    common = [k for k, n in cnt.items() if n > keep_rare]
    remap = {}
    for k, n in cnt.items():
        if n <= keep_rare:
            pool = [c for c in common if (c in DARK) == (k in DARK)] or common
            remap[k] = min(pool, key=lambda c: ((LABS[c] - LABS[k]) ** 2).sum())
    for y in range(H):
        for x in range(W):
            if g[y][x] in remap:
                g[y][x] = remap[g[y][x]]
    # 4. isolated pixels -> local majority
    src = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            c = src[y][x]
            if c == '.':
                continue
            nb = [at(src, x + dx, y + dy) for dx, dy in N4]
            if c not in nb:
                opts = [n for n in nb if n != '.']
                if len(opts) == 4:
                    best = max(set(opts), key=opts.count)
                    if opts.count(best) >= 3:
                        g[y][x] = best
    # 5. fresh 1px outline
    add = [(x, y) for y in range(H) for x in range(W) if g[y][x] == '.' and any(
        at(g, x + dx, y + dy) not in ('.',) for dx, dy in N4)]
    for x, y in add:
        g[y][x] = LINE
    return R(g)


def regions(g, y0, y1):
    """Connected light regions (4-neighbour) between dark lines within rows y0..y1."""
    H, W = len(g), len(g[0])
    lab = {}
    out = []
    for y in range(y0, y1):
        for x in range(W):
            if (x, y) in lab or g[y][x] == '.' or g[y][x] in DARK:
                continue
            stack, reg = [(x, y)], []
            lab[(x, y)] = len(out)
            while stack:
                px, py = stack.pop()
                reg.append((px, py))
                for dx, dy in N4:
                    nx, ny = px + dx, py + dy
                    if y0 <= ny < y1 and 0 <= nx < W and (nx, ny) not in lab and g[ny][nx] != '.' and g[ny][nx] not in DARK:
                        lab[(nx, ny)] = len(out)
                        stack.append((nx, ny))
            out.append(reg)
    return out


def mode(g, pts):
    cnt = {}
    for x, y in pts:
        cnt[g[y][x]] = cnt.get(g[y][x], 0) + 1
    return max(cnt, key=cnt.get) if cnt else None


HAT_ROWS = {'fox': 12, 'walter': 10}
HEAD_FRAC = {'clara': 0.56}
FUR_HINT = {'alden': (129, 86, 56), 'janitor_raccoon': (108, 102, 104), 'librarian_cat': (122, 92, 70), 'professor_fox': (190, 100, 50), 'student_squirrel': (176, 96, 52), 'clerk_beaver': (120, 78, 48)}
COAT_HINT = {'clara': (112, 52, 60), 'librarian_cat': (58, 56, 70), 'janitor_raccoon': (88, 84, 62), 'professor_fox': (78, 62, 54)}


def near_present(g, pts, rgb):
    t = to_lab(np.array([rgb], float))[0]
    present = {g[y][x] for x, y in pts}
    return min(present, key=lambda k: ((LABS[k] - t) ** 2).sum())
COATS = {'fox', 'alden', 'edgar', 'clara'}


def back_view(front, key):
    g = G(front)
    H, W = len(g), len(g[0])
    ys = [y for y in range(H) if any(c != '.' for c in g[y])]
    xs = [x for y in ys for x in range(W) if g[y][x] != '.']
    by0, by1 = ys[0], ys[-1]
    cx = (min(xs) + max(xs)) // 2
    head_bot = by0 + int((by1 - by0) * HEAD_FRAC.get(key, 0.45))
    leg_top = by1 - 6
    hat_end = by0 + HAT_ROWS.get(key, 0)
    # ---- head
    head = [(x, y) for y in range(hat_end, head_bot) for x in range(W)
            if g[y][x] != '.' and not (g[y][x] in DARK and any(at(g, x + dx, y + dy) == '.' for dx, dy in N4))]
    edge = [(x, y) for x, y in head if any(at(g, x + d, y) in ('.', LINE) for d in (-2, -1, 1, 2))]
    lower = [(x, y) for x, y in edge if y >= hat_end + (head_bot - hat_end) // 3]
    fur = mode(g, lower) or mode(g, head)
    if key in FUR_HINT:
        fur = near_present(g, head, FUR_HINT[key])
    if fur in DARK:
        fur = tone(fur, 8)
    dark, light = tone(fur, -14), tone(fur, 10)
    for x, y in head:
        g[y][x] = fur
    for x, y in head:
        r = at(g, x + 1, y) in ('.', LINE)
        l = at(g, x - 1, y) in ('.', LINE)
        b = at(g, x, y + 1) in ('.', LINE) or y >= head_bot - 2
        if r or b:
            g[y][x] = dark
        elif l and y < (hat_end + head_bot) // 2:
            g[y][x] = light
        elif (x * 3 + y * 5) % 13 == 0 and y > (hat_end + head_bot) // 2:
            g[y][x] = dark                             # fur ticks
    if key == 'elias':                                 # badger stripe runs down the back of the head
        white = 'b' if 'b' in PAL else fur
        white = max((k for k in set(c for r in front for c in r) if k != '.'), key=lambda k: LABS[k][0])
        for x, y in head:
            if abs(x - cx) <= 1 + (y - hat_end) // 6:
                g[y][x] = white
    if key == 'rowan':                                 # shepherd saddle: dark crown and nape
        sad = min((k for k in KEYS if k not in DARK), key=lambda k: ((LABS[k] - to_lab(np.array([[52, 38, 36]], float))[0]) ** 2).sum())
        for x, y in head:
            if y < hat_end + (head_bot - hat_end) * 0.75 and abs(x - cx) <= 7 - max(0, y - by0 - 8) // 2:
                g[y][x] = sad if (x + y) % 5 else tone(sad, 6)
    if key == 'alden':                                 # owl feather chevrons
        for x, y in head:
            if (y - hat_end) % 4 == 2 and (x - cx + y) % 4 == 0:
                g[y][x] = light
    if hat_end > by0:                                  # hat seen from behind: drop the front crease/feather details
        hat = [(x, y) for y in range(by0, hat_end) for x in range(W) if g[y][x] not in ('.', LINE) and g[y][x] not in DARK]
        hc = mode(g, hat)
        for x, y in hat:
            if LABS[g[y][x]][0] > LABS[hc][0] + 25:      # face/fur bits peeking under brim
                g[y][x] = hc
    # ---- body
    body_regs = regions(g, head_bot, leg_top)
    allpts = [p for r in body_regs for p in r]
    coat = mode(g, allpts)
    if key in COAT_HINT:
        coat = near_present(g, allpts, COAT_HINT[key])
    for reg in body_regs:
        m = mode(g, reg)
        if key in COAT_HINT and abs(sum(x for x, _ in reg) / len(reg) - cx) <= 5:
            m = coat
        rx = sum(x for x, _ in reg) / len(reg)
        frontish = len(reg) < 10 or (abs(rx - cx) <= 4 and len(reg) < 0.25 * len(allpts) and m != coat)
        col = coat if frontish else m
        for x, y in reg:
            g[y][x] = col
        d2 = tone(col, -12)
        for x, y in reg:
            if at(g, x + 1, y) in DARK or at(g, x + 1, y) == '.' or at(g, x, y + 1) in DARK:
                g[y][x] = d2
    # internal dark details (buttons, tie lines) in the centre become a seam / are removed
    for y in range(head_bot, leg_top):
        for x in range(W):
            if g[y][x] in DARK and abs(x - cx) <= 3 and all(at(g, x + dx, y + dy) != '.' for dx, dy in N4):
                g[y][x] = tone(coat, -12)
    seam = tone(coat, -16)
    top = head_bot
    for y in range(top, leg_top):
        if g[y][cx] not in ('.',) and g[y][cx] not in DARK:
            if key in COATS or y > top + 2:
                g[y][cx] = seam
    for x in range(W):                                 # collar shadow
        for y in (top, top + 1):
            if g[y][x] not in ('.',) and g[y][x] not in DARK:
                g[y][x] = tone(g[y][x], -10)
    if key == 'fox':                                   # tail hanging behind the coat, belt across the back
        bt = top + (leg_top - top) * 2 // 3
        for x in range(W):
            if g[bt][x] not in ('.',) and g[bt][x] not in DARK:
                g[bt][x] = tone(coat, -18)
        tail = ['..AAAA..', '.AyyyyA.', 'AyyyyyyA', 'AyyyOyyA', 'AyyOOyA.', '.APPPPA.', '..APPA..', '...AA...']
        orange = mode([list(r) for r in front], [(x, y) for y in range(by0, head_bot) for x in range(W) if front[y][x] not in '.' and LABS[front[y][x]][1] > 25]) or 'y'
        for j, row in enumerate(tail):
            for i, c in enumerate(row):
                if c == '.':
                    continue
                col = {'A': LINE, 'y': orange, 'O': tone(orange, -12), 'P': max(LABS, key=lambda k: LABS[k][0])}[c]
                g[leg_top - 4 + j][cx - 4 + i] = col
    # ---- shared tailoring detail: collar band, half-belt with buttons, hem vent, nape tuft
    if key not in ('fox',):
        hb = top + (leg_top - top) * 2 // 3
        for x in range(W):
            if g[hb][x] not in ('.',) and g[hb][x] not in DARK and abs(x - cx) <= 5:
                g[hb][x] = tone(coat, -18)
        for bx in (cx - 3, cx + 3):
            if g[hb][bx] not in ('.',) and g[hb][bx] not in DARK:
                g[hb][bx] = near_present(g, [(x, y) for x, y in allpts] + [(bx, hb)], (213, 180, 123)) if False else min(
                    (k for k in KEYS if k not in DARK), key=lambda k: ((LABS[k] - to_lab(np.array([[205, 166, 98]], float))[0]) ** 2).sum())
        for y in range(leg_top - 3, leg_top):
            if g[y][cx] not in ('.',) and g[y][cx] not in DARK:
                g[y][cx] = tone(coat, -24)
        for x in range(W):
            if g[top + 2][x] not in ('.',) and g[top + 2][x] not in DARK:
                g[top + 2][x] = tone(g[top + 2][x], 8)
    for x in range(cx - 3, cx + 4):                    # nape tuft
        y = head_bot - 1 - (1 if (x - cx) % 2 else 0)
        if 0 <= y < H and g[y][x] not in ('.',) and g[y][x] not in DARK:
            g[y][x] = dark
    # ---- species back features
    TAILS = {
        'student_squirrel': ['....AAAA....', '..AAyyyyAA..', '.AyyyOOyyyA.', 'AyyOOOOOOyyA', 'AyOOOyyOOOyA', 'AyOOy..yOOyA', '.AyOy..yOyA.', '..AyA..AyA..'],
        'janitor_raccoon': ['..AAAA..', '.AGGGGA.', '.AdddddA', '.AGGGGA.', '.AdddddA', '.AGGGGA.', '..AdddA.', '...AAA..'],
        'librarian_cat': ['......AA', '.....AyA', '....AyA.', '...AyA..', '..AyA...', '..AyA...', '..AyyA..', '...AA...'],
        'warden_wolf': ['...AAA..', '..AyyyA.', '.AyyyyyA', '.AyyOyyA', '.AyOOOyA', '..AOOOA.', '..APPPA.', '...AAA..'],
        'professor_fox': ['..AAAA..', '.AyyyyA.', 'AyyyyyyA', 'AyyOyyyA', 'AyOOOyA.', '.APPPPA.', '..APPA..', '...AA...'],
        'clerk_beaver': ['.AAAAAA.', 'AddddddA', 'AdGdGddA', 'AddGdGdA', 'AdGdGddA', 'AddddddA', '.AAAAAA.'],
    }
    if key in TAILS:
        furk = fur
        cm = {'A': LINE, 'y': furk, 'O': tone(furk, -14), 'P': max(LABS, key=lambda k: LABS[k][0]), 'G': tone(furk, -30), 'd': tone(furk, 6)}
        rows = TAILS[key]
        tx, ty = cx - len(rows[0]) // 2, leg_top - len(rows) + 4
        if key == 'student_squirrel':                  # big bushy tail rising up the back, drawn at 2x
            rows = [''.join(ch * 2 for ch in r) for r in rows for _ in (0, 1)]
            tx, ty = cx - len(rows[0]) // 2, by0 + 6
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.' and 0 <= ty + j < H and 0 <= tx + i < W:
                    g[ty + j][tx + i] = cm[ch]
    if key == 'gardener_hedgehog':                     # quills over the back of the head and shoulders
        qd, ql = tone(fur, -26), tone(fur, 10)
        for x, y in head + [(x, y) for x, y in allpts if y < top + 5]:
            if (x + 2 * y) % 4 == 0:
                g[y][x] = qd
            elif (x + 2 * y) % 4 == 1 and y % 2 == 0:
                g[y][x] = ql
    if key == 'clara':                                 # satchel strap across the back
        strap = min((k for k in KEYS if k not in DARK), key=lambda k: ((LABS[k] - to_lab(np.array([[142, 106, 67]], float))[0]) ** 2).sum())
        for i in range(leg_top - top):
            x, y = cx - 5 + i, top + 1 + i
            if 0 <= x < W and g[y][x] not in ('.',) and g[y][x] != LINE:
                g[y][x] = strap
    return R(g)
