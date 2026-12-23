const p=await figma.getNodeByIdAsync('1:5');await figma.setCurrentPageAsync(p);
const specs=[{target:'33:641119',section:'33:641118',w:3104,h:1330.2857666015625,art:[['96:205268',0,0]]},{target:'33:649272',section:'33:649271',w:3104,h:1293.3333740234375,art:[['116:187947',0,0],['116:220277',67,679]]}];
const createdNodeIds=[],removedNodeIds=[],mutatedNodeIds=[],results=[];
for(const s of specs){
 const target=await figma.getNodeByIdAsync(s.target);const section=await figma.getNodeByIdAsync(s.section);
 if(target.type!=='COMPONENT'||target.parent.id!==section.id)throw new Error('Unexpected Scene component');
 const sources=[];for(const [id,x,y] of s.art){const n=await figma.getNodeByIdAsync(id);if(!n)throw new Error('Missing current artwork');sources.push([n,x,y]);}
 const old=figma.group([...target.children],target);removedNodeIds.push(old.id);old.remove();
 target.resizeWithoutConstraints(s.w,s.h);target.set({x:64,y:64,fills:[],clipsContent:true});
 for(const [source,x,y] of sources){const clone=source.clone();target.appendChild(clone);clone.set({x,y});createdNodeIds.push(clone.id);}
 section.resizeWithoutConstraints(s.w+128,s.h+128);mutatedNodeIds.push(target.id,section.id);
 results.push({id:target.id,name:target.name,width:target.width,height:target.height,layers:target.children.map(n=>({id:n.id,name:n.name,type:n.type}))});
}
return {createdNodeIds,removedNodeIds,mutatedNodeIds,results};
