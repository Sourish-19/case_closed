const p=await figma.getNodeByIdAsync('1:5');await figma.setCurrentPageAsync(p);
const ids=['66:177344','66:177345','66:177346','66:190235','66:199144','66:198029','112:205268','112:205269'];
const ns=await Promise.all(ids.map(id=>figma.getNodeByIdAsync(id)));
if(ns.some(n=>!n))throw new Error('Missing expected room nodes');
const [room,view,old,depth,debug,border,importRoot,art]=ns;
if(room.type!=='FRAME'||view.parent.id!==room.id||old.parent.id!==view.id||art.parent.id!==importRoot.id||art.children.length!==34939)throw new Error('Unexpected room structure');
const k=3104/1536,H=640*k;
room.set({width:3104,height:H,fills:[],clipsContent:true});
view.set({x:0,y:0,width:3104,height:H,fills:[],clipsContent:true});
depth.set({width:3104,height:H,fills:[]});
debug.set({width:3104,height:H,visible:false});
view.insertChild(0,art);art.set({x:0,y:0,name:'Administration Office — editable vector blocks'});
const front=art.children.filter(n=>n.y>=336&&n.y<462&&n.x>=33&&n.x+n.width<=618);
const counter=figma.group(front,view);counter.name='Reception counter — foreground blocks';
const cx=counter.x,cy=counter.y;counter.rescale(k);counter.set({x:cx*k,y:cy*k});
art.rescale(k);art.set({x:0,y:0});
const removed=[old.id,border.id,importRoot.id];
old.remove();border.remove();importRoot.remove();
for(const n of [...depth.children])if(n.name.startsWith('occluder')){removed.push(n.id);n.remove();}
const actors=[['66:190249','66:190236',360,390],['66:195521','66:195508',540,576],['66:196763','66:196750',1300,585]];
for(const [aid,sid,x,y] of actors){const a=await figma.getNodeByIdAsync(aid);const s=await figma.getNodeByIdAsync(sid);a.resize(128,192);a.set({x:x*k-64,y:y*k-192,name:a.name.split(' · ')[0]+' · feet '+x+','+y});s.resize(88,24);s.set({x:x*k-44,y:y*k-12});}
depth.insertChild(2,counter);counter.set({x:cx*k,y:cy*k});
const rects=[
['66:199146','Reception counter footprint',33,400,585,64],
['66:199147','Ledger desk footprint',984,498,256,59],
['66:199148','Left chair footprint',630,457,122,70],
['66:199149','Right chair footprint',763,455,124,63],
['66:199150','Coffee table footprint',680,542,243,56],
['66:199151','Left plant footprint',12,510,119,62],
['66:199152','Right plant footprint',1405,510,120,62],
['66:199153','Bench footprint',157,458,290,47],
['66:199154','Filing cabinet footprint',1205,380,89,42],
['66:199155','exit → Corridor & Entrance',1377,389,130,38],
['66:199157','hotspot · Check the restricted-records requests',1022,395,121,50]];
for(const [id,name,x,y,w,h] of rects){const n=await figma.getNodeByIdAsync(id);n.set({name,x:x*k,y:y*k,width:w*k,height:h*k});}
const floor=await figma.getNodeByIdAsync('66:199145');floor.set({x:8*k,y:418*k,width:1520*k,height:210*k});
for(const [id,x,y] of [['66:199156',1377,370],['66:199158',1015,375]]){const n=await figma.getNodeByIdAsync(id);n.set({x:x*k,y:y*k});}
return {mutatedNodeIds:[room.id,view.id,depth.id,debug.id,art.id,...actors.flatMap(a=>a.slice(0,2))],createdNodeIds:[counter.id],removedNodeIds:removed,nativeBlocks:34939,foregroundBlocks:front.length,roomId:room.id,width:3104,height:H};
