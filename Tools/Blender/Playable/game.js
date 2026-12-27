const road=driving(spec.route,clear,height)
const car=road.spawn(),traffic=[42,103,179,262,337,403,480,539].map(i=>road.spawn(i))
const walkers=Array.from({length:6},(_,i)=>({d:i*14,dir:1}))
let elapsedLap=0,best=0
let carLookYaw=0,carLookPitch=0
let drivingNow=false,camera=0,sim=0,laps=0,gate=1,braking=false,auto=true
const menu=$('start'),radar=$('radar').getContext('2d')
const distanceTo=(a,b)=>Math.hypot(a.x-b.x,a.s-b.s)
const nearest=()=>Math.hypot(x-car.x,s-car.s)
const activeCars=()=>traffic.slice(0,[2,3,5,8][profile])
const activeWalkers=()=>walkers.slice(0,[2,3,4,6][profile])
function pedestrian(p){
 const a=spec.pavement[Math.floor(p.d)],b=spec.pavement[Math.floor(p.d)+1]
 const t=p.d%1
 return {x:a[0]+(b[0]-a[0])*t,s:a[1]+(b[1]-a[1])*t,y:Math.atan2(b[0]-a[0],a[1]-b[1])+(p.dir<0?Math.PI:0)}
}
function occupied(a,except){
 return [car,...activeCars()].some(b=>b!==except&&distanceTo(a,b)<4.65)||
   activeWalkers().some(p=>distanceTo(a,pedestrian(p))<2.6)
}
function enter(){
 if(drivingNow){
   if(Math.abs(car.v)>.4)return message('Nejdřív zastav')
   for(const side of [1,-1])for(const offset of [0,1,-1]){
     const a=car.x+side*1.85*Math.cos(car.y)+offset*Math.sin(car.y)
     const b=car.s+side*1.85*Math.sin(car.y)-offset*Math.cos(car.y)
     if(!clear(a,b)||activeCars().some(c=>distanceTo(c,{x:a,s:b})<2.6))continue
     x=a;s=b;car.v=0;pitch=0;yaw=car.y-side*Math.PI/2;drivingNow=false;dirty=true;return
   }
   return message('Dveře jsou zablokované')
 }
 if(flight||deck!==null||nearest()>3.8)return message('Přijdi blíž k modré Lípě')
 drivingNow=true;flight=0;reset();centerLook();sync()
}
function centerLook(){carLookYaw=0;carLookPitch=0}
function sync(){
 x=car.x;s=car.s;yaw=car.y+carLookYaw;pitch=defaultPitch()+carLookPitch;dirty=true
}
function recover(){
 gate=1;elapsedLap=0
 for(let i=0;i<spec.route.length;i++){
   const candidate=road.spawn((road.near(car.x,car.s)[0]+i)%spec.route.length)
   if(road.fit(candidate)&&!occupied(candidate,car)){
     Object.assign(car,candidate);centerLook();sync();message('Auto vráceno na silnici');return
   }
 }
}
function begin(){
 drivingNow=false;camera=0;centerLook();gate=1;laps=0;elapsedLap=0;waypoint=null;destination.value='';jump(places.length-1)
 Object.assign(car,road.spawn())
 traffic.forEach((v,i)=>Object.assign(v,road.spawn([42,103,179,262,337,403,480,539][i])))
 yaw=Math.atan2(car.x-x,s-car.s)
 if(!clear(x,s)){x=car.x-Math.sin(car.y)*3.4;s=car.s+Math.cos(car.y)*3.4;yaw=car.y}
 dirty=true
}
function tick(dt,a,b){
 sim+=dt
 const cars=activeCars(),ped=activeWalkers()
 for(const p of ped){
   let d=p.d+p.dir*dt*1.23
   if(d<0||d>=spec.pavement.length-1){p.dir*=-1;continue}
   const next=pedestrian({...p,d})
   if([car,...cars].every(v=>distanceTo(next,v)>2.35)&&clear(next.x,next.s))p.d=d
   else if(!clear(next.x,next.s))p.dir*=-1
 }
 for(const c of cars){
   const obstacles=[car,...cars.filter(v=>v!==c),...ped.map(pedestrian)]
   if(!drivingNow&&!flight&&deck===null)obstacles.push({x,s})
   const stop=obstacles.some(o=>{
     const dx=o.x-c.x,ds=o.s-c.s
     const ahead=dx*Math.sin(c.y)-ds*Math.cos(c.y)
     return ahead>0&&ahead<5.4+c.v*c.v/12&&Math.abs(dx*Math.cos(c.y)+ds*Math.sin(c.y))<1.9
   })
   road.follow(c,stop?0:4.6,dt,q=>occupied(q,c)||(!drivingNow&&!flight&&deck===null&&distanceTo(q,{x,s})<2.55))
 }
 if(drivingNow){
   if(elapsedLap||a>0)elapsedLap+=dt
   road.advance(car,a,b,braking||keys.has('Space'),dt,q=>occupied(q,car))
   sync()
   const target=spec.route[Math.floor(gate*spec.route.length/8)%spec.route.length]
   if(Math.hypot(car.x-target[0],car.s-target[1])<7){
     if(++gate>8){
       laps++;gate=1
       if(elapsedLap>0)best=best?Math.min(best,elapsedLap):elapsedLap
       message('Okruh dokončen za '+elapsedLap.toFixed(1)+' s');elapsedLap=0
     }
   }
 }
 if(!drivingNow&&(cars.some(c=>distanceTo(c,{x,s})<ranges[profile]+10)||ped.some(p=>distanceTo(pedestrian(p),{x,s})<ranges[profile])))dirty=true
}
function showGate(ex,ey,es,f,r,vUp,lensX,lens){
 const marker=$('checkpoint')
 marker.hidden=true
 if(!drivingNow)return
 const [a,b]=spec.route[Math.floor(gate*spec.route.length/8)%spec.route.length]
 const project=v=>(a-ex)*v[0]+(height(a,b)+2.35-ey)*v[1]+(b-es)*v[2]
 const z=project(f)
 if(z<2||z>85)return
 const u=project(r)*lensX/z,w=project(vUp)*lens/z
 if(Math.abs(u)>.89||Math.abs(w)>.74)return
 marker.style.left=(50+50*u)+'%'
 marker.style.top=(50-50*w)+'%'
 marker.textContent=gate+'  ·  '+Math.round(Math.hypot(a-x,b-s))+' m'
 marker.hidden=false
}
function drawActors(span){
 const visible=v=>Math.hypot(v.x-x,v.s-s)<span
 const vehicles=[car,...activeCars()].map((v,i)=>[v,i]).filter(([v,i])=>visible(v)&&(i||!drivingNow||camera!==1))
 instances(carMesh,vehicles.map(([v,i])=>[v.x,height(v.x,v.s)+.03,v.s,v.y,road.slope(v),i%4,0,1]))
 instances(personMesh,activeWalkers().map(pedestrian).filter(visible).map(v=>[v.x,height(v.x,v.s),v.s,v.y,0,0,sim*7,1]))
}
function hud(){
 const cx=radar
 cx.fillStyle='#132827';cx.fillRect(0,0,164,164)
 cx.save();cx.translate(82,82);cx.scale(.85,.85);cx.translate(-x,-s)
 for(const [paths,color,width] of [[spec.streets,'#53716f',5],[ [spec.route],'#c9fa86',2.4]]){
   cx.strokeStyle=color;cx.lineWidth=width;cx.lineJoin='round'
   for(const path of paths){cx.beginPath();for(const p of path)cx.lineTo(...p);cx.stroke()}
 }
 const goal=spec.route[Math.floor(gate*spec.route.length/8)%spec.route.length]
 for(const [a,b,color,r] of [...activeCars().map(v=>[v.x,v.s,'white',2]),[...goal,'#ffb356',4],[car.x,car.s,'#4fc4ff',4]]){
    cx.fillStyle=color;cx.beginPath();cx.arc(a,b,r,0,7);cx.fill()
 }
 cx.restore();cx.save();cx.translate(82,82);cx.rotate(yaw);cx.fillStyle='#fff'
 cx.beginPath();cx.moveTo(0,-10);cx.lineTo(7,7);cx.lineTo(0,4);cx.lineTo(-7,7);cx.fill();cx.restore()
 $('speed').textContent=drivingNow?(car.v<-.1?'R  ':'')+Math.round(Math.abs(car.v)*3.6)+' km/h':flight?'Nadhled':deck!==null?'Lávka':'Pěšky'
 $('lap').textContent='Kolo '+(laps+1)+'   ·   Bod '+gate+'/8   ·   '+Math.round(Math.hypot(goal[0]-x,goal[1]-s))+' m'
 $('timing').textContent=drivingNow?elapsedLap.toFixed(1)+' s'+(best?'   ·   Nejlepší '+best.toFixed(1)+' s':''):''
 $('action').textContent=drivingNow?'E   Vystoupit':nearest()<3.8?'E   Nastoupit':'Auto   '+Math.round(nearest())+' m'
 $('action').disabled=false
 if(!drivingNow&&nearest()>=3.8)$('action').textContent='K autu  ·  '+Math.round(nearest())+' m'
 $('controls').hidden=!drivingNow
 $('place').disabled=drivingNow
 $('status').hidden=drivingNow
 $('count').textContent=drivingNow?'LÍPA 1.6   ·   OKRUH 595 M':'MÍSTO '+(id+1)+' / '+places.length
 $('place').hidden=drivingNow
 $('prev').hidden=$('next').hidden=drivingNow
 $('keys').textContent=drivingNow?'W S   Plyn a brzda   ·   A D   Zatáčet   ·   Mezerník   Ruční brzda   ·   Myš   Rozhlédnutí':'W A S D   Chůze   ·   Klikni do scény, myší se rozhlížej'
}
function resolveTraffic(){
 const list=activeCars()
 for(const [i,c] of list.entries()){
   const overlap=q=>distanceTo(q,car)<5||list.slice(0,i).some(b=>distanceTo(q,b)<5)||(!drivingNow&&distanceTo(q,{x,s})<3)
   if(overlap(c))for(let j=1;j<spec.route.length;j++){
     const q=road.spawn((c.i+j)%spec.route.length)
     if(!overlap(q)){Object.assign(c,q);break}
   }
 }
}
function quality(i){
 profile=i;resolveTraffic();setQuality(i<2);$('preset').value=i;dirty=true
}
function pause(){releaseLook();reset();braking=false;menu.showModal()}
$('action').onclick=()=>{
 if(drivingNow||nearest()<3.8)return enter()
 for(let j=0;j<20;j++){
   const a=car.x+3.45*Math.cos(j*Math.PI/10),b=car.s+3.45*Math.sin(j*Math.PI/10)
   if(!clear(a,b)||activeCars().some(c=>distanceTo(c,{x:a,s:b})<2.6))continue
   deck=null;flight=0;x=a;s=b;pitch=-.25;yaw=Math.atan2(car.x-x,s-car.s);dirty=true;return
 }
 message('U auta není místo')
}
$('resetCar').onclick=recover
$('camera').onclick=()=>{camera=(camera+1)%3;centerLook();sync()}
$('hand').onpointerdown=e=>{e.target.setPointerCapture(e.pointerId);braking=true}
$('hand').onlostpointercapture=()=>braking=false
$('pause').onclick=pause
$('resume').onclick=()=>{menu.close();reset();dirty=true}
$('restart').onclick=()=>{begin();menu.close()}
$('preset').onchange=e=>quality(+e.target.value)
$('adaptive').onchange=e=>auto=e.target.checked
$('quality').onclick=pause
$('continue').onclick=()=>{loadWalk();$('feedback').textContent=$('save-status').textContent;if($('feedback').textContent.includes('načtena'))menu.close()}
$('store').onclick=()=>{saveWalk();$('feedback').textContent=$('save-status').textContent}
let slow=0,last=0
function monitor(now){
 const elapsed=now-last;last=now
 if(drivingNow&&elapsed>42)slow++;else slow=Math.max(0,slow-1)
 if(auto&&slow>=48&&profile>0){quality(profile-1);slow=0;message('Snížena grafická náročnost')}
 window.playStats={tiles:resident.size,bytes:[...resident.values(),carMesh,personMesh].reduce((v,m)=>v+(m.count||0)*10,0),profile,drivingNow,speed:car.v,position:[x,s],yaw,pitch,mouseLocked:document.pointerLockElement===canvas,pending,revision}
}
