"""Rebuild administration reference as individually editable solid vector blocks."""
from pathlib import Path
import ast,json,math
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'/'administration_blocks'
OUT.mkdir(exist_ok=True)
source=Path('C:/Users/Sourish/Downloads/export/CASE CLOSED — Administration Office (rebuilt room).png')
im=Image.open(source).convert('RGBA')
tree=ast.parse((ROOT/'rebuild_reference_blocks.py').read_text())
scope={'np':np,'math':math,'CELL':3}
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in ['grid','rectangles']:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'block_helpers','exec'),scope)
g=scope['grid'](im,0); blocks=scope['rectangles'](g)
(OUT/'counter_indices.json').write_text(json.dumps([i for i,(x,y,w,h,c) in enumerate(blocks) if y*3>=336 and y*3<462 and x*3>=33 and (x+w)*3<=618]))
w,h=im.size
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g id="administration_editable_blocks">']
for x,y,bw,bh,c in blocks:
    color=''.join(format(((c>>s)&15)*17,'02x') for s in [12,8,4])
    parts.append(f'<rect x="{x*3}" y="{y*3}" width="{min(bw*3,w-x*3)}" height="{min(bh*3,h-y*3)}" fill="#{color}" fill-opacity="{(c&15)/15:.4f}"/>')
parts.append('</g></svg>')
(OUT/'administration.svg').write_text(''.join(parts))
meta=dict(source=str(source),width=w,height=h,blocks=len(blocks),cell=3)
(OUT/'manifest.json').write_text(json.dumps(meta,indent=2))
print(json.dumps(meta))
