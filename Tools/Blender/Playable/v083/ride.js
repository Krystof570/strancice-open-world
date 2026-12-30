const panel=$('service')
let eye=0
function nearestDoor(){
 let best={d:Infinity}
 for(let i=0;i<3;i++)for(const u of unit.doors[i]){
  const [a,,b]=local(poses[i],u,-2.62)
  const d=Math.hypot(a-x,b-s)
  if(d<best.d)best={d,i,u,a,b}
 }
 return best
}
function placeRider(){
 const p=poses[rider.i]
 let {u,v,level,stair,seat}=rider
 let h=level?2.54:floorAt(u)
 if(stair){
  const k=stair.up?stair.t:1-stair.t
  u=stair.side*(9.03-3.49*k)
  h=1.27+1.27*k;v=.69*Math.sin(Math.PI*k)
 }
 const [a,y,b]=cabinPoint(rider.i,u,v,h)
 x=a;s=b;eye=y+(seat?1.13:1.602)
 yaw+=p[3]-rider.angle
 rider.angle=p[3]
}
function use(){
 if(drivingNow||flight||deck!==null)return false
 if(rider){
  if(rider.seat||rider.stair||rider.level)return message('Sejdi do dolního patra a přijdi ke dveřím')||true
  if(open<.97||phase!=='station'){message('Počkej na otevření dveří');return true}
  const door=nearestDoor()
  if(door.i!==rider.i||Math.abs(door.u-rider.u)>1.48){message('Přijdi k nejbližším dveřím');return true}
  for(const z of [-3.61,-3.3,-4.1,-2.98])for(const dx of [0,.5,-.5,1,-1]){
   const [a,,b]=local(poses[door.i],door.u+dx,z)
   if(!onPlatform(a,b)||!clear(a,b)||blocked(a,b))continue
   rider=null;x=a;s=b;yaw=3.14;pitch=0;dirty=true;reset();return true
  }
  message('Východ je obsazený');return true
 }
 const door=nearestDoor()
 if(door.d>2.65)return false
 if(open<.97||phase!=='station'){message('Dveře jsou zavřené');return true}
 rider={i:door.i,u:door.u,v:0,seat:false,level:0,angle:poses[door.i][3]}
 yaw=door.u<0?1.57:-1.57;pitch=-.172;placeRider();reset();dirty=true
 return true
}
function key(e){
 if(!['KeyJ','KeyK','KeyQ','KeyC','KeyN','KeyG'].includes(e.code))return false
 if(e.code==='KeyN'){
  if(!e.repeat){muted=!muted;if(!muted)enableAudio();message(muted?'Zvuk vlaku vypnut':'Zvuk vlaku zapnut')}
  return true
 }
 if(['KeyJ','KeyK'].includes(e.code)&&!ride&&!drivingNow&&!rider){if(!e.repeat){jump(70);dir=e.code==='KeyK'?-1:1}return true}
 if(!rider)return false
 if(e.repeat||rider.stair)return true
 const r=rider
 if(e.code==='KeyG'&&phase==='station'&&hold>4)hold=4
 if(e.code==='KeyC'){
  if(r.seat){r.seat=false;r.v=0;yaw=(r.u<0?1.57:-1.57)+r.angle}
  else{
   const row=seats[r.i].filter(([u,l])=>l===r.level).sort((a,b)=>Math.abs(a[0]-r.u)-Math.abs(b[0]-r.u))[0]
   if(Math.abs(row[0]-r.u)>1.6){message('Přejdi do oddílu k sedadlům');return true}
   r.u=row[0];r.v=r.u<0?-1.03:1.03;r.seat=true;yaw=(r.u<0?.58:-2.56)+r.angle;pitch=-.035
  }
 }
 if(e.code==='KeyQ'&&!r.seat){
  if(Math.abs(r.u)<(r.level?4.1:7.45)||Math.abs(r.u)>10.26){message('Schody jsou na obou koncích oddílu');return true}
  r.stair={up:!r.level,t:0,side:Math.sign(r.u)}
  yaw=(r.stair.up?-1:1)*r.stair.side*Math.PI/2+r.angle;pitch=r.stair.up?.18:-.37
 }
 return true
}
function walk(a,b,rate,dt){
 const r=rider
 if(r.stair){
  const q=r.stair
  q.t=Math.min(1,q.t+dt/1.94)
  if(q.t>=1){
   r.level=+q.up;r.u=q.side*(q.up?5.54:9.03);r.v=0;r.stair=null;pitch=-.24
  }
 }else if(!r.seat){
  const dir=yaw-r.angle
  let next=r.u+(a*Math.sin(dir)+b*Math.cos(dir))*rate*.81
  if(r.level)next=clamp(next,-5.89,5.89)
  else{
   if(next>13.2&&r.i>0){next-=26.4;r.i--}
   if(next< -13.2&&r.i<2){next+=26.4;r.i++}
   if(r.i===0)next=Math.min(10,next)
   if(r.i===2)next=Math.max(-10,next)
  }
  const inDoor=!r.level&&unit.doors[r.i].some(d=>Math.abs(d-next)<.71)
  const width=inDoor?.98:.205
  r.v=clamp(r.v+(-a*Math.cos(dir)+b*Math.sin(dir))*rate,-width,width)
  if(!r.level&&Math.abs(next)>7&&Math.abs(next)<9)r.v=Math.min(.01,r.v)
  r.u=next
 }
 placeRider()
}
let oldText=''
function stepTrain(dt,a,b,rate){
 document.body.classList.toggle('aboard',!!rider)
 advance(dt)
 if(rider)walk(a,b,rate,dt)
 sounds()
 let label='',actions=''
 const close=!drivingNow&&!flight&&deck===null&&Math.hypot(x-950,s-877)<63
 if(rider||close||Math.hypot(x-1273,s-881)<23&&warning){
  label=phase==='station'?(hold<4?'Zavírání dveří':open<.97?'Nástup':'Strančice  ·  '+Math.ceil(hold)+' s'):phase==='turn'?'Obrat na hranici trasy':phase==='in'?'Směr Strančice':dir>0?'Směr Mnichovice':'Směr Praha'
  if(rider){
   const r=rider
   actions=['471','071','971'][r.i]+'  ·  '+(r.level?'Patro':'Dole')+'　'
   if(r.stair)actions+='Schodiště'
   else if(r.seat)actions+='C  Vstát'
   else if(!r.level&&unit.doors[r.i].some(d=>Math.abs(d-r.u)<1.48))actions+='E  Vystoupit'
   else if(Math.abs(r.u)>(r.level?4:7.34))actions+='Q  Schody'
   else actions+='C  Sednout　·　Schody na konci'
   if(phase==='station'&&hold>4)actions+='　 G  Odjezd'
  }else if(close)actions=nearestDoor().d<2.65?'E  Nastoupit　·　N  Zvuk':'J  Nastavit nástup　·　N  Zvuk'
  else actions='Výstraha  ·  Železniční přejezd'
 }
 // Reference departure, PID 221, Os 2525. The local demo returns before Mnichovice.
 if(phase==='station'&&label)label+=dir>0?'　09:56':'　← Praha'
 if(phase==='out'&&rider&&dir>0)label='Os 2525  ·  směr Mnichovice'
 const txt=label?'<em>'+Math.round(speed*3.6)+' km/h</em><b>S9</b>'+label+'<small>'+actions+'</small>':''
 if(txt!==oldText){panel.innerHTML=txt;panel.hidden=!txt;oldText=txt}
 if(rider||close||Math.hypot(x-poses[1][0],s-poses[1][2])<220||Math.hypot(x-1273,s-881)<160)dirty=true
}
station()
return {station,block,key,use,draw,step:stepTrain,get inside(){return !!rider},get eye(){return eye},
 stats:()=>({phase,open,hold,speed,arms,warning,dir,t,poses,rider,eye,muted})}
