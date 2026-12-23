"""Game screens traced from the user's mockups (reference/ui-mockups/*.png) at 2 px per pixel in the project palette.

Writes assets/ui/screens/<name>.png and screens.json (hotspots in mockup pixels, 1920x1080 space).
Run:  python art/gen_screens.py
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from trace import trace, render  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))   # project root (tools/art/..)
OUT = os.path.join(ROOT, 'assets', 'ui', 'screens')
SRC = {os.path.basename(f).split('— ')[-1].split(' ')[0].lower(): f for f in glob.glob(os.path.join(ROOT, 'reference', 'ui-mockups', '*mockup*.png'))}
# name -> (mockup key, crop box in 1920x1080 mockup pixels)
SCREENS = {
    'title': ('title', (0, 0, 1920, 1080)),
    'case_select': ('case', (0, 0, 1920, 1080)),
    'pause_panel': ('pause', (405, 165, 1517, 971)),        # just the paper panel, overlaid on the current room
}
# hotspots: [x0, y0, x1, y1] in mockup pixels (pause relative to the crop)
HOT = {
    'title': {'continue': [150, 662, 830, 738], 'originals': [150, 750, 830, 825], 'settings': [150, 835, 830, 908],
              'credits': [150, 920, 830, 992], 'sound': [1600, 920, 1690, 1005], 'music': [1705, 920, 1795, 1005],
              'fullscreen': [1808, 920, 1895, 1005]},
    'case_select': {'tab_originals': [140, 98, 548, 180], 'tab_community': [1118, 98, 1445, 180], 'tab_office': [1475, 98, 1795, 180],
                    'case_001': [162, 228, 1332, 465], 'case_002': [162, 488, 1332, 670], 'case_003': [162, 692, 1332, 875],
                    'enter': [507, 918, 940, 1010], 'back': [972, 918, 1272, 1010], 'info': [1308, 918, 1415, 1012],
                    'settings': [1448, 918, 1555, 1012]},
    'pause_panel': {k: [v[0] - 405, v[1] - 165, v[2] - 405, v[3] - 165] for k, v in {
        'resume': [455, 335, 993, 407], 'save': [455, 420, 993, 490], 'load': [455, 502, 993, 572], 'settings': [455, 585, 993, 655],
        'abandon': [455, 668, 993, 738], 'music': [1312, 345, 1390, 415], 'sound': [1312, 425, 1390, 497],
        'fullscreen': [1312, 507, 1390, 580], 'text_speed': [1255, 595, 1452, 632], 'subtitles': [1312, 657, 1390, 730],
        'slot1': [455, 768, 780, 860], 'slot2': [797, 768, 1122, 860], 'slot3': [1138, 768, 1465, 860]}.items()},
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for name, (key, box) in SCREENS.items():
        w, h = (box[2] - box[0]) // 2, (box[3] - box[1]) // 2
        render(trace(SRC[key], box, w, h), 1).save(os.path.join(OUT, name + '.png'))
        meta[name] = dict(file=f'ui/screens/{name}.png', w=w, h=h, mockupScale=2, hotspots=HOT[name])
        print(name, w, h)
    json.dump(meta, open(os.path.join(OUT, 'screens.json'), 'w'), indent=1)
