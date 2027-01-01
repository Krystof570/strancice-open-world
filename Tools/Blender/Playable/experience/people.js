/* Original compact articulated character meshes. The pelvis, legs and arms
   are posed in metres. In stance the foot moves back at the actor's speed. */
const gaitMemory=new WeakMap(),trainGaitMemory=new Map()
const peopleStyles=[
 {height:1.75,skin:0xd9ad91,hair:0x493729,coat:0x48716d,jeans:0x424e62},
 {height:1.68,skin:0x9e6d54,hair:0x202426,coat:0x9d6754,jeans:0x404746},
 {height:1.83,skin:0xbb8b6e,hair:0x453533,coat:0x5c6e86,jeans:0x50565c},
 {height:1.72,skin:0xdfb297,hair:0x75523e,coat:0x7f6a4e,jeans:0x49564c}
]
function torsoMesh(m){
 ovalRings(m,[[.869,-.013,0,.136,.146],[.944,-.014,0,.128,.145],[1.018,-.012,0,.124,.15],
  [1.161,-.005,0,.143,.177],[1.27,-.015,0,.131,.206],[1.357,-.016,0,.119,.200],
  [1.391,-.010,0,.089,.148],[1.415,-.008,0,.058,.081]],0x55796d,63)
 const {box}=m
 box(.102,1.134,0,.015,.25,.011,0x4a4b43)
 box(.096,1.296,0,.017,.108,.012,0xd3c6b0)
 for(const v of [-1,1]){
  rigBeam(m,[.091,v*.073,1.02],[.108,v*.115,1.111],.014,.016,0x3c4745)
  rigBeam(m,[.048,v*.072,1.384],[.058,v*.028,1.30],.028,.018,0x758986)
 }
}
function headMesh(m,style){
 const skin=style.skin,hair=style.hair
 ovalRings(m,[[1.383,-.016,0,.063,.050],[1.448,-.014,0,.062,.060],
  [1.483,.01,0,.067,.062],[1.529,.01,0,.081,.076],
  [1.572,.0,0,.091,.087],[1.622,-.013,0,.106,.091],
  [1.669,-.020,0,.103,.086],[1.716,-.019,0,.079,.075],[1.744,-.021,0,.038,.045]],skin,61,14)
 for(const v of [-1,1]){
  ovalRings(m,[[1.552,-.032,v*.081,.016,.011],[1.579,-.035,v*.089,.022,.015],
    [1.610,-.031,v*.084,.019,.012]],skin,61,7)
  const lid=.090
  m.box(lid,1.628,v*.04,.013,.012,.026,0xd9c7b4,0,61)
  m.box(lid+.007,1.629,v*.039,.009,.011,.010,0x302a25)
  m.box(lid+.004,1.645,v*.042,.008,.008,.034,0x715b4c)
 }
 face(m,[.067,1.626,-.021],[.068,1.626,.021],[.119,1.574,.014],[.120,1.574,-.014],skin,61)
 m.tri([.066,1.563,0],[.12,1.574,-.014],[.12,1.574,.014],0xb9846d,61)
 m.box(.086,1.541,0,.012,.008,.036,0x9d695a,0,61)
 const n=14,rows=[]
 for(const [rise,rx,rz] of [[0,.106,.093],[.05,.101,.088],[.093,.079,.076],[.112,.045,.053]]){
  rows.push(Array.from({length:n},(_,i)=>{
   const a=i*Math.PI*2/n
   const y=1.625+rise+(rise===0?.049*Math.max(0,Math.cos(a)):.012)*Math.cos(a*.5)**2
   return [-.022+rx*Math.cos(a),y,rz*Math.sin(a)]
  }))
 }
 ringSurface(m,rows,hair,60);capRing(m,rows.at(-1),hair,60,true)
}
function limbMesh(m,type){
 const arm=type==='upper-arm'||type==='forearm',leg=!arm,width=arm?.047:.079
 const top=type==='thigh'||type==='upper-arm'
 const color=arm?(top?0x587269:0x526962):0x4b5565
 ovalRings(m,[[0,0,0,width*(top?.85:.83),width*(top?.92:.78)],
  [.15,.003,0,width,width*.98],[.46,-.005,0,width*(top?.94:.89),width*.91],
  [.83,.004,0,width*(top?.76:.68),width*.70],[1,0,0,width*.67,width*.67]],color,63,8)
 if(leg)m.box(.034,.65,0,.01,.111,width*.80,0x5d6570,0,60)
}
function shoeMesh(m){
 ovalRings(m,[[0,.049,0,.132,.069],[.026,.053,0,.134,.072]],0x303636,60,10)
 ovalRings(m,[[.027,.049,0,.127,.067],[.052,.049,0,.115,.063],
  [.092,.001,0,.068,.054],[.113,-.028,0,.052,.045]],0x494647,60,10)
 m.box(.075,.067,0,.045,.011,.067,0x9b9590)
}
function handMesh(m,skin){
 ovalRings(m,[[-.063,.01,0,.018,.020],[-.045,.007,0,.028,.031],[-.014,0,0,.032,.029],[.023,0,0,.030,.023]],skin,61,8)
}
function kneePoint(hip,ankle,length,forward){
 const delta=ankle.map((v,i)=>v-hip[i]),d=Math.hypot(...delta)
 const down=delta.map(a=>a/Math.max(.001,d)),dot=forward.reduce((a,b,i)=>a+b*down[i],0)
 const side=forward.map((a,i)=>a-down[i]*dot)
 const pole=Math.hypot(...side)<1e-5?[0,1,0]:unit(side)
 const depth=Math.sqrt(Math.max(.00002,length*length-d*d*.25))
 return hip.map((p,i)=>p+delta[i]*.5+pole[i]*depth)
}
function alongBone(a,b,side,h){
 const y=b.map((v,i)=>v-a[i]),up=Math.hypot(...y)<.00001?[0,1,0]:unit(y)
 const normal=cross(up,side),long=Math.hypot(...normal)<.00001?[1,0,0]:unit(normal)
 return [long.map(q=>q*h),y,unit(cross(long,up)).map(q=>q*h)]
}
function footCycle(phase,moving){
 const stance=.60, cycle=1.278, progress=phase%1
 if(progress<=stance)return [.5*stance*cycle-progress*cycle,0]
 const t=(progress-stance)/(1-stance),f=t*t*(3-2*t)
 return [stance*cycle*(f-.5),.136*Math.sin(Math.PI*t)*moving]
}
function observedGait(q){
 const key=q.motionKey??q.i??0,store=typeof key==='object'?gaitMemory:trainGaitMemory
 let t=store.get(key)
 if(!t){t={x:q.x,z:q.s,dist:0,motion:0,time:sim};store.set(key,t)}
 const moved=Math.hypot(q.x-t.x,q.s-t.z),dt=Math.max(0,sim-t.time)
 if(dt>0){
   t.motion=response(t.motion,moved>2?0:Math.min(1,moved/dt/1.05),Math.min(dt,.22),.12)
   if(moved<2)t.dist=(t.dist+moved/1.278)%1
   t.x=q.x;t.z=q.s;t.time=sim
 }
 return {phase:t.dist,blend:t.motion}
}
function peopleDraw(actors,program=view){
 const batches=new Map()
 const add=(name,create,place,axes,color)=>{
   if(!batches.has(name))batches.set(name,{asset:rigMesh(name,create),poses:[]})
   batches.get(name).poses.push(rigPose(place,axes,color))
 }
 for(const q of actors){
  const count=peopleStyles.length,variant=(q.index??0)%count,style=peopleStyles[variant],scale=style.height/1.75
  const heading=q.y,axes=rigAxes(heading),vs=axes[2],fx=axes[0]
  const position=[q.x,q.h,q.s]
  const seated=Boolean(q.seated)
  const gait=q.fixed?{phase:0,blend:0}:observedGait(q)
  const breathe=.006*Math.sin(sim*2.35+variant*.87)
  const base=q.seated?[q.x,q.h-.38*scale,q.s]:position
  const body=[base[0],base[1]+breathe+(seated?0:-.021*gait.blend),base[2]]
  const boneAxes=axes.map(a=>a.map(v=>v*scale))
  add('actor-coat',torsoMesh,body,boneAxes,style.coat)
  add('actor-head-'+variant,m=>headMesh(m,style),body,boneAxes,0)
  for(const side of [-1,1]){
   const [stride,lift]=footCycle((gait.phase+(side+1)*.25)%1,gait.blend)
   const hip=rigAt(body,boneAxes,0,.905,side*.091)
   let foot,knee
   if(seated){
    foot=rigAt(position,boneAxes,.396,.018,side*.135)
    knee=rigAt(position,boneAxes,.415,.465,side*.144)
   }else{
    foot=rigAt(position,boneAxes,stride*gait.blend,.008+lift,side*.107)
    if(!q.fixed&&!q.deck&&q.h===height(q.x,q.s))foot[1]=height(foot[0],foot[2])+ .008+lift
    const ankle=rigAt(foot,boneAxes,-.036,.10,0)
    knee=kneePoint(hip,ankle,.438*scale,fx)
   }
   const ankle=rigAt(foot,boneAxes,-.037,.10,0)
   add('actor-thigh',m=>limbMesh(m,'thigh'),knee,alongBone(knee,hip,vs,scale),style.jeans)
   add('actor-shin',m=>limbMesh(m,'shin'),ankle,alongBone(ankle,knee,vs,scale),style.jeans)
   add('actor-shoe',shoeMesh,foot,boneAxes,0)
   const swing=seated?.03:-stride*gait.blend*.53
   const shoulder=rigAt(body,boneAxes,0,1.295,side*.209)
   const elbow=rigAt(body,boneAxes,swing*.47,seated?1.103:1.041,side*.234)
   const hand=rigAt(body,boneAxes,seated?.242:swing+.05,seated?.935:.828,side*.258)
   add('actor-upper-arm',m=>limbMesh(m,'upper-arm'),elbow,alongBone(elbow,shoulder,vs,scale),style.coat)
   add('actor-forearm',m=>limbMesh(m,'forearm'),hand,alongBone(hand,elbow,vs,scale),style.coat)
   add('actor-hand-'+variant,m=>handMesh(m,style.skin),hand,boneAxes,0)
  }
 }
 for(const {asset,poses} of batches.values())rigDraw(asset,poses,program)
}
function drawPeople(crowd,inView){
 const near=[],far=[],limit=[10,15,24,39,52][profile]
 for(const q of crowd){
  if(!inView([q.x,(q.h??height(q.x,q.s))+1,q.s,.95,1.22,.92]))continue
  if(Math.hypot(q.x-x,q.s-s)<limit)near.push({...q,h:q.h??height(q.x,q.s)})
  else far.push([q.x,q.h??height(q.x,q.s),q.s,q.y,0,0,q.moving===false?0:sim*7,1])
 }
 instances(personMesh,far)
 peopleDraw(near)
}
function roomClerks(room,program){
 const station=insideRoom.id==='station'
 const actors=room.furniture.filter(v=>v.kind==='dispatch'||v.kind==='checkout').map(({at:[x,z]},i)=>
  ({x:x+.46,s:z+(station?-.54:.71),h:0,y:station?Math.PI:0,index:station?i+1:2,fixed:true}))
 peopleDraw(actors,program)
}
