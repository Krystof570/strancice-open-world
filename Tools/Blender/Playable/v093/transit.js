// Existing routes are measured at approximately one-metre intervals.
// Additional paths follow the source linework, keeping geographic bends.
function sample93(pts){
 const path=[pts[0]]
 for(let j=1;j<pts.length;j++){
  const [a,b]=pts[j-1],[u,v]=pts[j],n=Math.ceil(Math.hypot(u-a,v-b))
  for(let i=1;i<=n;i++)path.push([a+(u-a)*i/n,b+(v-b)*i/n])
 }
 return path
}
for(const {name,points,f} of spec.routes93){
 feeder.push(Object.assign(shuttle(sample93(points),f,false),{street:name}))
}
// Door positions and dwell times are a game schedule, not a timetable.
Object.assign(feeder[7],{bus:true,stations:[60,343],served:null,d:43,...onRoute(feeder[7],43)})
Object.assign(feeder[6],{bus:true,stations:[12],served:null,d:38,dir:-1})
Object.assign(feeder[6],onRoute(feeder[6],38))
function stop93(r){
 if(!r.stations)return Infinity
 if(r.served!==null&&Math.abs(r.served-r.d)>4)r.served=null
 const stop=r.stations.find(d=>d!==r.served&&(d-r.d)*r.dir>=-.08&&(d-r.d)*r.dir<12)
 if(stop===undefined)return Infinity
 const gap=(stop-r.d)*r.dir
 if(gap<.15){
  r.hold=7.5;r.served=stop;r.v=0
  Object.assign(r,onRoute(r,stop))
  return 0
 }
 return Math.max(.25,Math.sqrt(4.4*gap))
}
function crossing93(c,people){
 const u=Math.sin(c.y),v=-Math.cos(c.y)
 for(const q of crossings85){
  if(!q.count||q.mode==='zpevneni')continue
  const dx=q.x-c.x,dz=q.z-c.s
  const ahead=dx*u+dz*v
  if(ahead<1||ahead>(c.bus?8:4.7)+c.v*c.v/6.4||Math.abs(dx*v-dz*u)>5)continue
  if(people.some(p=>Math.hypot(p.x-q.x,p.s-q.z)<4.4))return true
 }
 return false
}
// One service vehicle manoeuvres from the access aisle into a real, clear
// bay, waits, then reverses along the same tangent until back in the aisle.
const aisle93=sample93([[316,1199.54],[340,1199.54],...Array.from({length:15},(_,i)=>{
 const t=(i+1)*Math.PI/30
 return [340+5*Math.sin(t),1194.54+5*Math.cos(t)]
}),[345,1192.52]])
const parking93=Object.assign(shuttle(aisle93,.14,false),{parking:true,parked:false})
function park93(dt,people){
 const r=parking93
 if(Math.hypot(x-336,s-1196)>ranges[profile]+29)return
 localTraffic.push(r);dirty=true
 if(r.hold>0){r.hold-=dt;return}
 const d=r.dir>0?r.path.length-1-r.d:r.d
 const goal=Math.min(r.dir>0?3.2:1.75,Math.sqrt(3.2*d))
 r.v=clamp(r.v+clamp(goal-r.v,-dt*2.7,dt*1.6),0,3.2)
 const next=onRoute(r,clamp(r.d+r.dir*r.v*dt,0,r.path.length-1))
 if(r.dir<0)next.y-=Math.PI
 const crowd=[car,...activeCars(),...localTraffic,...people,...localWalk]
 if(!flight&&!train.inside)crowd.push({x,s})
 if(!road.fit(next)||crowd.some(q=>q!==r&&distanceTo(q,next)<(q.bus?7.4:4.7)&&distanceTo(q,next)<distanceTo(q,r))){
  r.v=0;return
 }
 Object.assign(r,next)
 if(next.d===0||next.d===r.path.length-1){
  r.parked=next.d>0;r.dir*=-1;r.v=0;r.hold=r.parked?18:4
 }else r.parked=false
}
