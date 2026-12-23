from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent/'out'/'reference_blocks'
data=json.loads((ROOT/'blocks.json').read_text())
for group in ['entrance','buttons','opening','page_turn']:
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="4096" height="4096">']
    for item in data['items']:
        if item['group']!=group: continue
        parts.append('<g id="'+item['name']+'">')
        k=item['cell']*item['scale']; ox,oy=item['offset']
        for x,y,w,h,c in item['rectangles']:
            color=''.join(format(((c>>s)&15)*17,'02x') for s in [12,8,4])
            a=(c&15)/15
            parts.append(f'<rect x="{ox+x*k:.4f}" y="{oy+y*k:.4f}" width="{w*k:.4f}" height="{h*k:.4f}" fill="#{color}" fill-opacity="{a:.4f}"/>')
        parts.append('</g>')
    parts.append('</svg>')
    path=ROOT/(group+'.svg'); path.write_text(''.join(parts))
    print(group,path.stat().st_size)
