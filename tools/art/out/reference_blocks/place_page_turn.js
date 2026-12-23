const specs=[{"name":"nb_page_turn_00","container":"96:205367","target":"63:20704","count":4744},{"name":"nb_page_turn_01","container":"96:205368","target":"63:21401","count":4868},{"name":"nb_page_turn_02","container":"96:205369","target":"63:22363","count":4729},{"name":"nb_page_turn_03","container":"96:205370","target":"63:23438","count":4531},{"name":"nb_page_turn_04","container":"96:205371","target":"63:24584","count":4863},{"name":"nb_page_turn_05","container":"96:205372","target":"63:25728","count":4619},{"name":"nb_page_turn_06","container":"96:205373","target":"63:26800","count":4849},{"name":"nb_page_turn_07","container":"96:205374","target":"63:27756","count":4772}];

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
