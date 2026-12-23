const p=await figma.getNodeByIdAsync('1:5');await figma.setCurrentPageAsync(p);
const section=await figma.getNodeByIdAsync('65:133809');
const plans=[
{source:'65:140289',name:'border · University Entrance · redesigned',w:3232,h:1459,y:14864,target:'64:3',view:'64:4'},
{source:'65:141364',name:'border · Administration Office · redesigned',w:3232,h:1422,y:16523,target:'66:177344',view:'66:177345'},
{source:'65:141364',name:'border · CASE CLOSED cover',w:2690,h:1568,y:18145,target:'45:1653356'}];
const created=[],mutated=[],results=[];
function edge(v,a,b){if(v<=64)return v;if(v>=a-64)return b-(a-v);return 64+(v-64)*(b-128)/(a-128);}
for(const s of plans){
 const source=await figma.getNodeByIdAsync(s.source);const target=await figma.getNodeByIdAsync(s.target);
 if(source.type!=='COMPONENT'||!target)throw new Error('Missing border/target');
 const fitted=source.clone();section.appendChild(fitted);const ow=source.width,oh=source.height;
 fitted.name=s.name;fitted.resizeWithoutConstraints(s.w,s.h);
 for(const n of fitted.children){const x=n.x,y=n.y,w=n.width,h=n.height;const l=Math.round(edge(x,ow,s.w)),t=Math.round(edge(y,oh,s.h)),r=Math.round(edge(x+w,ow,s.w)),b=Math.round(edge(y+h,oh,s.h));n.set({x:l,y:t,width:Math.max(1,r-l),height:Math.max(1,b-t)});}
 fitted.set({x:64,y:s.y});created.push(fitted.id);
 if(s.view){const v=await figma.getNodeByIdAsync(s.view);if(v.parent.id!==target.id)throw new Error('Unexpected viewport');target.resizeWithoutConstraints(s.w,s.h);v.set({x:64,y:64});mutated.push(v.id);}
 else {if(target.type!=='COMPONENT')throw new Error('Unexpected cover');const art=figma.group([...target.children],target);art.name='Cover artwork — editable blocks';art.set({x:64,y:64});target.resizeWithoutConstraints(s.w,s.h);created.push(art.id);const parent=target.parent;parent.resizeWithoutConstraints(s.w+128,s.h+128);mutated.push(parent.id);}
 const instance=fitted.createInstance();target.appendChild(instance);instance.set({name:'Stone wall border',x:0,y:0});created.push(instance.id);mutated.push(target.id);
 results.push({target:target.id,borderComponent:fitted.id,borderInstance:instance.id,width:s.w,height:s.h});
}
section.resizeWithoutConstraints(section.width,19913);mutated.push(section.id);
return {createdNodeIds:created,mutatedNodeIds:mutated,results};
