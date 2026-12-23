"""Build the offline, A4 CASE CLOSED brand kit from the local art library.

Run from any directory: python tools/brandkit/build.py
Existing art remains untouched. Generated assets, catalog and HTML live here.
"""
from pathlib import Path
from collections import defaultdict, Counter
import base64, html, json, re, shutil, random
import xml.etree.ElementTree as ET
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent   # project root (tools/brandkit/..)
ART=ROOT/'tools'/'art'
ASSETS=HERE/'assets'
ASSETS.mkdir(exist_ok=True)
GAME=ASSETS/'game'; GAME.mkdir(exist_ok=True)
SVG=ASSETS/'revised'; SVG.mkdir(exist_ok=True)
PAGES=[]; CATALOG={}; CHAPTERS=[]
STATES=['default','hover','pressed','selected','disabled','locked']

def esc(s): return html.escape(str(s),quote=True)
def title(s):
    s=re.sub(r'^(ui_|char_|npc_|portrait_|avatar_|prop_|ev_|scene_|tile_)','',s)
    return s.replace('_',' ').replace(' - ',' / ').strip().title()
def norm(s): return re.sub('[^a-z0-9]','',s.lower())
def add_asset(id,path,w,h,source,kind='export'):
    CATALOG[id]=dict(id=id,title=title(id),src=path,width=w,height=h,source=source,kind=kind,pages=[])

for p in sorted((ART/'out'/'png').glob('*.png')):
    shutil.copy2(p,GAME/p.name)
    with Image.open(p) as im: w,h=im.size
    add_asset(p.stem,'assets/game/'+p.name,w,h,str(p.relative_to(ROOT)))

# Read atlas-only assets too, including the custom stone wall frames. Prefer the
# exported/traced PNG when both exist, so older atlases cannot overwrite updates.
known={norm(k) for k in CATALOG}
for p in sorted((ART/'out').glob('atlas*.png')):
    with Image.open(p) as atlas:
        raw=atlas.info.get('cc')
        if not raw: continue
        manifest=json.loads(raw)
        for section in manifest.get('sections',[]):
            for item in section.get('items',[]):
                name,_,x,y,w,h,*_=item
                if norm(name) in known or norm('ui_'+name) in known: continue
                alias=None
                story=re.match(r'^story_(\d+)\b',name)
                if story and 'story_'+story[1] in CATALOG: alias='story_'+story[1]
                if name.startswith('scene_'):
                    alias=next((k for k in CATALOG if k.startswith('scene_') and norm(k).replace('and','')==norm(name).replace('and','')),alias)
                if alias:
                    CATALOG[alias].setdefault('aliases',[]).append(name)
                    continue
                id=re.sub(r'[^a-zA-Z0-9_]+','_',name).strip('_')
                if id in CATALOG: continue
                dest=GAME/(id+'.png')
                atlas.crop((x,y,x+w,y+h)).save(dest)
                add_asset(id,'assets/game/'+dest.name,w,h,str(p.relative_to(ROOT))+' :: '+name,'atlas')
                known.add(norm(id))

# The recent redesigns are authoritative. Export their actual colored blocks as
# separate SVG rect elements; no raster image is embedded in these SVGs.
blocks=json.loads((ART/'out'/'reference_blocks'/'blocks.json').read_text())
containers=json.loads((ART/'out'/'reference_blocks'/'figma_state.json').read_text())['containers']
canvas={c['name']:(c['width'],c['height']) for c in containers}
for item in blocks['items']:
    name=item['name']; w,h=canvas[name]
    id='scene_University_Entrance' if name=='entrance' else 'ui_'+name
    if id not in CATALOG: continue
    ox,oy=item['offset']; k=item['cell']*item['scale']
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">']
    for x,y,bw,bh,c in item['rectangles']:
        color=''.join(f'{((c>>s)&15)*17:02x}' for s in [12,8,4])
        parts.append(f'<rect x="{ox+x*k:.4f}" y="{oy+y*k:.4f}" width="{bw*k:.4f}" height="{bh*k:.4f}" fill="#{color}" fill-opacity="{(c&15)/15:.4f}"/>')
    parts.append('</svg>'); (SVG/(id+'.svg')).write_text(''.join(parts))
    CATALOG[id].update(src='assets/revised/'+id+'.svg',width=w,height=h,kind='revised-vector',source='art/out/reference_blocks/blocks.json')
admin=ART/'out'/'administration_blocks'/'administration_final_size.svg'
shutil.copy2(admin,SVG/'scene_Administration_Office.svg')
CATALOG['scene_Administration_Office'].update(src='assets/revised/scene_Administration_Office.svg',width=3104,height=1293,kind='revised-vector',source=str(admin.relative_to(ROOT)))
admin_root=ET.parse(admin).getroot()
counter=next(g for g in admin_root if g.attrib.get('id')=='office_counter_final_size')
occluder=ET.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','viewBox':'0 0 3104 1293','width':'3104','height':'1293'})
occluder.append(counter)
ET.ElementTree(occluder).write(SVG/'office-counter.svg',encoding='unicode')
for name in ['entrance','administration','cover']:
    src=ART/'out'/f'fitted_border_{name}.svg'
    shutil.copy2(src,SVG/src.name)
    w,h={'entrance':(3232,1459),'administration':(3232,1422),'cover':(2690,1568)}[name]
    add_asset('border_fitted_'+name,'assets/revised/'+src.name,w,h,str(src.relative_to(ROOT)),'revised-vector')

from notebook_theme import build_theme
build_theme(ROOT, ASSETS)

# Crop windows over the existing cover artwork are SVG layout, preserving the
# original pixel drawing. The source screenshot's red markup is never included.
cover=GAME/'keyart_cover_case_closed.png'
b64=base64.b64encode(cover.read_bytes()).decode()
cw,ch=Image.open(cover).size
for name,box in [('cover-world',(202,57,225,183)),('cover-moon',(299,0,48,46)),('cover-leaves',(0,0,220,45))]:
    x,y,w,h=box
    (ASSETS/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"><image width="{cw}" height="{ch}" href="data:image/png;base64,{b64}" style="image-rendering:pixelated"/></svg>')
logo=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 40 188 84" shape-rendering="crispEdges">']
pixels=Image.open(cover).convert('RGB')
for y in range(40,124):
    for x in range(18,206):
        r,g,b=pixels.getpixel((x,y))
        if y<44 or (x<45 and y<76):continue
        if (r>170 and g>130 and b>75) or (r>125 and g>70 and b<150 and r>g*1.15) or (y>=113 and r>80 and r>g*1.5):
            logo.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{r:02x}{g:02x}{b:02x}"/>')
logo.append('</svg>');(ASSETS/'cover-logo.svg').write_text(''.join(logo))
moon=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="299 10 43 40" shape-rendering="crispEdges">']
for y in range(10,50):
    for x in range(299,342):
        r,g,b=pixels.getpixel((x,y))
        if r>140 and g>130 and b>100:moon.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{r:02x}{g:02x}{b:02x}"/>')
moon.append('</svg>');(ASSETS/'cover-moon.svg').write_text(''.join(moon))

def image(id,cls='',alt=None):
    a=CATALOG[id]
    return f'<img class="pixel {cls}" src="{a["src"]}" alt="{esc(alt or a["title"])}" width="{a["width"]}" height="{a["height"]}" decoding="async">'
def card(id):
    a=CATALOG[id]
    return f'<figure class="asset" data-asset="{esc(id)}"><a class="specimen" href="{a["src"]}" target="_blank" rel="noopener" aria-label="Open {esc(a["title"])}">{image(id)}</a><figcaption><b>{esc(a["title"])}</b><code>{esc(id)}</code><small>{a["width"]:g} × {a["height"]:g}</small></figcaption></figure>'
def page(chapter,title_,body,ids=(),layout='',subtitle=''):
    number=len(PAGES)+1; pid=f'folio-{number:03d}'
    if chapter not in [c['name'] for c in CHAPTERS]:CHAPTERS.append(dict(name=chapter,page=number,id=pid))
    for id in ids:
        if number not in CATALOG[id]['pages']: CATALOG[id]['pages'].append(number)
    PAGES.append(dict(number=number,id=pid,chapter=chapter,title=title_,body=body,layout=layout,subtitle=subtitle,assets=list(ids)))
    return number
def sheet(chapter,title_,ids,per=20,cols=4,layout='',subtitle=''):
    groups=max(1,(len(ids)+per-1)//per)
    base,remainder=divmod(len(ids),groups)
    start=0
    for group in range(groups):
        count=base+(group<remainder);part=ids[start:start+count];start+=count
        suffix='' if groups==1 else f' / {group+1:02d}'
        page(chapter,title_+suffix,f'<div class="asset-grid cols-{min(cols,len(part))}" style="--rows:{(len(part)+cols-1)//cols}">'+''.join(card(id) for id in part)+'</div>',part,layout,subtitle)

page('Cover','CASE CLOSED', '<img class="approved-cover" src="assets/cover-approved.png" alt="CASE CLOSED ? Game Art & Visual Design Bible, Original 001: The Thirteenth Page">',layout='cover')
page('Field guide','Inside the case file','__CONTENTS__',layout='contents',subtitle='A complete working reference for the world of CASE CLOSED.')
page('Brand foundations','A mystery in warm light',f'<div class="identity-mark"><img src="assets/cover-logo.svg" alt="CASE CLOSED wordmark"></div><p class="lead">A detective’s notebook. A university after dark. Every object holds a possible clue.</p><div class="principles"><div><span>01</span><h3>Observe the small things</h3><p>Keep silhouettes clear, expressions readable and evidence easy to distinguish.</p></div><div><span>02</span><h3>Light leads the eye</h3><p>Amber lamps, brass highlights and parchment contrast with the cool night palette.</p></div><div><span>03</span><h3>Keep a handmade record</h3><p>Leather, paper, ink and worn stone connect the interface to the detective’s world.</p></div></div><aside class="field-note">The design language comes from the supplied game art. Editorial typography and page layouts in this kit are presentation treatments.</aside>',layout='identity')
palette=json.loads((ART/'palette.json').read_text())
swatches=''.join(f'<div class="swatch"><div style="background:#{color}"></div><b>#{color}</b><small>Palette key {esc(key)}</small></div>' for key,color in palette.items())
page('Brand foundations','The complete palette','<div class="swatch-grid">'+swatches+'</div><p class="fineprint">62 master palette entries from art/palette.json. Recent reference-based room and UI artwork also retains its own sampled colors; the palette is not a claim that every revised asset uses only these swatches.</p>',layout='palette',subtitle='Ink, walnut, burgundy, moonlight, brass and parchment.')
page('Brand foundations','Type, marks & material', '<div class="type-sample"><small>EDITORIAL DISPLAY / GEORGIA</small><h2>The Thirteenth Page</h2><p>Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm<br>0123456789 · ! ? &amp;</p></div><div class="type-sample sans"><small>SUPPORTING TEXT / SYSTEM SANS</small><h3>Look closely. Record everything.</h3><p>Readable captions, navigation and asset notes keep the artwork in focus.</p></div><div class="type-sample mono"><small>ASSET IDENTIFIERS / MONOSPACE</small><p>char_fox_idle_down_00<br>ui_btn_primary_selected</p></div><div class="material-row"><div class="material ink">Ink<br><code>#211C26</code></div><div class="material burgundy">Leather<br><code>#692A2F</code></div><div class="material brass">Brass<br><code>#D5B47B</code></div><div class="material paper">Paper<br><code>#EADDC1</code></div></div><aside class="field-note">Preserve the illustrated CASE CLOSED wordmark. Keep a clear margin around it and place it on a quiet, dark field. The editorial fonts here are not a new game font specification.</aside>',layout='type')

# Cast, portraits and every animation frame, with no unlisted sprite omissions.
characters=defaultdict(list)
for id in CATALOG:
    m=re.match(r'^(char_[^_]+|npc_[^_]+_[^_]+)',id)
    if m: characters[m[1]].append(id)
names={'char_fox':'The Detective','char_rowan':'Inspector Rowan','char_walter':'Walter','char_clara':'Clara','char_elias':'Elias Voss','char_alden':'Professor Alden','char_edgar':'Edgar'}
for key,ids in sorted(characters.items(),key=lambda x:(x[0]!='char_fox',x[0])):
    ids.sort(key=lambda id: (id.split(key+'_')[-1].split('_')[0],id))
    sheet('Cast & movement',names.get(key,title(key)),ids,28,4,'sprites',f'{len(ids)} exported poses and frames / '+key)
portraits=[id for id in CATALOG if id.startswith(('portrait_','avatar_'))]
sheet('Portraits & expressions','Faces in the case file',portraits,16,4,'portraits','Portraits and compact avatars, with their exact asset identifiers.')

scenes=[id for id in CATALOG if id.startswith('scene_')]
notes={'scene_University_Entrance':('University entrance','The redesigned nighttime entrance: noticeboard, open gates, warm lanterns and the main doorway.'),'scene_Administration_Office':('Administration office','The redesigned reception counter, waiting area, ledger desk, key cabinet and corridor door.')}
for id in scenes:
    name,note=notes.get(id,(title(id),'Room artwork from the local game library. Keep navigation and character placement consistent with its furniture and floor plan.'))
    body=f'<figure class="scene-hero">{image(id)}<figcaption>{esc(id)}</figcaption></figure><div class="scene-details"><span class="stamp">LOCATION FILE</span><h3>{esc(name)}</h3><p>{esc(note)}</p><dl><dt>Canvas</dt><dd>{CATALOG[id]["width"]:g} × {CATALOG[id]["height"]:g}</dd><dt>Source</dt><dd>{"Current reference rebuild" if CATALOG[id]["kind"]=="revised-vector" else "Exported scene artwork"}</dd><dt>Display</dt><dd>Preserve aspect ratio and pixel edges.</dd></dl></div><aside class="field-note">Scene-only artwork. Playable placements are catalogued separately so actors and collision guides are not baked into the scene asset.</aside>'
    page('Rooms & locations',name.title(),body,[id],'scene')

# Playable composites are HTML layers, not flattened art. Include all layouts
# provided by the local playable manifest, with updated office and entrance.
playable=json.loads((ART/'out'/'rooms_playable.json').read_text())
def scene_key(name):
    return next((id for id in scenes if norm(id.removeprefix('scene_')).replace('and','')==norm(name).replace('and','')),None)
for name,room in playable.get('rooms',{}).items():
    sid=scene_key(name)
    if not sid:continue
    w,h=room['size']; actors=[]
    for aid,x,y in room.get('actors',[]):
        if aid in CATALOG:
            actors.append(f'<img class="actor pixel" src="{CATALOG[aid]["src"]}" alt="{esc(title(aid))}" style="left:{x/w*100:.3f}%;top:{y/h*100:.3f}%;width:{64/w*100:.3f}%">')
    body=f'<div class="playable-stage">{image(sid)}'+''.join(actors)+'</div><div class="scene-details"><h3>Walkable room study</h3><p>Character placements follow the local playable manifest. Collision and interaction data remain in the source JSON.</p><div class="tag-list">'+''.join(f'<span>{esc(x["label"])}</span>' for x in room.get('hotspots',[]))+'</div></div>'
    page('Playable room studies',name,body,[sid],'scene')
for sid,actors in [('scene_University_Entrance',[('npc_warden_wolf_idle_down_00',1665,715),('npc_gardener_hedgehog_idle_down_00',430,746),('char_fox_idle_up_00',1000,738)]),('scene_Administration_Office',[('npc_clerk_beaver_sit_down_00',360,355),('npc_professor_fox_idle_right_00',540,576),('char_fox_idle_up_00',1300,585)])]:
    office='Administration' in sid; w,h=(1536,640) if office else (2016,864)
    layers=[]
    for aid,x,y in actors:
        if aid in CATALOG:layers.append(f'<img class="actor pixel" src="{CATALOG[aid]["src"]}" alt="{esc(title(aid))}" style="left:{x/w*100:.3f}%;top:{y/h*100:.3f}%;width:{(64 if office else 83)/w*100:.3f}%">')
    if office:layers.append('<img class="occluder pixel" src="assets/revised/office-counter.svg" alt="">')
    border='border_fitted_administration' if office else 'border_fitted_entrance'
    body=f'<div class="bordered-playable"><div class="playable-stage">{image(sid)}'+''.join(layers)+f'</div>{image(border,"room-border")}</div><div class="scene-details"><h3>Current room composition</h3><p>The latest room design with the existing cast placements and custom stone frame. This is an editable HTML composition; the underlying scene stays separate.</p></div>'
    page('Playable room studies',title(sid),body,[sid,border],'scene')

for chapter,prefixes,per,cols,layout in [
('Props & furniture',('prop_',),12,3,'props'),
('Architecture & tiles',('door_','window_','tile_'),12,3,'props'),
('Evidence & investigation',('ev_',),20,4,'evidence')]:
    ids=[id for id in CATALOG if id.startswith(prefixes)]
    sheet(chapter,chapter,ids,per,cols,layout,'Every asset is labelled for direct lookup in the game library.')

buttons=[id for id in CATALOG if id.startswith('ui_btn_')]
buttons.sort(key=lambda id:(re.sub(r'_(default|hover|pressed|selected|disabled|locked)$','',id),STATES.index(id.rsplit('_',1)[-1])))
sheet('Buttons & states','The button system',buttons,30,6,'buttons','Read each row: default / hover / pressed / selected / disabled / locked.')
icons=[id for id in CATALOG if id.startswith(('ui_icon_','ui_icbtn_'))]
sheet('Icons & navigation','Icons & navigation',icons,20,4,'icons','Framed controls and bare symbols are catalogued individually.')
notebook=[id for id in CATALOG if id.startswith('ui_nb_')]
for kind,label in [('open_anim','Opening the notebook'),('page_turn','Turning a page')]:
    ids=[f'ui_nb_{kind}_{i:02d}' for i in range(8)]
    if not all(id in CATALOG for id in ids):continue
    data=esc(json.dumps([CATALOG[id]['src'] for id in ids]))
    body=f'<div class="animation-demo" data-frames="{data}"><img class="pixel" src="{CATALOG[ids[0]]["src"]}" alt="Notebook animation preview"><button type="button" class="animate-toggle">Play sequence</button><span class="animation-frame">Frame 01 / 08</span></div><div class="asset-grid cols-4 filmstrip">'+''.join(card(id) for id in ids)+'</div><aside class="field-note">Eight fixed-canvas frames. Shared registration point: (210, 400) on a 512 × 512 canvas. The interactive preview uses a presentation tempo, not an engine timing specification.</aside>'
    page('The detective notebook',label,body,ids,'animation')
othernb=[id for id in notebook if not re.search(r'(open_anim|page_turn)_\d+',id)]
sheet('The detective notebook','Covers, pages & book states',othernb,6,2,'panels')
acc=[id for id in CATALOG if id.startswith('ui_acc_')]
sheet('Notebook accessories','Tabs, clips & annotations',acc,20,4,'icons')
covered=set(id for p in PAGES for id in p['assets'])
ui=[id for id in CATALOG if id.startswith('ui_') and id not in covered]
sheet('Dialogue & interface','Dialogue & interface parts',ui,6,2,'panels','Panels, frames, choice bars and small interaction details.')
borders=[id for id in CATALOG if id.startswith('border')]
sheet('Custom stone frames','Room borders',borders,4,2,'borders','Original stone-frame assets and the fitted entrance, office and cover variants.')
keyarts=[id for id in CATALOG if id.startswith('keyart_')]
for id in keyarts:
    page('Key art & story','Key art / '+title(id),f'<figure class="scene-hero">{image(id)}<figcaption>{esc(id)}</figcaption></figure><div class="scene-details"><h3>Illustrated identity</h3><p>Preserve the original wordmark, detective silhouette and warm-light / cool-night contrast when adapting this artwork to another format.</p></div>',[id],'scene')
stories=[id for id in CATALOG if id.startswith('story_')]
sheet('Key art & story','Story illustrations',stories,6,2,'panels')
covered=set(id for p in PAGES for id in p['assets'])
remaining=[id for id in CATALOG if id not in covered]
if remaining:sheet('Additional library assets','Additional library assets',remaining,12,3,'props','Additional named exports preserved from the local atlas manifests.')
page('Production notes','Keep the evidence intact','<div class="principles"><div><span>01</span><h3>Work from the named source</h3><p>Each specimen links to its local asset. Use the catalog JSON to find its source path, dimensions and pages.</p></div><div><span>02</span><h3>Respect the pixel grid</h3><p>Use nearest-neighbor sampling for game sprites. Keep proportions intact and avoid fractional scale when exporting engine sprites.</p></div><div><span>03</span><h3>Keep revisions explicit</h3><p>The redesigned entrance, office, 90 button states and 16 notebook animation frames take precedence in this edition. Their SVGs retain separate colored rectangle elements.</p></div><div><span>04</span><h3>Print the entire notebook</h3><p>Every sheet is A4 portrait: 210 × 297 mm. Use the supplied PDF or print at 100% with backgrounds enabled, headers disabled and no added margins.</p></div></div><aside class="field-note">Coverage is the complete local export library plus named atlas-only assets and fitted border variants. Figma-only changes not exported to this project cannot be audited while its tool access is unavailable.</aside>',layout='production')

for p in PAGES:
    if p['layout']=='scene':
        sid=next((id for id in p['assets'] if id.startswith('scene_')),None)
        if sid:
            p['body']+='<div class="scene-contact">'+''.join(f'<figure><img class="pixel" src="{CATALOG[sid]["src"]}" alt="{esc(CATALOG[sid]["title"])} detail {i+1}" style="object-position:{position}% center"><figcaption>DETAIL / {i+1:02d}</figcaption></figure>' for i,position in enumerate([18,82]))+'</div>'
assert all(a['pages'] for a in CATALOG.values()),'Uncatalogued asset'
chapter_list=[c for c in CHAPTERS if c['name'] not in ['Cover','Field guide']]
toc='<div class="contents-lead"><span class="stamp">ORIGINAL 001</span><p>Open the notebook. Follow the tabs. Every specimen has a name, a source and a place in the case file.</p></div><ol class="contents-list">'+''.join(f'<li><a href="#{c["id"]}"><span>{esc(c["name"])}</span><b>{c["page"]:02d}</b></a></li>' for c in chapter_list)+'</ol>'+f'<div class="catalog-total"><b>{len(CATALOG)}</b><span>named assets</span><b>{len(PAGES)}</b><span>A4 sheets</span></div>'
PAGES[1]['body']=toc
frames=[]
for p in PAGES:
    content=p['body'] if p['layout']=='cover' else f'<div class="sheet-content"><header><div class="eyebrow">CASE CLOSED <span>/{esc(p["chapter"].upper())}</span></div><h2>{esc(p["title"])}</h2>'+ (f'<p class="subtitle">{esc(p["subtitle"])}</p>' if p['subtitle'] else '')+f'</header><div class="page-body">{p["body"]}</div></div><footer><span>ORIGINAL 001 / THE THIRTEENTH PAGE</span><span>{p["number"]:03d}</span></footer>'
    frames.append(f'<article class="sheet {p["layout"]}" id="{p["id"]}" data-title="{esc(p["title"])}" aria-label="Page {p["number"]}: {esc(p["title"])}"><div class="page-tab">{p["number"]:02d}</div>{content}</article>')
nav=''.join(f'<a href="#{c["id"]}"><span>{esc(c["name"])}</span><b>{c["page"]:02d}</b></a>' for c in CHAPTERS)
html_doc='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><title>CASE CLOSED — Game Art &amp; Visual Design Bible</title><link rel="icon" href="assets/game/ui_nb_inventory_icon.png"><link rel="stylesheet" href="styles.css"></head><body><a class="skip-link" href="#book">Skip to the book</a><aside class="sidebar" aria-label="Brand kit navigation"><a class="brand" href="#folio-001"><span class="brand-icon">⌕</span><span>CASE CLOSED<small>THE FIELD EDITION</small></span></a><div class="edition-label">GAME ART &amp; VISUAL DESIGN BIBLE</div><label class="search-label" for="asset-search">Find an asset</label><input id="asset-search" type="search" placeholder="Character, button, scene…" autocomplete="off"><div id="search-status" aria-live="polite"></div><div id="search-results" hidden></div><nav>'''+nav+'''</nav><div class="sidebar-bottom"><a class="download" href="output/CASE-CLOSED-Brand-Kit.pdf" download>Download A4 PDF ↗</a><button id="print-book" type="button">Print this notebook</button><a href="catalog.json" download>Asset catalog JSON ↓</a><p>Built from the local game library.<br>Every sheet is A4 portrait.</p></div></aside><div class="topbar"><button id="toggle-nav" aria-label="Toggle navigation" aria-expanded="false">☰</button><span id="reading-position">Cover</span><div class="zoom-controls"><button id="zoom-out" aria-label="Zoom out">−</button><output id="zoom-level">100%</output><button id="zoom-in" aria-label="Zoom in">+</button></div><button id="prev-page" aria-label="Previous page">←</button><button id="next-page" aria-label="Next page">→</button></div><main id="book">'''+''.join(frames)+'''</main><script src="catalog.js"></script><script src="app.js"></script></body></html>'''
(HERE/'index.html').write_text(html_doc,encoding='utf-8')
catalog=dict(title='CASE CLOSED / Game Art & Visual Design Bible',format={'name':'A4 portrait','widthMm':210,'heightMm':297},chapters=CHAPTERS,pages=[{k:v for k,v in p.items() if k!='body'} for p in PAGES],assets=list(CATALOG.values()))
(HERE/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'catalog.js').write_text('window.BRANDKIT = '+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
summary=dict(pages=len(PAGES),assets=len(CATALOG),sourcePngs=len(list((ART/'out'/'png').glob('*.png'))),revisedVectors=sum(a['kind']=='revised-vector' for a in CATALOG.values()),chapters=len(CHAPTERS),uncatalogued=0)
(HERE/'build-summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary))
