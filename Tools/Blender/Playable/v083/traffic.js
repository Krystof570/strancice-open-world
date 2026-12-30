// Sparse feeder services along additional measured street axes.
// A route can reverse only after a short layover. Simulate nearby routes only.
const streets083=/*CORRIDORS*/
const foot083=/*WALKS*/
function onRoute(r,d){
 const i=clamp(Math.floor(d),0,r.path.length-2),t=d-i,a=r.path[i],b=r.path[i+1]
 const x=a[0]+(b[0]-a[0])*t,s=a[1]+(b[1]-a[1])*t
 const l=r.path[Math.max(0,i-2)],h=r.path[Math.min(r.path.length-1,i+3)]
 const y=Math.atan2(h[0]-l[0],l[1]-h[1])+(r.dir<0?Math.PI:0)
 return {x,s,y,d}
}
function shuttle(path,f,walk,bus=false,platform=false){
 const r={path,walk,bus,platform,dir:1,v:0,hold:0}
 return Object.assign(r,onRoute(r,(path.length-1)*f))
}
const feeder=streets083.map((p,i)=>shuttle(p,[.36,.42,.55,.42,.61,.28,.75,.45,.32][i],false,i===3))
const sidewalk=foot083.map(p=>shuttle(p,.42,true))
for(const [a,b,z] of [[923,947,875.21],[952,976,875.31],[933,955,859.14]]){
 sidewalk.push(shuttle(Array.from({length:b-a},(_,i)=>[a+i,z+i*.006]),.41,true,false,true))
}
const localTraffic=[],localWalk=[]
// Existing parked vehicles are baked into the centre mesh.
function regionalTick(dt){
 localTraffic.length=0;localWalk.length=0
 const people=activeWalkers().map(pedestrian)
 for(const r of [...sidewalk,...feeder]){
  const dist=Math.hypot(r.x-x,r.s-s)
  if(dist>ranges[profile]+80)continue
  const list=r.walk?localWalk:localTraffic
  list.push(r);if(dist<ranges[profile]+10)dirty=true
  if(r.hold>0){r.hold-=dt;continue}
  const signal=train.stats()
  if(r.platform&&r.s>870&&signal.phase==='station'&&signal.open>.97&&
     signal.poses.some(p=>Math.abs(p[0]-r.x-5.8)<.82))continue
  const speed=r.walk?1.19:r.bus?5.4:5.95
  const ahead=onRoute(r,clamp(r.d+r.dir*(r.walk?.56:5+r.v*r.v/7),0,r.path.length-1))
  const near=onRoute(r,clamp(r.d+r.dir*(r.walk?.43:2.55),0,r.path.length-1))
  const closed=signal.warning&&Math.abs(r.x-1272)<13&&Math.abs(r.s-881)>=10.9&&
    Math.abs(ahead.s-881)<13.4&&Math.abs(ahead.s-881)<Math.abs(r.s-881)
  const stop=closed||[car,...activeCars(),...localTraffic,...localWalk,...people,...(!flight&&!train.inside?[{x,s}]:[])].some(o=>o!==r&&
    distanceTo(o,near)<(r.walk?1.58:r.bus?5.2:3.58)&&distanceTo(o,near)<distanceTo(o,r))
  r.v=clamp(r.v+(stop?-4.6:1.55)*dt,0,speed)
  const next=onRoute(r,clamp(r.d+r.dir*r.v*dt,0,r.path.length-1))
  if(train.block(next.x,next.s,r.walk?.32:2.24)){r.v=0;continue}
  const ok=r.walk?clear(next.x,next.s)&&!blocked(next.x,next.s)&&(r.platform||[5,6,7].includes(roadType(next.x,next.s))):road.fit(next)
  if(!ok||next.d<=0||next.d>=r.path.length-1){
   r.dir*=-1;r.y+=Math.PI;r.hold=2.4;r.v=0
  }else Object.assign(r,next)
 }
}
let busMesh
function drawBus(span){
 const r=localTraffic.find(q=>q.bus)
 if(!r||Math.hypot(r.x-x,r.s-s)>span+5)return
 const m=builder(),{box}=frontage(m,r.x,r.s,r.y-Math.PI/2),y=height(r.x,r.s),grade=road.slope(r)
 const part=(u,f,h,w,H,d,c,k=0)=>box(u,f,y+h+u*grade,w,H,d,c,k)
 for(let i=-4;i<=4;i++){
  part(i,0,1.06,1.014,1.39,2.4,0xe7e6db)
  part(i,0,2.18,1.014,1.1,2.39,0x243b4c,2)
  part(i,0,2.89,1.014,.36,2.43,0xe9ebe8)
  part(i,0,.81,1.014,.36,2.43,0xb7352b)
  part(i+.48,0,2.21,.084,1.26,2.42,0x171f29)
 }
 for(const i of [-2.84,2.84])for(const f of [-1,1]){
  part(i,f*1.1,.47,.86,.92,.28,0x262525)
  part(i,f*1.1,.47,.46,.49,.33,0x909395)
 }
 for(const i of [1.32,-3.77])part(i,-1.216,1.54,1.12,2.28,.054,0x293d45,2)
 part(4.55,0,2.65,.08,.28,1.72,0x161b1f)
 for(const f of [-1,1])part(4.55,f*.87,.82,.08,.18,.39,0xffedb5)
 busMesh=m.upload(busMesh);display(busMesh)
}
