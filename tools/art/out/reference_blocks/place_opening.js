const specs=[{"name":"nb_open_anim_00","container":"96:205359","target":"63:11589","count":3665},{"name":"nb_open_anim_01","container":"96:205360","target":"63:12986","count":3814},{"name":"nb_open_anim_02","container":"96:205361","target":"63:14371","count":4132},{"name":"nb_open_anim_03","container":"96:205362","target":"63:15954","count":4249},{"name":"nb_open_anim_04","container":"96:205363","target":"63:17376","count":3257},{"name":"nb_open_anim_05","container":"96:205364","target":"63:17912","count":4018},{"name":"nb_open_anim_06","container":"96:205365","target":"63:18714","count":4068},{"name":"nb_open_anim_07","container":"96:205366","target":"63:19559","count":5081}];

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
