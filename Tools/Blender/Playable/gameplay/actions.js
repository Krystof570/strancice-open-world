function facing(px,pz,tx,tz,range,cone=.56){
 const dx=tx-px,dz=tz-pz,d=Math.hypot(dx,dz)
 return d<=range&&(d<.45||dx*Math.sin(yaw)-dz*Math.cos(yaw)>=cone*d)
}
function worldLine(tx,tz){
 const length=Math.hypot(tx-x,tz-s)
 for(let d=.15;d<length-.24;d+=.14){
  const a=x+(tx-x)*d/length,b=s+(tz-s)*d/length
  if(blocked(a,b))return false
 }
 return true
}
function actionTarget(){
 if(doorMotion||flight||ride||train.inside||drivingNow||deck!==null)return null
 if(busRide)return busTarget()
 if(insideRoom){
  const pos=insideRoom,room=rooms[pos.id],id=room.store,options=[]
  const add=(a,b,u,v,title,hint,act,range=1.42)=>{
   const footX=a+u*.36,footZ=b+v*.36
   if(!facing(pos.x,pos.z,a,b,range)||!roomLine(room,pos.x,pos.z,footX,footZ))return
   if((pos.x-a)*u+(pos.z-b)*v<-.02)return
   const gap=Math.hypot(pos.x-a,pos.z-b)
   const aim=((a-pos.x)*Math.sin(yaw)-(b-pos.z)*Math.cos(yaw))/Math.max(.15,gap)
   options.push({title,hint,act,score:gap*(1.9-aim)})
  }
  if(chair)return {title:'Vstát',hint:room.title,act:()=>{chair=null;dirty=true}}
  add(0,room.depth,0,-1,'Otevřít dveře ven','Východ',()=>adjustDoor(pos.id),1.85)
  for(const [goods,a,b,u,v] of room.products){
   const item=market.goods[goods]
   add(a,b,u,v,'Vzít · '+item.name,item.price+' Kč · '+Math.max(0,life.available(id,goods))+' k dispozici',()=>{
    const error=life.pick(id,goods,environment.state().hour)
    notice(error||item.name+' v košíku. Zaplať u pokladny.')
    if(!error){playCue('pick');changedLife()}
   },1.35)
  }
  add(...room.checkout,'Přejít k pokladně',life.total(life.state.basket[id])+' kusů v košíku',()=>panel('checkout',id),1.77)
  if(pos.id==='station')add(...room.service,'Promluvit u služeb','Rozvoz a péče o čekárnu',()=>panel('jobs',id),1.9)
  for(const [a,b,dir] of room.seats)add(a,b,0,0,'Posadit se','Čekárna',()=>{
   if(!roomFree(room,a,b))return
   pos.x=a;pos.z=b;yaw=dir;pitch=-.04;chair=true;reset();dirty=true
  },1.44)
  if(room.locker)add(...room.locker,'Otevřít skříňku','Úschovna v čekárně',()=>panel('locker'),1.66)
  const task=life.state.job
  if(room.litter&&task?.id==='clean'){
   room.litter.forEach(([a,b],i)=>{
    if(!(task.progress&(1<<i)))add(a,b,0,0,'Sebrat papírek','Úklid čekárny',()=>workStep('collect',i),1.35)
   })
  }
  if(pos.id==='shop'&&task?.id==='stock'){
   if(task.progress===0)add(...room.boxes,'Zvednout přepravku','Doplňování zboží',()=>workStep('crate'),1.7)
   if(task.progress===1)add(...room.stockShelf,'Doplnit regál','Doplňování zboží',()=>workStep('stock'),1.55)
  }
  return options.sort((a,b)=>a.score-b.score)[0]??null
 }
 const bus=busTarget()
 if(bus)return bus
 for(const [id,room] of Object.entries(rooms)){
  const [a,b]=room.portal,[u,v]=room.normal
  if((x-a)*u+(s-b)*v<.35)continue
  if(!facing(x,s,a,b,2.85)||!worldLine(a+.16*u,b+.16*v))continue
  return {title:id==='shop'?'Vstoupit do potravin':'Otevřít čekárnu',hint:room.title,act:()=>adjustDoor(id)}
 }
 if(approach())return {title:'Přivolat výtah',hint:'Vstup na lávku nebo k ulici',act:requestLift}
 if(counter()===0){
  return {title:'Obslužné okénko',hint:'Kiosek u nádraží',act:()=>panel('kiosk',0)}
 }
 return null
}
function interact(){
 const target=actionTarget()
 if(target){target.act();dirty=true;return true}
 if(insideRoom||doorMotion||busRide){
  notice('Přijdi blíž a obrať se k předmětu.')
  return true
 }
 return false
}
function workStep(action,index){
 const result=life.progress(action,insideRoom.id,index)
 if(result){notice(result);playCue('pick');changedLife()}
}
function finishJob(){
 const reward=life.finish(insideRoom?.id)
 if(!reward)return 'Úkol zatím nemůžeš odevzdat.'
 playCue('receipt')
 changedLife()
 return 'Zakázka dokončena. Odměna '+reward+' Kč.'+(life.state.done.length===2?' Kapacita batohu je teď 36 kusů.':'')
}
function counter(){
 if(flight||ride||train.inside||drivingNow||deck!==null||insideRoom||busRide)return -1
 const {point:[a,b],out:[u,v]}=market.stores[0]
 if((x-a)*u+(s-b)*v<=.12||!facing(x,s,a,b,2.65)||!worldLine(a+.16*u,b+.16*v))return -1
 return 0
}
