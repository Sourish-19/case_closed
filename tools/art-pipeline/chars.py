"""Character sprites: 32x48 cells, 4 directions, idle(2) + walk(4).

Directions: down, left, right, up. 'right' is a mirror of 'left'.
Feet anchor: bottom of shoes at y=44 (outline at 45), constant across frames.
"""
from pix import Canvas

W, H = 32, 48

# ---------------------------------------------------------------- heads ---
# Each head fn draws on canvas c with vertical offset dy for a given view:
# 'front', 'side' (facing left), 'back'.


def _face(c, view, dy, fur, cx_side=15.5):
    if view == 'side':
        c.ellipse(cx_side, 19 + dy, 7.5, 7, fur)
    else:
        c.ellipse(15.5, 19 + dy, 8.5, 7, fur)


def head_fox(c, view, dy):
    O, o, y, F = 'O', 'o', 'y', 'F'
    if view == 'front':
        # ears (poking out beside the hat crown)
        c.rows(6, 7 + dy, ['O...', 'OO..', 'OkO.', 'OkOO', 'OOOO'])
        c.rows(22, 7 + dy, ['...O', '..OO', '.OkO', 'OOkO', 'OOOO'])
        _face(c, view, dy, O)
        c.ellipse(15.5, 23.5 + dy, 3.2, 2.6, F)          # muzzle
        c.ellipse(9.5, 23 + dy, 2.2, 2.2, F)             # cheek fluff
        c.ellipse(21.5, 23 + dy, 2.2, 2.2, F)
        c.rows(7, 22 + dy, ['F.', 'FF'])
        c.rows(23, 22 + dy, ['.F', 'FF'])
        c.hline(9, 22, 14 + dy, o)                        # hat shadow
        c.rect(11, 18 + dy, 1, 2, 'K'); c.rect(20, 18 + dy, 1, 2, 'K')
        c.px(12, 18 + dy, y); c.px(19, 18 + dy, y)
        c.rect(15, 21 + dy, 2, 1, 'K')
        c.px(15, 23 + dy, 'f'); c.px(16, 23 + dy, 'f')
        _fedora(c, view, dy)
    elif view == 'side':
        c.rows(18, 7 + dy, ['.O..', 'OO..', 'OkO.', 'OkOO', 'OOOO'])
        _face(c, view, dy, O)
        c.rows(4, 19 + dy, ['..OOOO', 'KOOOOO', '.oFFFF', '..FFFF', '....FF'])
        c.ellipse(12.5, 24 + dy, 3, 1.8, F)
        c.hline(8, 21, 14 + dy, o)
        c.rect(9, 18 + dy, 1, 2, 'K'); c.px(10, 18 + dy, y)
        c.px(19, 21 + dy, o); c.px(19, 22 + dy, o)
        _fedora(c, view, dy)
    else:
        c.rows(6, 7 + dy, ['O...', 'OO..', 'OOO.', 'OOOO', 'OOOO'])
        c.rows(22, 7 + dy, ['...O', '..OO', '.OOO', 'OOOO', 'OOOO'])
        _face(c, view, dy, O)
        c.hline(9, 22, 14 + dy, o)
        c.ellipse(15.5, 24 + dy, 6, 2, o)
        _fedora(c, view, dy)


def _fedora(c, view, dy):
    if view == 'side':
        c.rect(5, 12 + dy, 19, 2, 'w'); c.hline(5, 23, 13 + dy, 'W')
        c.rect(9, 6 + dy, 12, 6, 'w'); c.hline(10, 19, 6 + dy, 'v')
        c.px(9, 6 + dy, '.'); c.px(20, 6 + dy, '.')
        c.rect(9, 10 + dy, 12, 2, 'k')
        c.vline(20, 7 + dy, 9 + dy, 'W')
    else:
        c.rect(5, 12 + dy, 22, 2, 'w'); c.hline(5, 26, 13 + dy, 'W')
        c.px(5, 12 + dy, 'W'); c.px(26, 12 + dy, 'W')
        c.rect(9, 6 + dy, 14, 6, 'w')
        c.hline(10, 21, 6 + dy, 'v'); c.px(9, 6 + dy, '.'); c.px(22, 6 + dy, '.')
        c.rect(15, 6 + dy, 2, 1, 'W')                    # crown pinch
        c.rect(9, 10 + dy, 14, 2, 'k' if view == 'front' else 'W')
        c.vline(22, 7 + dy, 9 + dy, 'W')
        if view == 'front':
            c.px(20, 10 + dy, 'r')                          # band feather tip


def head_shepherd(c, view, dy):
    H, h, k = 'H', 'h', 'k'
    if view == 'front':
        c.rows(6, 4 + dy, ['k....', 'kk...', 'kHk..', 'kHHk.', 'kHHkk', 'kkHkk', '.kkkk', '..kkk', '...kk'])
        c.rows(21, 4 + dy, ['....k', '...kk', '..kHk', '.kHHk', 'kkHHk', 'kkHkk', 'kkkk.', 'kkk..', 'kk...'])
        _face(c, view, dy, H)
        c.ellipse(15.5, 14 + dy, 7.5, 3.2, k)            # dark saddle on crown
        c.rect(14, 13 + dy, 4, 4, k)
        c.ellipse(15.5, 23.5 + dy, 3.4, 2.6, 'a')         # light muzzle
        c.rect(14, 20 + dy, 4, 2, k)                     # dark nose bridge
        c.rect(14, 21 + dy, 4, 1, 'K')
        c.hline(14, 17, 24 + dy, h)
        c.rect(11, 18 + dy, 1, 2, 'K'); c.rect(20, 18 + dy, 1, 2, 'K')
        c.px(11, 17 + dy, 'a'); c.px(20, 17 + dy, 'a')    # brow spots
        c.ellipse(15.5, 26 + dy, 6, 1, h)
    elif view == 'side':
        c.rows(17, 4 + dy, ['.k...', '.kk..', 'kkHk.', 'kHHk.', 'kHHkk', 'kkHkk', 'kkkkk', 'kkkk.', '.kk..'])
        _face(c, view, dy, H)
        c.ellipse(16, 14 + dy, 6.5, 3, k)
        c.rows(2, 19 + dy, ['.kkkkkkk', 'Kkkkaaaa', 'Kaaaaaaa', '.haaaaaa', '..hhhh..'])
        c.rect(9, 18 + dy, 1, 2, 'K'); c.px(9, 17 + dy, 'a')
    else:
        c.rows(6, 4 + dy, ['k....', 'kk...', 'kkk..', 'kkkk.', 'kkkkk', 'kkkkk', '.kkkk', '..kkk', '...kk'])
        c.rows(21, 4 + dy, ['....k', '...kk', '..kkk', '.kkkk', 'kkkkk', 'kkkkk', 'kkkk.', 'kkk..', 'kk...'])
        _face(c, view, dy, H)
        c.ellipse(15.5, 17 + dy, 7.5, 5, k)


def head_badger(c, view, dy):
    F, f, k = 'F', 'f', 'k'
    if view == 'front':
        c.ellipse(8.5, 13 + dy, 2, 2, 'S'); c.ellipse(22.5, 13 + dy, 2, 2, 'S')
        c.px(8, 13 + dy, f); c.px(23, 13 + dy, f)
        _face(c, view, dy, F)
        for x0 in (9, 19):                                # eye stripes
            c.rect(x0, 13 + dy, 4, 9, k)
            c.rect(x0 + 1, 12 + dy, 2, 1, k)
        c.rect(14, 12 + dy, 4, 12, F)
        c.rect(8, 21 + dy, 2, 3, f); c.rect(22, 21 + dy, 2, 3, f)
        # glasses
        c.rows(9, 17 + dy, ['KKKKK', 'KMKMK', 'KKKKK'])
        c.rows(18, 17 + dy, ['KKKKK', 'KMKMK', 'KKKKK'])
        c.hline(14, 17, 17 + dy, 'K')
        c.px(11, 18 + dy, 'K'); c.px(20, 18 + dy, 'K')
        c.rect(15, 22 + dy, 2, 1, 'K')
        c.ellipse(15.5, 25 + dy, 5, 1.2, f)
    elif view == 'side':
        c.ellipse(19, 13 + dy, 2, 2, 'S')
        _face(c, view, dy, F)
        c.rows(3, 20 + dy, ['..FFFFFF', 'KFFFFFFF', '.FFFFFFF', '..ffff..'])
        c.rect(10, 16 + dy, 11, 3, k)                      # eye stripe to the back
        c.rect(5, 19 + dy, 4, 1, k)
        c.rect(3, 20 + dy, 1, 1, 'K')
        c.rows(6, 16 + dy, ['ttttt', 'tMKMt', 'ttttt'])
        c.hline(11, 19, 16 + dy, 't')
        c.px(9, 18 + dy, 'K')
        c.ellipse(15, 24 + dy, 5, 1.5, f)
    else:
        c.ellipse(8.5, 13 + dy, 2, 2, 'S'); c.ellipse(22.5, 13 + dy, 2, 2, 'S')
        _face(c, view, dy, 'S')
        c.rect(14, 12 + dy, 4, 14, F)
        c.hline(17, 17, 17 + dy, 'K')
        c.ellipse(15.5, 25 + dy, 6, 1.2, 's')


def head_owl(c, view, dy):
    w, W_, v = 'w', 'W', 'v'
    if view == 'front':
        c.rows(6, 9 + dy, ['w...', 'ww..', 'www.', 'wwww'])
        c.rows(22, 9 + dy, ['...w', '..ww', '.www', 'wwww'])
        _face(c, view, dy, w)
        c.ellipse(11.5, 18.5 + dy, 3.6, 3.6, 'P')        # facial discs
        c.ellipse(19.5, 18.5 + dy, 3.6, 3.6, 'P')
        for cx in (11.5, 19.5):                           # round brass glasses
            for (x, y) in [(-2, -3), (-1, -3), (0, -3), (1, -3), (-3, -2), (2, -2), (-3, -1), (2, -1),
                           (-3, 0), (2, 0), (-2, 1), (-1, 1), (0, 1), (1, 1)]:
                c.px(int(cx + 0.5) + x, 19 + y + dy, 'b')
        c.rect(11, 17 + dy, 2, 2, 'K'); c.px(11, 17 + dy, 'F')
        c.rect(19, 17 + dy, 2, 2, 'K'); c.px(19, 17 + dy, 'F')
        c.rect(15, 17 + dy, 2, 1, 'b')
        c.rows(14, 20 + dy, ['YYYY', '.Yb.'])            # beak
        c.px(15, 22 + dy, 'b')
        c.hline(10, 21, 24 + dy, v); c.hline(12, 19, 25 + dy, v)
        c.px(12, 13 + dy, v); c.px(19, 13 + dy, v); c.px(15, 12 + dy, v); c.px(16, 12 + dy, v)
    elif view == 'side':
        c.rows(18, 9 + dy, ['..w.', '.ww.', 'www.', 'wwww'])
        _face(c, view, dy, w)
        c.ellipse(11, 18.5 + dy, 3.6, 3.6, 'P')
        for (x, y) in [(-2, -3), (-1, -3), (0, -3), (1, -3), (-3, -2), (2, -2), (-3, -1), (2, -1),
                       (-3, 0), (2, 0), (-2, 1), (-1, 1), (0, 1), (1, 1)]:
            c.px(11 + x, 19 + y + dy, 'b')
        c.rect(10, 17 + dy, 2, 2, 'K'); c.px(10, 17 + dy, 'F')
        c.hline(13, 20, 17 + dy, 'b')
        c.rows(5, 19 + dy, ['YY..', '.Yb.', '..b.'])
        c.hline(13, 20, 24 + dy, v)
    else:
        c.rows(6, 9 + dy, ['w...', 'ww..', 'www.', 'wwww'])
        c.rows(22, 9 + dy, ['...w', '..ww', '.www', 'wwww'])
        _face(c, view, dy, w)
        for (x, y) in [(11, 15), (15, 14), (20, 16), (13, 19), (18, 20), (10, 22), (16, 23), (21, 22)]:
            c.px(x, y + dy, v); c.px(x + 1, y + dy, W_)


def head_bear(c, view, dy):
    w, W_, a = 'w', 'W', 'a'
    if view == 'front':
        c.ellipse(8.5, 12.5 + dy, 2.6, 2.6, w); c.ellipse(22.5, 12.5 + dy, 2.6, 2.6, w)
        c.px(8, 12 + dy, a); c.px(23, 12 + dy, a)
        _face(c, view, dy, w)
        c.ellipse(15.5, 22.5 + dy, 3.6, 2.6, a)
        c.rect(15, 21 + dy, 2, 1, 'K'); c.px(15, 22 + dy, 'W'); c.px(16, 22 + dy, 'W')
        c.rect(14, 23 + dy, 1, 1, 'W'); c.rect(17, 23 + dy, 1, 1, 'W')
        c.rect(11, 18 + dy, 1, 2, 'K'); c.rect(20, 18 + dy, 1, 2, 'K')
        c.ellipse(15.5, 26 + dy, 6.5, 1.2, W_)
        _cap(c, view, dy)
    elif view == 'side':
        c.ellipse(18.5, 12.5 + dy, 2.6, 2.6, w)
        _face(c, view, dy, w)
        c.rows(4, 20 + dy, ['.aaaaa', 'Kaaaaa', '.aaaaa', '..aaa.'])
        c.px(4, 20 + dy, 'K')
        c.rect(9, 18 + dy, 1, 2, 'K')
        c.ellipse(15, 26 + dy, 5.5, 1.2, W_)
        _cap(c, view, dy)
    else:
        c.ellipse(8.5, 12.5 + dy, 2.6, 2.6, w); c.ellipse(22.5, 12.5 + dy, 2.6, 2.6, w)
        _face(c, view, dy, w)
        c.ellipse(15.5, 24 + dy, 7, 2, W_)
        _cap(c, view, dy)


def _cap(c, view, dy):
    if view == 'side':
        c.rect(9, 9 + dy, 12, 4, 'N'); c.hline(10, 19, 9 + dy, 'L')
        c.rect(4, 13 + dy, 9, 1, 'n'); c.rect(9, 13 + dy, 12, 1, 'n')
        c.rect(10, 10 + dy, 2, 2, 'B')
    else:
        c.rect(9, 9 + dy, 14, 4, 'N'); c.hline(10, 21, 9 + dy, 'L')
        c.rect(9, 13 + dy, 14, 1, 'n')
        if view == 'front':
            c.rect(8, 14 + dy, 16, 1, 'n')
            c.rect(15, 10 + dy, 2, 2, 'B'); c.px(15, 10 + dy, 'Y')


def head_rabbit(c, view, dy):
    F, f, i = 'F', 'f', 'i'
    if view == 'front':
        for x0 in (9, 19):
            c.ellipse(x0 + 1.5, 6.5 + dy, 2.2, 6, F)
            c.rect(x0 + 1, 3 + dy, 1, 8, i); c.rect(x0 + 2, 4 + dy, 1, 6, i)
        _face(c, view, dy, F)
        c.rect(11, 18 + dy, 1, 2, 'K'); c.rect(20, 18 + dy, 1, 2, 'K')
        c.px(9, 21 + dy, i); c.px(10, 21 + dy, i); c.px(21, 21 + dy, i); c.px(22, 21 + dy, i)
        c.rect(15, 21 + dy, 2, 1, i)
        c.px(14, 23 + dy, 'K'); c.px(17, 23 + dy, 'K'); c.px(15, 22 + dy, f); c.px(16, 22 + dy, f)
        c.ellipse(15.5, 26 + dy, 6.5, 1.2, f)
    elif view == 'side':
        c.rows(15, 0 + dy, ['...FF', '..FFi', '..Fif', '.FFif', '.Fiif', '.Fiff', 'FFiF.', 'FFif.', 'FFFF.', 'FFF..', 'FF...', 'FF...'])
        c.rows(18, 1 + dy, ['..f.', '.ff.', 'fff.', 'ff..', 'ff..', 'f...'])
        _face(c, view, dy, F)
        c.rows(5, 20 + dy, ['.FFFF', 'iFFFF', '.FFFF', '..FF.'])
        c.rect(9, 18 + dy, 1, 2, 'K')
        c.px(10, 21 + dy, i)
        c.ellipse(15, 26 + dy, 5.5, 1.2, f)
    else:
        for x0 in (9, 19):
            c.ellipse(x0 + 1.5, 6.5 + dy, 2.2, 6, F)
            c.rect(x0 + 1, 3 + dy, 1, 8, f)
        _face(c, view, dy, F)
        c.ellipse(15.5, 24 + dy, 7, 2, f)


def head_crow(c, view, dy):
    cc, d, e = 'c', 'd', 'e'
    if view == 'front':
        c.rows(13, 9 + dy, ['.c..c.', 'cc.cc.', 'cccccc'])
        _face(c, view, dy, cc)
        c.ellipse(15.5, 14 + dy, 6, 2, d)
        c.rows(10, 17 + dy, ['ddd', 'dKF', 'dKK'])
        c.rows(19, 17 + dy, ['ddd', 'FKd', 'KKd'])
        c.rows(13, 20 + dy, ['.eeee.', 'eeettt', '.eeee.', '..ee..', '...e..'])
        c.ellipse(15.5, 26 + dy, 6.5, 1.2, d)
    elif view == 'side':
        c.rows(14, 9 + dy, ['..c.c', '.cccc', 'ccccc'])
        _face(c, view, dy, cc)
        c.ellipse(16, 14 + dy, 5, 2, d)
        c.rows(1, 19 + dy, ['...eeee.', 'Ktttteee', '..eeeee.', '....ee..'])
        c.rows(9, 17 + dy, ['dd', 'KF', 'KK'])
    else:
        c.rows(13, 9 + dy, ['.c..c.', 'cc.cc.', 'cccccc'])
        _face(c, view, dy, cc)
        for (x, y) in [(12, 15), (17, 14), (14, 19), (19, 20), (11, 22), (16, 23)]:
            c.px(x, y + dy, d); c.px(x + 1, y + dy, d)


# -------------------------------------------------------------- outfits ---
CHARS = {
    'fox': dict(name='The Detective', head=head_fox, coat='T', sh='U', lt='y', inner='F', open=True,
                neck='tie', long=True, hands='O', pants='k', shoes='W', extras=['trenchbelt'], tail=True),
    'rowan': dict(name='Inspector Rowan', head=head_shepherd, coat='N', sh='n', lt='L', inner='L', open=False,
                  neck='collar', long=False, hands='H', pants='n', shoes='K', extras=['badge', 'belt', 'buttons']),
    'elias': dict(name='Elias Voss', head=head_badger, coat='G', sh='q', lt='g', inner='F', open=True,
                  neck='tie', long=False, sleeve='F', sleeve_sh='f', hands='k', pants='w', shoes='W', extras=['vestbuttons']),
    'alden': dict(name='Prof. Alden', head=head_owl, coat='w', sh='W', lt='v', inner='p', open=True,
                  neck='bowtie', long=True, hands='v', pants='U', shoes='W', extras=['tweed']),
    'walter': dict(name='Walter', head=head_bear, coat='N', sh='n', lt='L', inner='L', open=False,
                   neck='collar', long=False, hands='w', pants='n', shoes='K', extras=['badge', 'belt', 'keys', 'buttons'], wide=True),
    'clara': dict(name='Clara', head=head_rabbit, coat='R', sh='k', lt='r', inner='P', open=True,
                  neck='collar', long=False, hands='F', pants='F', shoes='W', extras=['skirt', 'satchel']),
    'edgar': dict(name='Edgar', head=head_crow, coat='d', sh='c', lt='e', inner='c', open=False,
                  neck='scarf', long=True, hands='d', pants='c', shoes='K', extras=['buttons']),
}

# walk: (left leg dy, right leg dy, arm swing, body bob)  for front/back
WALK = [(1, 0, 1, 0), (0, 0, 0, -1), (0, 1, -1, 0), (0, 0, 0, -1)]
# side: (near leg dx, far leg dx, arm dx, bob)
WALK_SIDE = [(-2, 2, 1, 0), (0, 0, 0, -1), (2, -2, -1, 0), (0, 0, 0, -1)]


def legs_front(c, s, ld, rd):
    for x0, d in ((11, ld), (17, rd)):
        c.rect(x0, 39, 4, 4 + d, s['pants'])
        c.vline(x0 + 3 if x0 == 11 else x0, 39, 42 + d, s['sh'] if s['pants'] == s['coat'] else 'K' if s['pants'] in 'nck' else 'W')
        c.rect(x0 - (1 if x0 == 11 else 0), 43 + d, 5, 2, s['shoes'])
        c.hline(x0 - (1 if x0 == 11 else 0), x0 + (3 if x0 == 11 else 4), 43 + d,
                {'W': 'w', 'K': 'k', 'R': 'r'}.get(s['shoes'], s['shoes']))


def torso_front(c, s, view, dy, arm):
    co, sh, lt = s['coat'], s['sh'], s['lt']
    wide = 1 if s.get('wide') else 0
    x0, x1 = 10 - wide, 21 + wide
    # arms (behind torso edge)
    sl, ssh = s.get('sleeve', co), s.get('sleeve_sh', sh)
    for ax, ad in ((8 - wide, arm), (22 + wide, -arm)):
        c.rect(ax, 28 + dy + ad, 2, 8, sl)
        c.vline(ax + (1 if ax < 15 else 0), 29 + dy + ad, 35 + dy + ad, ssh)
        c.rect(ax, 36 + dy + ad, 2, 2, s['hands'])
    c.rect(x0, 27 + dy, x1 - x0 + 1, 12, co)
    c.px(x0, 27 + dy, sl); c.px(x1, 27 + dy, sl)
    c.vline(x0, 28 + dy, 38 + dy, sh)
    c.hline(x0, x1, 38 + dy, sh)
    if s['long']:
        c.rect(x0 - 1, 38 + dy, x1 - x0 + 3, 3 - dy, co)
        c.hline(x0 - 1, x1 + 1, 40, sh)
        c.vline(x0 - 1, 38 + dy, 40, sh)
        if view == 'front':
            c.vline(15, 35 + dy, 40, sh); c.vline(16, 36 + dy, 40, lt)
        else:
            c.vline(15, 33 + dy, 40, sh)
    if view == 'back':
        c.vline(15, 29 + dy, 37 + dy, sh) if s['long'] else None
        if 'satchel' in s['extras']:
            c.rows(x0, 27 + dy, ['w...........', '.w..........', '..w.........', '...w........',
                                 '....w.......', '.....w......', '......w.....', '.......w....',
                                 '........w...', '.........w..'])
        if s['neck'] == 'scarf':
            c.rect(x0, 27 + dy, x1 - x0 + 1, 2, 'R'); c.hline(x0, x1, 27 + dy, 'r')
        return
    if s['open']:
        c.rect(14, 27 + dy, 4, 7 if s['long'] else 9, s['inner'])
        c.vline(13, 27 + dy, 32 + dy, lt); c.vline(18, 27 + dy, 32 + dy, lt)
    if s['neck'] == 'tie':
        c.rect(15, 28 + dy, 2, 6, 'R'); c.hline(15, 16, 28 + dy, 'r'); c.px(16, 33 + dy, 'k')
    elif s['neck'] == 'bowtie':
        c.rows(13, 27 + dy, ['RR..RR', 'RrRRrR', 'RR..RR'])
    elif s['neck'] == 'collar':
        c.px(13, 27 + dy, 'F' if s['inner'] != 'P' else 'F'); c.px(18, 27 + dy, 'F')
        c.px(14, 28 + dy, 'F'); c.px(17, 28 + dy, 'F')
    elif s['neck'] == 'scarf':
        c.rect(x0, 27 + dy, x1 - x0 + 1, 3, 'R'); c.hline(x0, x1, 27 + dy, 'r')
        c.rect(18, 30 + dy, 2, 5, 'R'); c.vline(19, 30 + dy, 34 + dy, 'r'); c.px(18, 35 + dy, 'r')
    ex = s['extras']
    if 'trenchbelt' in ex:
        c.hline(x0, x1, 35 + dy, sh); c.rect(14, 35 + dy, 2, 1, 'B')
        c.px(12, 31 + dy, 'B'); c.px(19, 31 + dy, 'B')
    if 'buttons' in ex:
        for yy in (30, 33, 36):
            c.px(15, yy + dy, 'B' if co == 'N' else lt)
        c.vline(16, 28 + dy, 37 + dy, sh)
    if 'vestbuttons' in ex:
        for yy in (31, 33, 35):
            c.px(14, yy + dy, 'B')
        c.rect(14, 36 + dy, 4, 3, sh)
    if 'badge' in ex:
        c.rect(19 if not s.get('wide') else 19, 30 + dy, 2, 2, 'B'); c.px(19, 30 + dy, 'Y')
        c.hline(11, 13, 30 + dy, lt)
    if 'belt' in ex:
        c.hline(x0, x1, 37 + dy, 'K'); c.rect(15, 37 + dy, 2, 1, 't')
    if 'keys' in ex:
        c.rows(x1 - 3, 38 + dy, ['tB', 'B.', 'BB'])
    if 'tweed' in ex:
        for (x, y) in [(11, 30), (12, 34), (20, 29), (19, 33), (11, 37), (20, 37)]:
            c.px(x, y + dy, lt)
    if 'skirt' in ex:
        c.rect(x0, 36 + dy, x1 - x0 + 1, 3, 'N')
        c.rect(x0 - 1, 38 + dy, x1 - x0 + 3, 3 - dy, 'N'); c.hline(x0 - 1, x1 + 1, 40, 'n')
        c.vline(13, 37 + dy, 40, 'n'); c.vline(18, 37 + dy, 40, 'n')
    if 'satchel' in ex:
        c.rows(x0, 27 + dy, ['w...........', '.w..........', '..w.........', '...w........',
                             '....w.......', '.....w......', '......w.....', '.......w....',
                             '........w...', '.........w..'])
        c.rows(x1 - 2, 35 + dy, ['UUUUU', 'wwwwU', 'wBwwU', 'UUUUU'])


def legs_side(c, s, near, far):
    pk = {'k': 'K', 'n': 'K', 'c': 'K', 'w': 'W', 'U': 'W', 'F': 'f'}.get(s['pants'], 'K')
    for lx, col in ((15 + far, pk), (14 + near, s['pants'])):
        c.rect(lx, 39, 3, 4, col)
        c.rect(lx - 1, 43, 4, 2, s['shoes'])
        c.hline(lx - 1, lx + 2, 43, {'W': 'w', 'K': 'k'}.get(s['shoes'], s['shoes']))


def torso_side(c, s, dy, armdx):
    co, sh, lt = s['coat'], s['sh'], s['lt']
    wide = 1 if s.get('wide') else 0
    if s.get('tail'):
        c.rows(19, 32 + dy, ['....OOO.', '...OOOOO', '..OOOOOF', '.OOOOOFF', 'OOOOoFF.', 'Ooooo...'])
    c.rect(12 - wide, 27 + dy, 8 + wide, 12, co)
    c.vline(19, 28 + dy, 38 + dy, sh)
    c.hline(12 - wide, 19, 38 + dy, sh)
    if s['long']:
        c.rect(11 - wide, 38 + dy, 10 + wide, 3 - dy, co); c.hline(11 - wide, 20, 40, sh)
    if s['open']:
        c.rect(12 - wide, 27 + dy, 2, 6, s['inner'])
    if s['neck'] == 'tie':
        c.vline(12, 28 + dy, 32 + dy, 'R')
    elif s['neck'] == 'bowtie':
        c.rows(11, 27 + dy, ['RR', 'Rr', 'RR'])
    elif s['neck'] == 'scarf':
        c.rect(12, 27 + dy, 8, 3, 'R'); c.hline(12, 19, 27 + dy, 'r')
        c.rows(20, 28 + dy, ['RR', 'rR', '.R'])
    elif s['neck'] == 'collar':
        c.px(12, 27 + dy, 'F'); c.px(13, 28 + dy, 'F')
    ex = s['extras']
    if 'skirt' in ex:
        c.rect(11, 36 + dy, 10, 5 - dy, 'N'); c.hline(11, 20, 40, 'n')
    if 'belt' in ex:
        c.hline(12 - wide, 19, 37 + dy, 'K')
    if 'trenchbelt' in ex:
        c.hline(12, 19, 35 + dy, sh)
    if 'badge' in ex:
        c.rect(12, 30 + dy, 2, 2, 'B')
    if 'keys' in ex:
        c.rows(18, 38 + dy, ['tB', 'B.'])
    if 'satchel' in ex:
        c.rows(17, 34 + dy, ['UUUU', 'wwwU', 'wBwU', 'UUUU'])
    # near arm
    sl, ssh = s.get('sleeve', co), s.get('sleeve_sh', sh)
    ax = 15 + armdx
    c.rect(ax, 28 + dy, 3, 8, sl)
    c.vline(ax + 2, 29 + dy, 35 + dy, ssh)
    c.vline(ax, 28 + dy, 35 + dy, lt if sl == co else sl)
    c.rect(ax, 36 + dy, 3, 2, s['hands'])


def draw(key, direction, frame, mode='walk'):
    s = CHARS[key]
    c = Canvas(W, H)
    if mode == 'idle':
        ld = rd = arm = armdx = 0
        bob = 1 if frame == 1 else 0
        near = far = 0
    else:
        ld, rd, arm, bob = WALK[frame]
        near, far, armdx, bob2 = WALK_SIDE[frame]
        bob = bob if direction in ('down', 'up') else bob2
    view = {'down': 'front', 'up': 'back', 'left': 'side', 'right': 'side'}[direction]
    if view == 'side':
        legs_side(c, s, near, far)
        torso_side(c, s, bob, armdx)
        s['head'](c, 'side', bob)
    else:
        if view == 'front' and s.get('tail'):
            c.rows(4, 33, ['...OO', '..OOO', '.OOOO', 'OOOOo', 'FOOo.', 'FFo..', '.F...'])
        legs_front(c, s, ld, rd)
        torso_front(c, s, view, bob, arm)
        s['head'](c, view, bob)
        if view == 'back' and s.get('tail'):
            c.rows(13, 36, ['.OOOO.', 'OOOOOO', 'OOOOOO', 'OOOooO', '.FFFF.', '..FF..'])
    c.outline('K')
    if direction == 'right':
        c = c.mirrored()
    return c


def all_frames(key):
    """Yields (name, canvas) per the naming convention in the art bible."""
    for d in ('down', 'left', 'right', 'up'):
        for f in range(2):
            yield f'char_{key}_idle_{d}_{f:02d}', draw(key, d, f, 'idle')
        for f in range(4):
            yield f'char_{key}_walk_{d}_{f:02d}', draw(key, d, f, 'walk')
