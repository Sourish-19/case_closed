"""Third pass: full-body NPCs (bible shows busts only) and sitting poses for cast + NPCs.

Writes atlas_more.png (page 1) with: 8 full NPC sheets (idle/walk x 4 dirs + sit x 4 dirs) and a cast sitting sheet.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_assets as B  # noqa: E402
from cleanup import clean, LABS, DARK, tone, LINE, N4, at  # noqa: E402
from trace import KEYS  # noqa: E402

S = 4
P1 = '01 Characters & Portraits'


def G(r):
    return [list(x) for x in r]


def R(g):
    return [''.join(x) for x in g]


def bounds(g):
    ys = [y for y, r in enumerate(g) if any(c != '.' for c in r)]
    xs = [x for r in g for x, c in enumerate(r) if c != '.']
    return min(xs), ys[0], max(xs), ys[-1]


def interior_mode(g, y0, y1, x0=0, x1=None):
    cnt = {}
    for y in range(y0, y1):
        for x in range(x0, x1 if x1 is not None else len(g[0])):
            c = g[y][x]
            if c != '.' and c not in DARK:
                cnt[c] = cnt.get(c, 0) + 1
    return max(cnt, key=cnt.get) if cnt else None


def complete_npc(bust):
    """Extend a waist-up bust into a full 32x48 figure: hem, hands, legs, shoes."""
    t = B.trim(bust)
    h, w = len(t), len(t[0])
    g = [['.'] * 32 for _ in range(48)]
    ox = (32 - w) // 2
    top = 47 - 9 - h + 1                                   # leave 9 rows for hem + legs + shoes
    for j, r in enumerate(t[:-1]):                         # drop the flat cut-off row
        for i, c in enumerate(r):
            if c != '.':
                g[top + j][ox + i] = c
    by = top + h - 2                                       # last bust row
    row = g[by]
    xs = [x for x in range(32) if row[x] != '.']
    x0, x1 = min(xs), max(xs)
    coat = interior_mode(g, by - 3, by + 1, x0 + 3, x1 - 2) or 'Q'
    fur = interior_mode(g, top + 2, top + h // 3) or coat
    coat_d = tone(coat, -12)
    # coat hem: 3 rows continuing the body, slightly flared
    for k in range(1, 4):
        y = by + k
        for x in range(x0 + 1, x1):
            g[y][x] = coat if x not in (x0 + 1, x1 - 1) else coat_d
        g[y][(x0 + x1) // 2] = coat_d                      # front opening
    # hands at the sleeve ends
    for hx in (x0 + 1, x1 - 2):
        g[by + 2][hx] = fur
        g[by + 2][hx + 1] = fur
        g[by + 3][hx] = fur
    # legs + shoes
    cx = (x0 + x1) // 2
    pants = tone(coat, -22)
    shoe = min((k for k in KEYS if k not in DARK), key=lambda k: ((LABS[k] - LABS[tone(coat, -28)]) ** 2).sum())
    for lx in (cx - 5, cx + 1):
        for y in range(by + 4, by + 8):
            for x in range(lx, lx + 4):
                g[y][x] = pants
        for x in range(lx - (1 if lx < cx else 0), lx + 4 + (0 if lx < cx else 1)):
            g[by + 8][x] = shoe
            if by + 9 < 48:
                g[by + 9][x] = shoe
    # clear the old outline remnants crossing the hem, then re-outline
    for y in range(by, by + 10):
        for x in range(32):
            if g[y][x] == LINE and y > by:
                g[y][x] = '.'
    return clean(B.place(R(g), 32, 48), keep_rare=0)


def sit_pose(sprite, side=False, back=False):
    """Seated pose: body lowered, thighs/knees/shins redrawn in the character's own colours."""
    g = G(sprite)
    bx0, by0, bx1, by1 = bounds(g)
    leg_top = by1 - 7
    drop = 3                                               # hips settle to seat height (by1 - 4)
    out = [['.'] * 32 for _ in range(48)]
    for y in range(by0, leg_top):
        for x in range(32):
            if g[y][x] != '.' and y + drop < 48:
                out[y + drop][x] = g[y][x]
    pants = interior_mode(g, by1 - 5, by1 - 1, bx0 + 3, bx1 - 2) or 'J'
    shoes = interior_mode(g, by1 - 1, by1 + 1, bx0 + 3, bx1 - 2) or pants
    coat = interior_mode(g, leg_top - 4, leg_top, bx0 + 3, bx1 - 2) or pants
    if abs(LABS[pants][0] - LABS[coat][0]) < 6:
        pants = tone(coat, -18)
    p_lt, p_dk = tone(pants, 10), tone(pants, -10)
    cx = (bx0 + bx1) // 2
    hem = leg_top + drop

    def put(x, y, c):
        if 0 <= x < 32 and 0 <= y < 47:
            out[y][x] = c
    if back:
        for x in range(cx - 6, cx + 7):                  # hips resting on the seat
            put(x, hem, p_dk)
    elif not side:
        for lx in (cx - 6, cx + 1):                      # thighs, foreshortened toward the viewer
            for x in range(lx, lx + 5):
                put(x, hem, pants)
                put(x, hem + 1, p_lt)                    # knee caps catch the light
            put(lx + 4, hem, p_dk)
        for lx in (cx - 5, cx + 2):                      # shins
            for y in (hem + 2, hem + 3):
                for x in range(lx, lx + 3):
                    put(x, y, p_dk if x == lx + 2 else pants)
            for x in range(lx - 1, lx + 4):              # shoes
                put(x, hem + 4, shoes)
                put(x, hem + 3, shoes) if x in (lx - 1, lx + 3) else None
    else:                                                # profile, facing right
        for y in range(hem - 1, hem + 2):
            for x in range(cx - 3, cx + 9):
                put(x, y, p_lt if y == hem - 1 else (p_dk if y == hem + 1 else pants))
        for x in range(cx - 3, cx + 2):                  # coat hem draped over the thigh
            put(x, hem - 1, coat)
            put(x, hem, coat)
        for x in range(cx - 3, cx + 9):                  # crease between coat and thigh
            put(x, hem - 2, out[hem - 2][x] if out[hem - 2][x] != '.' else LINE)
        for y in range(hem + 2, hem + 4):                # bent knee -> shin
            for x in range(cx + 6, cx + 9):
                put(x, y, p_dk if x == cx + 8 else pants)
        for x in range(cx + 5, cx + 11):                 # shoe flat on the floor
            put(x, hem + 4, shoes)
    for y in range(48):
        for x in range(32):
            if out[y][x] == LINE and not any(at(out, x + dx, y + dy) not in ('.', LINE) for dx, dy in N4):
                out[y][x] = '.'
    return clean(R(out), keep_rare=0)


def main():
    from cleanup import back_view
    a = B.Atlas('more')
    secs = []
    padp, cw, chh, gap = 64, 32 * S, 48 * S, 48
    order = ['idle_00', 'idle_01', 'walk_00', 'walk_01', 'walk_02', 'walk_03']
    sw, sh = padp * 2 + 7 * cw + 7 * gap, padp * 2 + 4 * chh + 3 * gap
    sits = {}
    for j, (b, key) in enumerate(zip(B.NPC_BOXES, B.NPC_NAMES)):
        bust = clean(B.place(B.native(B.BIBLE, B.pad(b, 2), 1.6), 32, 48))
        front = complete_npc(bust)
        fr = B.frames_for(front, {'A', 'B', 'C'}, key)
        sp = {'down': sit_pose(fr['idle_down_00']), 'up': sit_pose(fr['idle_up_00'], back=True), 'right': sit_pose(fr['idle_right_00'], True)}
        sp['left'] = [r[::-1] for r in sp['right']]
        s = {'name': f'NPC — {key.replace("_", " ")} — npc_{key}', 'x': (j % 4) * (sw + 200), 'y': 7600 + (j // 4) * (sh + 200),
             'w': sw, 'h': sh, 'items': []}
        for ri, d in enumerate(('down', 'left', 'right', 'up')):
            for col, o in enumerate(order + ['sit_00']):
                m, f = o.split('_')
                nm = f'npc_{key}_{m}_{d}_{f}'
                r = sp[d] if m == 'sit' else fr[f'{m}_{d}_{f}']
                ax, ay = a.add(nm, r)
                s['items'].append([nm, 'm', ax, ay, 32, 48, S, padp + col * (cw + gap) + (gap if col >= 2 else 0) + (gap if col >= 6 else 0),
                                   padp + ri * (chh + gap)])
                B.save_png(nm, r)
        secs.append(s)
    # cast sitting poses (from the cleaned traced fronts)
    s = {'name': 'Sitting poses — cast (sit_down / left / right / up)', 'x': 0, 'y': 11400 + 600,
         'w': padp * 2 + 7 * (4 * (cw + gap)), 'h': chh + 2 * padp + 120, 'items': []}
    for ci, key in enumerate(B.CHAR_IDX):
        rows = B.native(B.SHEET, B.pad(B.SHEET_BOXES[B.CHAR_IDX[key]]), B.PS_SHEET)
        front = clean(B.place(rows, 32, 48))
        back = back_view(front, key)
        sp = {'down': sit_pose(front), 'up': sit_pose(back, back=True), 'right': sit_pose(front, True)}
        sp['left'] = [r[::-1] for r in sp['right']]
        for k, d in enumerate(('down', 'left', 'right', 'up')):
            nm = f'char_{key}_sit_{d}_00'
            ax, ay = a.add(nm, sp[d])
            s['items'].append([nm, 'm', ax, ay, 32, 48, S, padp + ci * 4 * (cw + gap) + k * (cw + gap) // 1, padp])
            B.save_png(nm, sp[d])
    secs.append(s)
    print(a.write({'page': P1, 'sections': secs}))


if __name__ == '__main__':
    main()
