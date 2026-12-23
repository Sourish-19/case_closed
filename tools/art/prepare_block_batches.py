"""Prepare bounded native-rectangle Figma calls; no raster uploads or fills."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent / 'out' / 'reference_blocks'
data = json.loads((ROOT / 'blocks.json').read_text())
state = json.loads((ROOT / 'figma_state.json').read_text())
containers = {c['target']: c for c in state['containers']}
DIGITS = '0123456789abcdefghijklmnopqrstuvwxyz'
VLQ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'


def vlq(n):
    out = ''
    while n >= 32:
        out += VLQ[(n & 31) | 32]
        n >>= 5
    return out + VLQ[n]


def encode(n, width):
    out = ''
    while n:
        n, rem = divmod(n, 36)
        out = DIGITS[rem] + out
    assert len(out) <= width
    return out.rjust(width, '0')


batches, pending, count = [], [], 0
for item in data['items']:
    rects = item['rectangles']
    at = 0
    while at < len(rects):
        take = min(6000 - count, len(rects) - at)
        pending.append(dict(container=containers[item['target']]['id'], target=item['target'], asset=item['name'],
                            name=f'Native blocks {at:05d}-{at + take - 1:05d}', offset=item['offset'],
                            step=item['cell'] * item['scale'], rects=rects[at:at + take], count=take))
        count += take
        at += take
        if count == 6000:
            batches.append(pending)
            pending, count = [], 0
if pending:
    batches.append(pending)

TEMPLATE = r'''
const page=await figma.getNodeByIdAsync('1:5');
if(!page||page.type!=='PAGE')throw new Error('Rooms & UI page missing');
await figma.setCurrentPageAsync(page);
const specs=__DATA__;
const colors=__COLORS__,alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
const parents=[];
for(const s of specs){const n=await figma.getNodeByIdAsync(s.container);if(!n||n.type!=='FRAME'||n.parent?.id!==s.target||!n.name.includes('pixel blocks'))throw new Error('Block container changed '+s.container);parents.push(n);}
const createdNodeIds=[],mutatedNodeIds=[],segments=[],paints={};
for(let si=0;si<specs.length;si++){
 const s=specs[si],parent=parents[si];
 const existing=parent.children.filter(c=>c.name===s.name);
 if(existing.length){if(existing.length!==1||existing[0].type!=='FRAME'||existing[0].children.length!==s.count)throw new Error('Incomplete prior block segment; inspect '+s.name);segments.push({id:existing[0].id,asset:s.asset,rectangles:s.count,reused:true});continue;}
 const group=figma.createFrame();parent.appendChild(group);group.name=s.name;group.resize(parent.width,parent.height);group.x=0;group.y=0;group.fills=[];group.strokes=[];group.clipsContent=true;createdNodeIds.push(group.id);mutatedNodeIds.push(parent.id);
 let pos=0,x=0,y=0;
 function readInt(){let v=0,shift=0,d;do{d=alphabet.indexOf(s.packed[pos++]);if(d<0)throw new Error('Invalid geometry');v|=(d&31)<<shift;shift+=5;}while(d&32);return v;}
 for(let k=0;k<s.count;k++){
  const dy=readInt();y+=dy;x=(dy?0:x)+readInt();const w=readInt()+1,h=readInt()+1,color=colors[readInt()];
  if(!paints[color])paints[color]=[{type:'SOLID',color:{r:((color>>12)&15)/15,g:((color>>8)&15)/15,b:((color>>4)&15)/15},opacity:(color&15)/15}];
  const r=figma.createRectangle();group.appendChild(r);r.set({name:'Block #'+color.toString(16).padStart(4,'0'),x:s.offset[0]+x*s.step,y:s.offset[1]+y*s.step,width:w*s.step,height:h*s.step,fills:paints[color],strokes:[]});createdNodeIds.push(r.id);
 }
 if(group.children.length!==s.count)throw new Error('Incorrect rectangle count');
 segments.push({id:group.id,asset:s.asset,rectangles:group.children.length,reused:false});
}
return {batch:__INDEX__,createdNodeIds,mutatedNodeIds,segments,rectangleCount:segments.reduce((s,x)=>s+x.rectangles,0)};
// END_REFERENCE_BLOCK_BATCH
'''

index = []
for number, specs in enumerate(batches):
    colors = sorted({r[4] for s in specs for r in s['rects']})
    lookup = {c: i for i, c in enumerate(colors)}
    for s in specs:
        px, py, packed = 0, 0, ''
        for x, y, w, h, color in s.pop('rects'):
            dy = y - py
            dx = x - (0 if dy else px)
            assert dy >= 0 and dx >= 0
            packed += ''.join(vlq(v) for v in [dy, dx, w - 1, h - 1, lookup[color]])
            px, py = x, y
        s['packed'] = packed
    code = TEMPLATE.replace('__DATA__', json.dumps(specs, separators=(',', ':'))).replace('__INDEX__', str(number)).replace('__COLORS__', json.dumps(colors, separators=(',', ':')))
    assert len(code) < 50000, (number, len(code))
    path = ROOT / f'batch_{number:03d}.js'
    path.write_text(code, encoding='utf-8')
    index.append(dict(index=number, file=path.name, rectangles=sum(x['count'] for x in specs),
                      assets=list(dict.fromkeys(x['asset'] for x in specs)), bytes=len(code.encode('utf-8'))))
(ROOT / 'batches.json').write_text(json.dumps(index, indent=2), encoding='utf-8')
print(json.dumps(dict(batches=len(index), rectangles=sum(x['rectangles'] for x in index), maxBytes=max(x['bytes'] for x in index))))
