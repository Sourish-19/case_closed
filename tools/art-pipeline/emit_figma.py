"""Emit use_figma scripts that build each asset as a component of rectangles.

Scale: 1 game pixel = 4 Figma units (portraits: 1 logical px = 12 units).
Usage: python emit_figma.py  -> writes out/figma/*.js and out/png/*.png
"""
import json
import os
from pix import PALETTE, encode_rects
import chars
import portraits
import props

S = 4
PAGE1 = '01 Characters & Portraits'
PAGE2 = '02 Environment & Evidence'
PORTRAIT_Y = 3200
LIMIT = 46000
OUT = os.path.join(os.path.dirname(__file__), 'out')

PAL = ''.join(k + v.lstrip('#') for k, v in PALETTE.items())
B64 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/'

TEMPLATE = r"""const PG=%PG%;
const PAL="%PAL%";const P={};for(let i=0;i<PAL.length;i+=7){const h=PAL.substr(i+1,6);P[PAL[i]]=[{type:'SOLID',color:{r:parseInt(h.slice(0,2),16)/255,g:parseInt(h.slice(2,4),16)/255,b:parseInt(h.slice(4,6),16)/255}}]}
const A="%B64%";const v=c=>A.indexOf(c);
const page=figma.root.children.find(p=>p.name===PG);await figma.setCurrentPageAsync(page);
const G=%DATA%;
const out={};
for(const [SEC,SX,SY,SW,SH,D] of G){
let sec=page.children.find(n=>n.type==='SECTION'&&n.name===SEC);
if(!sec){sec=figma.createSection();sec.name=SEC;page.appendChild(sec);}
sec.x=SX;sec.y=SY;sec.resizeWithoutConstraints(SW,SH);
let k=0;
for(const [n,w,h,s,x,y,d] of D){
const old=sec.children.find(c=>c.name===n);if(old)old.remove();
const c=figma.createComponent();c.name=n;c.resize(w*s,h*s);c.fills=[];c.clipsContent=false;
for(let i=0;i<d.length;i+=5){const r=figma.createRectangle();r.resize((v(d[i+2])+1)*s,(v(d[i+3])+1)*s);r.x=v(d[i])*s;r.y=v(d[i+1])*s;r.fills=P[d[i+4]];r.name=d[i+4];c.appendChild(r);}
sec.appendChild(c);c.x=x;c.y=y;k++;
}
out[SEC]={id:sec.id,components:k,total:sec.children.length};
}
return out;"""


def group_data(sec, sx, sy, sw, sh, items):
    return [sec, sx, sy, sw, sh, [[n, c.w, c.h, sc, x, y, encode_rects(c.to_rects())] for (n, c, sc, x, y) in items]]


def script(page, groups):
    return (TEMPLATE.replace('%PG%', json.dumps(page)).replace('%PAL%', PAL).replace('%B64%', B64)
            .replace('%DATA%', json.dumps(groups, separators=(',', ':'), ensure_ascii=False)))


def save_png(name, canvas, scale=1):
    os.makedirs(os.path.join(OUT, 'png'), exist_ok=True)
    canvas.to_image(scale).save(os.path.join(OUT, 'png', name + '.png'))


def character_jobs():
    jobs = []
    order = ['idle_00', 'idle_01', 'walk_00', 'walk_01', 'walk_02', 'walk_03']
    cw, chh, gap, pad, lab = 32 * S, 48 * S, 48, 64, 0
    for ci, key in enumerate(chars.CHARS):
        frames = dict(chars.all_frames(key))
        items = []
        for ri, d in enumerate(('down', 'left', 'right', 'up')):
            for col, o in enumerate(order):
                mode, f = o.split('_')
                name = f'char_{key}_{mode}_{d}_{f}'
                x = pad + col * (cw + gap) + (gap if col >= 2 else 0)
                y = pad + ri * (chh + gap)
                items.append((name, frames[name], S, x, y))
                save_png(name, frames[name])
        sw = pad * 2 + 6 * cw + 6 * gap
        sh = pad * 2 + 4 * chh + 3 * gap
        sx = (ci % 4) * (sw + 200)
        sy = (ci // 4) * (sh + 200)
        jobs.append((PAGE1, f'{chars.CHARS[key]["name"]} — char_{key}', sx, sy, sw, sh, items))
    return jobs


def portrait_jobs():
    jobs = []
    sc = S * 3
    cell, gap, pad = 32 * sc, 32, 64
    for ci, key in enumerate(portraits.BG):
        items = []
        for col, e in enumerate(portraits.EXPRESSIONS):
            c = portraits.portrait(key, e)
            name = f'portrait_{key}_{e}'
            items.append((name, c, sc, pad + col * (cell + gap), pad))
            save_png(name, c, 3)
        sw = pad * 2 + 6 * cell + 5 * gap
        sh = pad * 2 + cell
        jobs.append((PAGE1, f'{chars.CHARS[key]["name"]} — portraits', (ci % 2) * (sw + 200), PORTRAIT_Y + (ci // 2) * (sh + 160), sw, sh, items))
    return jobs


def prop_jobs():
    jobs = []
    cats = [('tiles', 'Tiles — floors 32×32, walls 32×64', PAGE2),
            ('architecture', 'Architecture — doors, windows, gates', PAGE2),
            ('props', 'Props & furniture', PAGE2),
            ('evidence', 'Evidence icons 32×32', PAGE2)]
    y_off = {PAGE2: 0}
    for cat, title, page in cats:
        names = [n for n, (c, _) in props.ASSETS.items() if c == cat]
        canv = [(n, props.ASSETS[n][1]()) for n in names]
        pad, gap = 64, 64
        maxw = 2600 if cat == 'props' else 3000
        x = pad; y = pad; rowh = 0; items = []
        for n, c in canv:
            w, h = c.w * S, c.h * S
            if x + w > maxw:
                x = pad; y += rowh + gap; rowh = 0
            items.append((n, c, S, x, y))
            save_png(n, c)
            x += w + gap; rowh = max(rowh, h)
        sh = y + rowh + pad
        jobs.append((page, title, 0, y_off[page], maxw + pad, sh, items))
        y_off[page] += sh + 160
    return jobs


def pack(jobs):
    out = []
    cur_page, cur = None, []
    def flush():
        if cur:
            out.append(script(cur_page, list(cur)))
    for (page, sec, sx, sy, sw, sh, items) in jobs:
        if page != cur_page:
            flush(); cur.clear(); cur_page = page
        pending = []
        for it in items:
            trial = cur + [group_data(sec, sx, sy, sw, sh, pending + [it])]
            if len(script(page, trial)) > LIMIT and (pending or cur):
                if pending:
                    cur.append(group_data(sec, sx, sy, sw, sh, pending))
                flush(); cur.clear(); pending = [it]
            else:
                pending.append(it)
        if pending:
            cur.append(group_data(sec, sx, sy, sw, sh, pending))
    flush()
    return out


if __name__ == '__main__':
    # Exports engine-ready PNGs to out/png (1 game px = 1 px; portraits 96x96).
    character_jobs(); portrait_jobs(); prop_jobs()
    print('PNGs written to', os.path.join(OUT, 'png'))
