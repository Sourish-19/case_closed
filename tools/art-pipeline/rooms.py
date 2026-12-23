"""Room layouts (640x384 game px = 20x12 tiles). Lists are z-ordered.

Entry formats:
  ('fill', asset, x0, y0, x1, y1)   tile repeat (exclusive end)
  (asset, x, y)                     single placement
Prints JSON for Figma and renders previews from out/png.
"""
import json
import os
from PIL import Image

RW, RH = 640, 384


def wall(asset):
    return [('fill', asset, 0, 0, RW, 64)]


def floor(asset, y0=64):
    return [('fill', asset, 0, y0, RW, RH)]


ROOMS = {
    'Library — Main Hall': wall('tile_wall_wood') + floor('tile_floor_wood') + [
        ('fill', 'tile_floor_carpet', 288, 64, 352, RH),
        *[('prop_bookshelf', x, 0) for x in (0, 32, 64, 96, 128, 160)],
        *[('prop_bookshelf', x, 0) for x in (448, 480, 512, 544, 576, 608)],
        ('prop_banner', 206, 6), ('prop_banner', 414, 6),
        ('window_arch', 256, 0), ('window_arch', 304, 0), ('window_arch', 352, 0),
        ('prop_wall_lantern', 236, 18), ('prop_wall_lantern', 390, 18),
        ('prop_owl_bust', 308, 52),
        ('prop_plant', 252, 60), ('prop_plant', 364, 60),
        ('prop_card_catalogue', 196, 84),
        *[t for (x, y) in ((56, 150), (56, 262), (520, 150), (520, 262)) for t in (
            ('prop_chair_wood', x + 8, y - 22), ('prop_chair_wood', x + 34, y - 22),
            ('prop_table_reading', x, y), ('prop_banker_lamp', x + 44, y - 8),
            ('prop_chair_wood', x + 8, y + 18), ('prop_chair_wood', x + 34, y + 18))],
        ('prop_book_cart', 410, 300), ('prop_book_stack', 70, 156),
        ('prop_plant', 4, 340), ('prop_plant', 612, 340),
        ('char_clara_idle_left_00', 466, 140),
        ('char_rowan_idle_down_00', 330, 210),
        ('char_fox_idle_up_00', 296, 290),
    ],
    'Security Room': wall('tile_wall_concrete') + floor('tile_floor_concrete') + [
        ('prop_equipment_rack', 8, 8), ('prop_equipment_rack', 36, 8),
        ('prop_filing_cabinet', 72, 24), ('prop_filing_cabinet', 98, 24),
        ('prop_monitor_bank', 224, 8), ('prop_monitor_bank', 290, 8),
        ('prop_noticeboard', 400, 14), ('door_wood', 544, 0),
        ('prop_chair_office', 252, 118), ('prop_chair_office', 344, 118),
        ('prop_desk_walnut', 228, 112), ('prop_desk_walnut', 320, 112),
        ('prop_desk_terminal', 238, 96), ('prop_desk_terminal', 330, 96),
        ('prop_desk_clutter', 268, 104),
        ('prop_table_round', 432, 200), ('prop_lantern_table', 448, 194),
        ('prop_crate', 24, 300), ('prop_crate', 52, 318), ('prop_crate', 30, 336),
        ('prop_plant', 604, 330), ('prop_filing_cabinet', 600, 70),
        ('prop_table_reading', 72, 176), ('ev_visitor_register', 84, 168), ('ev_keyring', 112, 172),
        ('prop_chair_wood', 92, 196), ('prop_bench', 430, 318), ('prop_wall_lantern', 520, 20),
        ('char_walter_idle_down_00', 298, 170),
    ],
    "Archivist's Office": wall('tile_wall_green') + floor('tile_floor_wood') + [
        ('prop_bookshelf', 64, 0), ('prop_bookshelf', 96, 0), ('prop_bookcase_glass', 128, 0),
        ('window_arch', 304, 0), ('prop_framed_map', 410, 16), ('prop_wall_lantern', 360, 20),
        ('door_locked', 560, 0), ('prop_coat_rack', 520, 30),
        ('prop_wardrobe', 4, 64), ('prop_floor_lamp', 44, 76),
        ('prop_rug_red', 288, 168), ('prop_rug_red', 224, 168), ('prop_rug_red', 352, 168),
        ('prop_chair_office', 308, 120), ('prop_desk_walnut', 288, 140),
        ('prop_manuscript_on_desk', 0, 0),
        ('prop_banker_lamp', 338, 126), ('prop_book_stack', 292, 126), ('prop_desk_clutter', 296, 140),
        ('prop_globe', 232, 108), ('prop_armchair_green', 476, 170), ('prop_table_reading', 120, 220),
        ('prop_book_stack', 140, 224), ('prop_plant', 8, 330), ('prop_plant', 608, 330),
        ('prop_filing_cabinet', 600, 80), ('prop_grandfather_clock', 470, 4),
        ('char_fox_idle_left_00', 380, 210),
    ],
    'Restricted Archive': wall('tile_wall_stone') + floor('tile_floor_concrete') + [
        *[('prop_archive_rack', x, 0) for x in (0, 32, 64, 96, 192, 224, 384, 416, 512, 544, 576, 608)],
        ('gate_iron', 304, 0), ('prop_ceiling_lamp', 150, 4), ('prop_ceiling_lamp', 468, 4),
        ('prop_ladder', 136, 18),
        *[('prop_archive_rack', x, 120) for x in (32, 64, 96)],
        *[('prop_archive_rack', x, 120) for x in (512, 544, 576)],
        *[('prop_archive_rack', x, 260) for x in (32, 64)],
        *[('prop_archive_rack', x, 260) for x in (544, 576)],
        ('prop_book_cart', 240, 236), ('prop_crate', 196, 330),
        ('prop_table_reading', 380, 250), ('ev_flood_records', 396, 248), ('prop_lantern_table', 428, 244),
        ('prop_crate', 330, 120), ('prop_crate', 300, 140),
        ('char_edgar_idle_right_00', 220, 150),
    ],
    'Old Records Annex': wall('tile_wall_stone') + floor('tile_floor_wood') + [
        ('window_arch', 96, 0), ('prop_evidence_board', 272, 12), ('prop_filing_cabinet', 196, 24),
        ('prop_bookshelf', 448, 0), ('prop_gramophone', 540, 34), ('door_open', 600, 0),
        ('prop_sheet_covered', 20, 90), ('prop_sheet_covered', 60, 150), ('prop_sheet_covered', 560, 160),
        ('prop_crate', 30, 320), ('prop_crate', 56, 336), ('prop_book_stack', 520, 330),
        ('prop_rug_red', 224, 210), ('prop_rug_red', 288, 210), ('prop_rug_red', 352, 210),
        ('prop_chair_wood', 260, 176), ('prop_chair_wood', 340, 176),
        ('prop_table_reading', 256, 196), ('prop_table_reading', 320, 196),
        ('ev_flood_records', 268, 190), ('prop_lantern_table', 304, 186), ('ev_photograph', 336, 192),
        ('ev_magnifier', 360, 196),
        ('prop_chair_wood', 296, 236),
        ('prop_plant', 610, 330),
        ('char_elias_idle_down_00', 450, 200),
        ('char_alden_idle_left_00', 520, 250),
    ],
    'Corridor & Entrance': wall('tile_wall_stone') + floor('tile_floor_stone') + [
        ('fill', 'tile_floor_carpet', 0, 192, RW, 256),
        ('door_arch_stone', 96, 0), ('door_arch_stone', 304, 0), ('door_arch_stone', 512, 0),
        ('prop_banner', 52, 6), ('prop_banner', 236, 6), ('prop_banner', 384, 6), ('prop_banner', 568, 6),
        ('prop_wall_lantern', 164, 18), ('prop_wall_lantern', 460, 18),
        ('prop_noticeboard', 182, 26),
        ('prop_bench', 400, 70), ('prop_plant', 12, 60), ('prop_plant', 604, 60),
        ('prop_plant', 12, 330), ('prop_plant', 604, 330),
        ('prop_bench', 160, 320), ('prop_grandfather_clock', 270, 300),
        ('char_edgar_idle_down_00', 448, 90),
        ('char_fox_walk_right_00', 200, 190),
    ],
}
# manuscript on the archivist desk is an evidence icon placement
ROOMS["Archivist's Office"] = [e if e[0] != 'prop_manuscript_on_desk' else ('ev_manuscript_open', 312, 124)
                               for e in ROOMS["Archivist's Office"]]

DOORS_TO = {
    'Library — Main Hall': 'Corridor & Entrance',
}


def render(name, entries, pngdir):
    img = Image.new('RGBA', (RW, RH), (33, 28, 38, 255))
    cache = {}

    def get(a):
        if a not in cache:
            cache[a] = Image.open(os.path.join(pngdir, a + '.png')).convert('RGBA')
        return cache[a]
    for e in entries:
        if e[0] == 'fill':
            _, a, x0, y0, x1, y1 = e
            im = get(a)
            for y in range(y0, y1, im.height):
                for x in range(x0, x1, im.width):
                    img.alpha_composite(im, (x, y))
        else:
            a, x, y = e
            img.alpha_composite(get(a), (x, y))
    return img


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    pngdir = os.path.join(here, 'out', 'png')
    os.makedirs(os.path.join(here, 'out', 'rooms'), exist_ok=True)
    ims = []
    for n, ents in ROOMS.items():
        im = render(n, ents, pngdir)
        im.save(os.path.join(here, 'out', 'rooms', n.replace("'", '').replace(' ', '_').replace('—', '-') + '.png'))
        ims.append(im)
    sheet = Image.new('RGBA', (RW * 2 + 24, RH * 3 + 48), (20, 16, 24, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, ((i % 2) * (RW + 24), (i // 2) * (RH + 24)))
    sheet.save(os.path.join(here, 'preview', 'rooms.png'))
    with open(os.path.join(here, 'out', 'rooms.json'), 'w') as f:
        json.dump(ROOMS, f, separators=(',', ':'))
