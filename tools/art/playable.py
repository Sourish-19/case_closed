"""Walkable areas, furniture depth, exits, hotspots and actor placements for the traced scenes.

Coordinates are game pixels (scene traced at 2px, shown at 2x => 1 scene px = 2 game px).
Characters are 32x48 sprites drawn at CHARACTER_SCALE (2x) so a sprite pixel matches a scene pixel;
actor (x, y) is the feet position.

Depth model (y-sorting):
  props: (x, y, w, h, foot) -> occluder = the scene slice (x, y, w, h), drawn with depth = y + h;
         collision footprint = bottom `foot` px of that rect.
  An actor is drawn with depth = feet y, so a character standing behind a table (feet above the
  table's base) is covered by the table slice; in front of it, the character covers the table.
Writes art/out/rooms_playable.json for the Phaser prototype.
"""
import json
import os

CHARACTER_SCALE = 2
SHADOW = dict(w=44, h=12, color='#211C26', alpha=0.38)

ROOMS = {
    'Library — Main Hall': dict(
        size=(744, 280),
        walk=[(90, 200), (650, 200), (744, 232), (744, 280), (0, 280), (0, 232)],
        props=[(130, 210, 95, 60, 28), (228, 210, 102, 60, 28), (455, 210, 95, 60, 28), (555, 210, 95, 60, 28),
               (368, 140, 54, 75, 20), (315, 190, 42, 25, 14), (433, 190, 42, 25, 14), (18, 250, 54, 30, 16),
               (698, 250, 46, 30, 16)],
        exits=[('Corridor & Entrance', (336, 270, 108, 10))],
        hotspots=[('Examine the founder bust', (372, 140, 46, 70)), ('Read the open ledger', (160, 210, 50, 24)),
                  ('Balcony (closed at night)', (20, 120, 60, 85))],
        spawns={'Corridor & Entrance': (390, 262, 'up')},
        actors=[('char_fox_idle_up_00', 390, 266), ('char_rowan_idle_down_00', 424, 242),
                ('char_clara_idle_right_00', 112, 266), ('npc_librarian_cat_idle_left_00', 676, 268)]),
    'Security Room': dict(
        size=(688, 280),
        walk=[(100, 200), (560, 200), (650, 214), (650, 280), (100, 280)],
        props=[(205, 150, 265, 65, 22), (255, 185, 55, 65, 14), (395, 185, 55, 65, 14), (0, 170, 100, 110, 30),
               (100, 60, 100, 140, 20), (480, 140, 80, 75, 20), (650, 200, 38, 80, 20)],
        exits=[('Corridor & Entrance', (572, 176, 58, 16))],
        hotspots=[('Review CCTV footage', (220, 30, 250, 120)), ('Check the visitor register', (230, 150, 70, 40)),
                  ('Read the duty roster', (500, 60, 70, 60))],
        spawns={'Corridor & Entrance': (600, 214, 'down')},
        actors=[('char_walter_idle_left_00', 520, 246), ('char_fox_idle_right_00', 150, 262)]),
    "Archivist's Office": dict(
        size=(744, 272),
        walk=[(90, 170), (680, 170), (744, 200), (744, 272), (0, 272), (0, 236)],
        props=[(320, 140, 240, 85, 35), (125, 140, 90, 45, 22), (265, 100, 40, 60, 14), (0, 80, 85, 150, 40),
               (110, 60, 25, 100, 10), (630, 60, 35, 115, 12), (20, 240, 50, 32, 18), (708, 235, 36, 37, 18)],
        exits=[('Corridor & Entrance', (690, 160, 45, 20))],
        hotspots=[('Examine the manuscript (12 pages)', (410, 130, 70, 30)),
                  ('Read the notes on the side desk', (140, 120, 60, 30)), ('Study the framed map', (560, 10, 70, 60)),
                  ("Search Elias's coat", (630, 70, 40, 90))],
        spawns={'Corridor & Entrance': (700, 220, 'left')},
        actors=[('char_fox_idle_left_00', 600, 246), ('char_rowan_idle_right_00', 262, 244)]),
    'Restricted Archive': dict(
        size=(688, 270),
        walk=[(100, 175), (590, 175), (600, 270), (95, 270)],
        props=[(140, 160, 88, 105, 30), (470, 205, 120, 65, 25), (262, 215, 30, 36, 14)],
        exits=[('Corridor & Entrance', (300, 262, 120, 8)), ('Old Records Annex (locked: annex key)', (330, 172, 90, 14))],
        hotspots=[('Inspect the padlocked cage', (325, 50, 100, 130)), ('Read the flood records', (480, 200, 100, 30)),
                  ('Search the archive cart', (150, 170, 90, 40))],
        spawns={'Corridor & Entrance': (360, 258, 'up'), 'Old Records Annex': (375, 200, 'down')},
        actors=[('char_edgar_idle_left_00', 330, 236), ('char_fox_idle_up_00', 410, 262)]),
    'Old Records Annex': dict(
        size=(744, 320),
        walk=[(150, 170), (640, 170), (640, 320), (150, 320)],
        props=[(255, 183, 280, 112, 30), (0, 150, 150, 170, 60), (640, 100, 104, 220, 60)],
        exits=[('Restricted Archive', (300, 312, 150, 8))],
        hotspots=[('Study the evidence board', (270, 20, 280, 120)), ('Examine the drainage plans', (330, 200, 140, 50)),
                  ('Wind the gramophone', (650, 90, 80, 80))],
        spawns={'Restricted Archive': (380, 306, 'up')},
        actors=[('char_elias_idle_down_00', 200, 250), ('char_fox_idle_left_00', 610, 300)]),
    'Corridor & Entrance': dict(
        size=(688, 320),
        walk=[(90, 225), (300, 225), (420, 180), (560, 180), (640, 240), (688, 290), (688, 320), (0, 320), (0, 300),
              (90, 300)],
        props=[(0, 230, 80, 80, 20), (140, 228, 145, 57, 25), (285, 170, 75, 100, 30), (615, 120, 65, 180, 30),
               (355, 205, 35, 30, 12)],
        exits=[('Restricted Archive', (495, 170, 50, 20)), ('Library', (380, 312, 140, 8)),
               ('Security Room', (90, 230, 40, 70)), ("Archivist's Office", (640, 290, 48, 30))],
        hotspots=[('Read the noticeboard', (190, 130, 80, 70)), ('Ashford Heritage banner', (120, 70, 60, 120))],
        spawns={'Library': (450, 306, 'up'), 'Security Room': (120, 280, 'right'),
                "Archivist's Office": (650, 306, 'left'), 'Restricted Archive': (520, 196, 'down')},
        actors=[('char_edgar_idle_right_00', 250, 304), ('char_fox_idle_up_00', 460, 290)]),
}


def export():
    rooms = {}
    for n, r in ROOMS.items():
        rooms[n] = dict(size=r['size'], walk=r['walk'],
                        occluders=[dict(rect=(x, y, w, h), depth=y + h) for x, y, w, h, f in r['props']],
                        blockers=[(x, y + h - f, w, f) for x, y, w, h, f in r['props']],
                        exits=[dict(to=t, rect=rc) for t, rc in r['exits']],
                        hotspots=[dict(label=t, rect=rc) for t, rc in r['hotspots']],
                        spawns=r['spawns'], actors=r['actors'])
    return {'character_scale': CHARACTER_SCALE, 'shadow': SHADOW, 'rooms': rooms}


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'rooms_playable.json')
    json.dump(export(), open(out, 'w'), indent=1)
    print('ok')
