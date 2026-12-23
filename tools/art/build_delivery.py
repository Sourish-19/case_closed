"""Build the engine-ready delivery tree  <project>/assets/  from art/out.

  characters/<id>/<anim>_<dir>.png   horizontal strip, every frame registered on the same foot anchor
  characters/<id>/<id>.json          frame size, order, fps, foot anchor per animation
  portraits/ rooms/<id>/ furniture/ evidence/ ui/ animations/
  cinematics/blackwater/bwNN_x/      background.png + one transparent frame sheet per effect layer + scene.json
  manifest.json                      every asset: id, path, size, category, usage
Re-run any time:  python art/build_delivery.py
"""
import glob, json, os, re, shutil, sys
from collections import defaultdict
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # project root (tools/art/..)
PNG = os.path.join(HERE, 'out', 'png')
BWO = os.path.join(HERE, 'out', 'blackwater')
A = os.path.join(ROOT, 'assets')
MAN = []
FPS = {'walk': 12, 'idle': 2, 'sit': 1, 'talk': 6, 'read': 2, 'write': 4, 'examine': 4, 'present': 4}


def rel(p):
    return os.path.relpath(p, A).replace('\\', '/')


def add(path, cat, usage, **kw):
    w, h = Image.open(path).size
    MAN.append(dict(id=os.path.splitext(rel(path))[0].replace('/', '.'), path=rel(path), w=w, h=h, category=cat, usage=usage, **kw))


def cp(src, dst, cat, usage, **kw):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    add(dst, cat, usage, **kw)


# ---------------------------------------------------------------- characters
def characters():
    groups = defaultdict(list)          # (who, anim, dir) -> frames
    for f in sorted(glob.glob(os.path.join(PNG, '*.png'))):
        n = os.path.basename(f)[:-4]
        m = re.match(r'(char|npc)_(.+?)_(walk|idle|sit|talk|read|write|examine|present|action)_?([a-z]*)_?(\d+)$', n)
        if not m:
            continue
        kind, who, anim, d, i = m.groups()
        who = who if kind == 'char' else 'npc_' + who
        who = 'detective' if who == 'fox' else who
        groups[(who, anim, d or 'down')].append(f)
    meta = defaultdict(dict)
    for (who, anim, d), files in sorted(groups.items()):
        ims = [Image.open(f).convert('RGBA') for f in files]
        boxes = [im.getbbox() or (0, 0, im.width, im.height) for im in ims]
        # register: feet (bbox bottom, bbox centre x) land on the same point in every frame
        left = max((b[0] + b[2]) // 2 for b in boxes)
        right = max(b[2] - (b[0] + b[2]) // 2 for b in boxes)
        up = max(b[3] - b[1] for b in boxes)
        fw, fh = left + right + 2, up + 2
        ax, ay = left + 1, up + 1
        sheet = Image.new('RGBA', (fw * len(ims), fh), (0, 0, 0, 0))
        for k, (im, b) in enumerate(zip(ims, boxes)):
            cx = (b[0] + b[2]) // 2
            sheet.alpha_composite(im.crop(b), (k * fw + ax - (cx - b[0]), ay - (b[3] - b[1])))
        out = os.path.join(A, 'characters', who, f'{anim}_{d}.png')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sheet.save(out)
        fps = FPS.get(anim, 4)
        meta[who][f'{anim}_{d}'] = dict(file=os.path.basename(out), frameWidth=fw, frameHeight=fh, frames=len(ims),
                                         order=list(range(len(ims))), fps=fps, loop=anim != 'action',
                                         footAnchor=[ax, ay])
        add(out, 'character', f'{who} {anim} {d}', frames=len(ims), frameWidth=fw, frameHeight=fh, fps=fps, footAnchor=[ax, ay])
    for f in sorted(glob.glob(os.path.join(PNG, 'char_fox_action_*.png'))):
        cp(f, os.path.join(A, 'characters', 'detective', 'poses', os.path.basename(f)[16:]), 'character',
           'detective single pose: ' + os.path.basename(f)[16:-4])
    for who, anims in meta.items():
        walks = [Image.open(os.path.join(A, 'characters', who, f'walk_{d}.png')) for d in ('down', 'right', 'up', 'left')
                 if f'walk_{d}' in anims]
        if walks:                                   # preview: all walk directions side by side, 3x, real timing
            fw = max(anims[f'walk_{d}']['frameWidth'] for d in ('down', 'right', 'up', 'left') if f'walk_{d}' in anims)
            fh = max(im.height for im in walks)
            gif = []
            for k in range(4):
                fr = Image.new('RGBA', (fw * len(walks), fh), (40, 34, 46, 255))
                for j, im in enumerate(walks):
                    w1 = im.width // 4
                    fr.alpha_composite(im.crop((k * w1, 0, (k + 1) * w1, im.height)), (j * fw, fh - im.height))
                gif.append(fr.resize((fr.width * 3, fr.height * 3), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
            pv = os.path.join(A, 'characters', who, 'preview_walk.gif')
            gif[0].save(pv, save_all=True, append_images=gif[1:], duration=125, loop=0)
        p = os.path.join(A, 'characters', who, f'{who}.json')
        json.dump(dict(id=who, scaleInRooms=2, walkSpeed1x={'side': 24, 'vertical': 18, 'unit': 'px/s at 1x; double at scaleInRooms 2'}, animations=anims,
                       notes='footAnchor = pixel inside each frame that sits on the floor point; walk speed ~1 px per game-frame at 2x keeps feet planted at 8 fps'),
                  open(p, 'w'), indent=1)


# ---------------------------------------------------------------- flat categories
def flat():
    rules = [(r'^portrait_|^avatar_', 'portraits', 'portrait', 'dialogue portrait / avatar'),
             (r'^(prop|door|window|tile)_', 'furniture', 'furniture', 'room prop / tile (separate from backgrounds)'),
             (r'^ev_', 'evidence', 'evidence', 'evidence icon'),
             (r'^ui_nb_(open_anim|page_turn)', 'animations', 'animation', 'notebook animation frame'),
             (r'^(ui_|keyart_)', 'ui', 'ui', 'interface component'),
             (r'^story_', 'cinematics/story', 'cinematic', 'storyboard frame')]
    for f in sorted(glob.glob(os.path.join(PNG, '*.png'))):
        n = os.path.basename(f)
        for rx, folder, cat, usage in rules:
            if re.match(rx, n):
                cp(f, os.path.join(A, folder, n), cat, usage)
                break


# ---------------------------------------------------------------- rooms
def rooms():
    play = {}
    p = os.path.join(HERE, 'out', 'rooms_playable.json')
    if os.path.exists(p):
        for name, r in json.load(open(p, encoding='utf8', errors='replace'))['rooms'].items():
            play[frozenset(w.rstrip('s') for w in re.findall(r'[a-z]+', name.lower()) if len(w) > 2)] = r
    for f in sorted(glob.glob(os.path.join(PNG, 'scene_*.png'))):
        rid = re.sub(r'\W+', '_', os.path.basename(f)[6:-4]).strip('_').lower()
        d = os.path.join(A, 'rooms', rid)
        cp(f, os.path.join(d, 'background.png'), 'room', f'{rid} background (no characters baked in)')
        words = set(w.rstrip('s') for w in re.findall(r'[a-z]+', rid) if len(w) > 2)
        data = next((v for k, v in play.items() if k and k <= words), None)
        gen = dict(id=rid, background='background.png', size=data.get('size') if data else None,
                       walkable=data.get('walk') if data else None,
                       collision=data.get('blockers') if data else None,
                       occluders=data.get('occluders') if data else None,
                       spawns=data.get('spawns') or data.get('actors') if data else None,
                       doors=data.get('exits') if data else None,
                       interactions=data.get('hotspots') if data else None,
                       depthScale=data.get('depthScale') if data else None,
                       notes='walkable = floor polygon; collision rects [x,y,w,h] are not baked into art; occluder = slice of background drawn above actors whose feet y < depth',
                       todo=None if data else 'walkable/collision/doors to be authored')
        # hand-tuned room data wins: values already in assets/rooms/<id>/room.json (walkable, furniture, props,
        # interactions, doors, spawns, depthScale...) are kept; generated values only fill keys that are missing or null
        out = os.path.join(d, 'room.json')
        if os.path.exists(out):
            try: old = json.load(open(out, encoding='utf8'))
            except ValueError: old = {}
            for k, v in old.items():
                if v is not None: gen[k] = v      # an existing value wins, even an empty one (e.g. occluders emptied on purpose)
            if gen.get('walkable'): gen['todo'] = None
        json.dump(gen, open(out, 'w', encoding='utf8'), indent=1)


# ---------------------------------------------------------------- blackwater layers
def blackwater():
    sys.path.insert(0, HERE)
    import blackwater as BW
    bases = json.load(open(os.path.join(BWO, 'bases.json')))
    names = {'BW01': 'bw01_before', 'BW02': 'bw02_warning', 'BW03': 'bw03_storm', 'BW04': 'bw04_flood',
             'BW05': 'bw05_rescue', 'BW06': 'bw06_aftermath', 'BW07': 'bw07_history', 'BW08': 'bw08_present'}
    groups = {'water_frames': ['fx_shimmer', 'fx_crests', 'fx_ripples'], 'debris': ['fx_debris'],
              'lights': ['fx_flicker'], 'lightning': ['fx_lightning'], 'leaves': ['fx_leaves'],
              'rain_overlay': ['fx_rain', 'fx_splash']}
    allfx = [n for g in groups.values() for n in g]
    orig = {n: getattr(BW, n) for n in allfx}
    for sid, folder in names.items():
        d = os.path.join(A, 'cinematics', 'blackwater', folder)
        os.makedirs(d, exist_ok=True)
        layers = [dict(name='background', file='background.png', static=True)]
        if sid in BW.LENGTH:
            N = BW.LENGTH[sid]
            BW.to_img(bases[sid]).save(os.path.join(d, 'background.png'))
            for lname, fns in groups.items():
                for n in allfx:
                    setattr(BW, n, orig[n] if n in fns else (lambda *a, **k: None))
                ovs = BW.scene_frames(sid, bases[sid], N)
                if not any(k for ov in ovs for row in ov for k in row):
                    continue
                cols = 8
                sheet = Image.new('RGBA', (BW.W * cols, BW.H * ((N + cols - 1) // cols)), (0, 0, 0, 0))
                for i, ov in enumerate(ovs):
                    sheet.paste(BW.to_img(ov), ((i % cols) * BW.W, (i // cols) * BW.H))
                sheet.save(os.path.join(d, f'{lname}.png'))
                layers.append(dict(name=lname, file=f'{lname}.png', frames=N, columns=cols, fps=BW.FPS, loop=True))
            for n in allfx:
                setattr(BW, n, orig[n])
            loop, title = True, BW.TITLES[sid]
        else:                                   # BW07 / BW08 come from blackwater_story.py as base + overlay
            src = os.path.join(BWO, sid)
            a = json.load(open(os.path.join(src, 'anim.json')))
            shutil.copyfile(os.path.join(src, 'base.png'), os.path.join(d, 'background.png'))
            shutil.copyfile(os.path.join(src, 'fx_sheet.png'), os.path.join(d, 'overlay_frames.png'))
            layers.append(dict(name='overlay_frames', file='overlay_frames.png', frames=a['frames'], columns=a['columns'],
                               fps=a['fps'], loop=a['loop'], note='papers / dissolve / title, plays once'))
            if sid == 'BW08':
                amb = os.path.join(BWO, 'BW08_ambient')
                shutil.copyfile(os.path.join(amb, 'fx_sheet.png'), os.path.join(d, 'ambient_frames.png'))
                aa = json.load(open(os.path.join(amb, 'anim.json')))
                layers.append(dict(name='ambient_frames', file='ambient_frames.png', frames=aa['frames'], columns=aa['columns'],
                                   fps=aa['fps'], loop=True, note='after overlay_frames ends'))
            loop, title = False, a.get('title') or folder
        json.dump(dict(id=folder, title=title, frameWidth=480, frameHeight=270, pixelScale=4, render='nearest',
                       layers=layers, loop=loop,
                       notes='Draw layers in order. buildings/foreground are part of background (single traced plane). '
                             'Reveal as an independent historical fragment; no spoilers in captions.'),
                  open(os.path.join(d, 'scene.json'), 'w'), indent=1)
        for L in layers:
            add(os.path.join(d, L['file']), 'cinematic', f'{folder} {L["name"]}', frames=L.get('frames', 1), fps=L.get('fps'))
    if os.path.exists(os.path.join(BWO, 'Blackwater_Backstory.mp4')):
        shutil.copyfile(os.path.join(BWO, 'Blackwater_Backstory.mp4'), os.path.join(A, 'cinematics', 'blackwater', 'preview.mp4'))


if __name__ == '__main__':
    # update in place: never delete assets/. It also holds work added directly there (evidence art the user dropped in,
    # prop overlays, backdrops, book animation sheets, prologue scenes, hand-tuned room.json) that this script cannot rebuild.
    os.makedirs(A, exist_ok=True)
    for sub in ('audio',):
        os.makedirs(os.path.join(A, sub), exist_ok=True)
    characters(); flat(); rooms(); blackwater()
    import subprocess                                  # evidence close-up templates (art/gen_evidence.py) live inside assets/
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_evidence.py')], check=True)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_title_anim.py')], check=True)   # animated onboarding cover
    for t in json.load(open(os.path.join(A, 'evidence', 'docs', 'templates.json'))).values():
        add(os.path.join(A, t['file']), 'evidence_template', 'evidence close-up template; text regions in templates.json', regions=t['regions'])
    json.dump(dict(project='CASE CLOSED: Original 001', pixelRender='nearest', assets=MAN),
              open(os.path.join(A, 'manifest.json'), 'w'), indent=1)
    cats = defaultdict(int)
    for m in MAN:
        cats[m['category']] += 1
    print(len(MAN), dict(cats))
