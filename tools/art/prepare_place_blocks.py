from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent/'out'/'reference_blocks'
state=json.loads((ROOT/'figma_state.json').read_text())
data=json.loads((ROOT/'blocks.json').read_text())
for group in ['entrance','buttons','opening','page_turn']:
    specs=[]
    for item in data['items']:
        if item['group']!=group: continue
        c=next(c for c in state['containers'] if c['target']==item['target'])
        specs.append(dict(name=item['name'],container=c['id'],target=c['target'],count=len(item['rectangles'])))
    code='const specs='+json.dumps(specs,separators=(',',':'))+';\n'+'''
const p=await figma.getNodeByIdAsync('1:5');await figma.setCurrentPageAsync(p);
const root=await figma.getNodeByIdAsync('__ROOT_ID__');
if(!root||root.parent.id!==p.id)throw new Error('Unexpected import root');
const results=[];
for(const s of specs){
 const container=await figma.getNodeByIdAsync(s.container);
 if(!container||container.type!=='FRAME'||container.parent.id!==s.target||container.children.length)throw new Error('Unexpected target '+s.name);
 const group=root.findOne(n=>n.name===s.name);
 if(!group||group.type!=='GROUP')throw new Error('Missing native group '+s.name);
 const shapes=group.findAll(n=>n.type==='VECTOR'||n.type==='RECTANGLE');
 if(shapes.length!==s.count)throw new Error('Shape count mismatch '+s.name+' '+shapes.length);
 if(group.findAll(n=>Array.isArray(n.fills)&&n.fills.some(f=>f.type==='IMAGE')).length)throw new Error('Unexpected raster');
 const x=group.x,y=group.y;
 container.appendChild(group);group.set({x,y,name:'Editable blocks — '+s.name});
 results.push({id:group.id,containerId:container.id,shapeCount:shapes.length,x,y});
}
const removedNodeIds=[root.id];root.remove();
return {mutatedNodeIds:results.map(r=>r.id),removedNodeIds,assets:results,totalShapes:results.reduce((n,r)=>n+r.shapeCount,0)};
'''
    (ROOT/('place_'+group+'.js')).write_text(code,encoding='utf-8')
