from pathlib import Path
import xml.etree.ElementTree as ET
import json
P=Path(__file__).resolve().parent/'out'/'administration_blocks'
root=ET.parse(P/'administration.svg').getroot()
k=3104/1536
groups={'room':[],'counter':[]}
for r in root.iter('{http://www.w3.org/2000/svg}rect'):
    x,y,w,h=[float(r.attrib[a]) for a in ['x','y','width','height']]
    name='counter' if y>=336 and y<462 and x>=33 and x+w<=618 else 'room'
    left,top,right,bottom=round(x*k),round(y*k),round((x+w)*k),round((y+h)*k)
    groups[name].append(f'<rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill="{r.attrib["fill"]}" fill-opacity="{r.attrib["fill-opacity"]}"/>')
svg='<svg xmlns="http://www.w3.org/2000/svg" width="3104" height="1293">'
for name,shapes in groups.items():
    svg+=f'<g id="office_{name}_final_size">'+''.join(shapes)+'</g>'
svg+='</svg>'
(P/'administration_final_size.svg').write_text(svg)
print(json.dumps({name:len(shapes) for name,shapes in groups.items()}))
