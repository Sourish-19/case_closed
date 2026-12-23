from pathlib import Path
import json
P=Path(__file__).resolve().parent/'out'
plans=[('entrance',0,3232,1459),('administration',1,3232,1422),('cover',1,2690,1568)]
def edge(v,a,b):
    if v<=64:return v
    if v>=a-64:return b-(a-v)
    return 64+(v-64)*(b-128)/(a-128)
for name,index,w,h in plans:
    result=json.loads((P/f'border_source_{index}.json').read_text())
    source=json.loads(next(c['text'] for c in result['content'] if c['type']=='text'))
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g id="stone_border_{name}">']
    for x,y,bw,bh,color in source['rects']:
        l,t,r,b=round(edge(x,source['width'],w)),round(edge(y,source['height'],h)),round(edge(x+bw,source['width'],w)),round(edge(y+bh,source['height'],h))
        assert color.startswith('#') and len(color)==7,color
        svg.append(f'<rect x="{l}" y="{t}" width="{max(1,r-l)}" height="{max(1,b-t)}" fill="{color}"/>')
    svg.append('</g></svg>')
    (P/f'fitted_border_{name}.svg').write_text(''.join(svg))
    print(name,len(source['rects']),w,h)
