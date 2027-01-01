let insideRoom=null, doorMotion=null, openDoor=0, chair=null
const roomMeshes=new Map(), roomMovables=new Map()
let roomProgram
const roomBounds=(room,x,z,margin=.21)=>Math.abs(x)<room.width/2-margin&&z>margin&&z<room.depth-margin
function roomFree(room,x,z,margin=.21){
 return roomBounds(room,x,z,margin)&&!room.furniture.some(({at:[a,b],size:[w,d]})=>
  Math.abs(x-a)<w/2+margin&&Math.abs(z-b)<d/2+margin)
}
function roomLine(room,x,z,a,b){
 const n=Math.max(2,Math.ceil(Math.hypot(a-x,b-z)/.105))
 for(let i=1;i<n;i++)if(!roomFree(room,x+(a-x)*i/n,z+(b-z)*i/n,.01))return false
 return true
}
function walkRoom(dx,dz){
 if(doorMotion||chair)return
 const n=Math.ceil(Math.hypot(dx,dz)/.095)
 for(let i=0;i<n;i++){
  const p=insideRoom
  if(roomFree(rooms[p.id],p.x+dx/n,p.z))p.x+=dx/n
  if(roomFree(rooms[p.id],p.x,p.z+dz/n))p.z+=dz/n
 }
 dirty=true
}
function adjustDoor(id){
 const entering=!insideRoom
 if(entering&&id==='shop'&&!market.open(1,environment.state().hour)){
  notice('Prodejna je zavřená. Dnes '+(market.hours(1).map(([a,b])=>hhmm(a)+'–'+hhmm(b)).join(', ')||'nemá otevřeno')+'.')
  return
 }
 const room=rooms[id], [xExit,zExit]=room.landing
 if(!entering&&(!safe(xExit,zExit,null)||blocked(xExit,zExit)||train.block(xExit,zExit,.2))){
  notice('Východ je právě zablokovaný.')
  return
 }
 chair=null
 reset()
 openDoor=0
 doorMotion={id,entering,time:0}
 $('doorFade').classList.add('passing')
 playCue('door')
 dirty=true
}
function clearDoor(){
 insideRoom=doorMotion=chair=null
 openDoor=0
 $('doorFade').classList.remove('passing')
}
function tickDoor(dt){
 if(doorMotion){
  doorMotion.time+=dt
  openDoor=Math.min(1,doorMotion.time/.36)
  if(doorMotion.time>=.38){
   const {id,entering}=doorMotion, room=rooms[id]
   if(entering){
    const [a,b,direction]=room.spawn
    insideRoom={id,x:a,z:b}
    x=room.landing[0];s=room.landing[1];deck=null
    yaw=direction;pitch=-.045
   }else{
    insideRoom=null
    x=room.landing[0];s=room.landing[1];deck=null
    yaw=Math.atan2(room.normal[0],-room.normal[1]);pitch=-.08
   }
   openDoor=1;doorMotion=null
   $('doorFade').classList.remove('passing')
   changedLife()
  }
  dirty=true
 }else if(openDoor>0){openDoor=Math.max(0,openDoor-dt*1.65);dirty=true}
}
function validRoom(r){
 return r===null||Boolean(r&&Object.hasOwn(rooms,r.id)&&Number.isFinite(r.x)&&Number.isFinite(r.z)&&roomFree(rooms[r.id],r.x,r.z))
}
function roomPainter(){
 if(roomProgram)return roomProgram
 roomProgram=program(`
 layout(location=0) in vec3 point;
 layout(location=1) in vec4 tint;
 uniform vec3 eye,forward,right,up;
 uniform vec2 projection;
 out vec3 pos,color;
 flat out float kind;
 void main(){
  vec3 ray=point-eye;
  float d=dot(ray,forward);
  gl_Position=vec4(vec2(dot(ray,right),dot(ray,up))*projection,1.003*d-.108,d);
  pos=point;color=tint.rgb/255.;kind=tint.a;
 }
 `,`
 in vec3 pos,color;
 flat in float kind;
 uniform vec3 eye;
 uniform float daylight,deep,wide;
 out vec4 pixel;
 float seam(vec2 g){
  vec2 edge=.5-abs(fract(g)-.5);
  vec2 aa=fwidth(g);
  return min(smoothstep(.011-aa.x,.025+aa.x,edge.x),smoothstep(.011-aa.y,.025+aa.y,edge.y));
 }
 void main(){
  vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
  vec3 lamp=vec3(-2.6,3.2,deep*.48)-pos;
  vec3 lamp2=vec3(3.1,3.2,deep*.73)-pos;
  float l=.52*(.42+.58*abs(dot(n,normalize(lamp))))/(1.+.075*dot(lamp,lamp))
         +.64*(.42+.58*abs(dot(n,normalize(lamp2))))/(1.+.079*dot(lamp2,lamp2));
  float windowGlow=.28*daylight*exp(-.51*pos.z)*(n.y*.18+.82);
  float nearEdge=min(wide-abs(pos.x),min(pos.z,deep-pos.z));
  float bounce=.9-.16*exp(-max(0.,nearEdge)*2.1)*exp(-pos.y);
  vec3 c=color;
  if(kind==1.)c*=.75+.28*seam(pos.xz*1.62);
  if(kind==2.)c*=.87+.081*sin(pos.x*18.+.4*sin(pos.z*8.))+.049*sin(pos.y*51.+sin(pos.x*9.));
  if(kind==3.)c*=.81+.35*pow(max(0.,dot(normalize(lamp),reflect(normalize(pos-eye),n))),9.);
  if(kind==4.)c=mix(c,vec3(.69,.86,.92),daylight*.38)*(1.08-.14*abs(n.y));
  c*=vec3(.65,.62,.56)+l*vec3(1.05,.98,.85)+windowGlow*vec3(.77,.95,1.19);
  c*=bounce;
  if(kind==5.)c=color*1.13;
  pixel=vec4(clamp(c,0.,1.),1.);
 }
 `)
 return roomProgram
}
const roomPalette={wood:0xa27450,oak:0xc9a277,deep:0x274447,ivory:0xe9e1d3,
 charcoal:0x2d3e42,linen:0xe5ddd0,brass:0xbd9a60,tile:0xaab3ac,blue:0x457e99}
const productColors=[0xdaab64,0xa17941,0x68aab2,0xa5ad45,0xd2884a]
function packet(box,goods,x,y,z,offset=0){
 const color=productColors[goods]
 const milk=goods===2
 const h=milk?.243:goods===4?.135:.105
 const w=goods===1?.239:goods===4?.154:.102
 box(x,y+h/2,z,w,h,.117,color,offset)
 box(x,y+h*.63,z-.061,w*.73,h*.29,.014,milk?0xe9f3ea:0xf0e3c4,offset)
 if(milk)box(x,y+h+.021,z,.043,.039,.043,0xf5f2e3,offset,3)
 if(goods===3)box(x,y+h+.014,z,.019,.036,.016,0x5b482f)
}
function interiorMesh(id){
 if(roomMeshes.has(id))return roomMeshes.get(id)
 const room=rooms[id], {width:w,depth:d}=room, m=builder(), {box}=m, c=roomPalette
 const h=3.24,station=id==='station',panel=station?0xd4cab4:0xd9e4dc
 box(0,-.074,d/2,w,.15,d,station?0xc1aa8d:c.tile,0,1)
 box(0,h+.075,d/2,w,.15,d,0xd9e1d7)
 const wall=(x,z,a,b)=>{
   box(x,1.63,z,a,h,b,c.ivory)
   box(x,.52,z,a+.022,.98,b+.024,panel)
   box(x,.995,z,a+.036,.055,b+.036,station?c.wood:c.deep,0,2)
   box(x,.073,z,a+.032,.125,b+.034,c.charcoal)
 }
 wall(-w/2,d/2,.21,d);wall(w/2,d/2,.21,d);wall(0,0,w,.22)
 for(const sign of [-1,1])wall(sign*(w/4+.48),d,w/2-.96,.22)
 box(0,2.77,d,1.92,.94,.24,c.ivory)
 for(const x of [-.97,.97])box(x,1.16,d,.11,2.32,.19,c.charcoal)
 box(0,2.34,d,2.06,.13,.19,c.charcoal)
 for(const sign of [-1,1]){
  const x=sign*(w/4+.46)
  box(x,1.91,d-.145,2.26,1.27,.09,c.deep)
  for(const off of [-.55,.55])box(x+off,1.92,d-.205,1.027,1.11,.056,0xa2c8d2,0,4)
  box(x,1.24,d-.231,2.34,.087,.215,c.wood,0,2)
  box(x,2.63,d-.102,2.38,.13,.165,0xb7c5c0,0,3)
 }
 for(const x of [-w/4,w/4])for(const z of [d*.27,d*.69]){
  box(x,3.148,z,station?1.09:1.75,.108,station?.35:.20,c.charcoal,0,3)
  box(x,3.08,z,station?.984:1.63,.042,station?.267:.135,0xf9eed6,0,5)
 }
 for(const {kind,at:[x,z],size:[a,b]} of room.furniture){
  if(kind==='shelf'){
   for(const at of [z-b/2,z+b/2])box(x,.97,at,a,1.94,.054,c.deep,0,3)
   box(x,1,z,.049,1.84,b,c.charcoal,0,3)
   for(const y of [.17,.635,1.10,1.57]){
    box(x,y,z,a,.063,b,c.wood,0,2)
    for(const dir of [-1,1])box(x+dir*a/2,y-.019,z,.036,.058,b,0xdedbc8,0,3)
   }
  }else if(kind==='cooler'){
   box(x,1.18,z,a,2.36,b,0x506365,0,3)
   for(const y of [.62,1.14,1.65])box(x-a/2-.012,y,z,.075,.05,b,0xb3c3c4,0,3)
   for(let j=-2;j<=2;j++)box(x-a/2-.025,1.29,z+j*.86,.043,1.72,.786,0x8db7bf,0,4)
   box(x-a/2-.039,2.22,z,.047,.075,b*.91,0xf8ffea,0,5)
  }else if(kind==='bench'){
   for(const z2 of [z-b*.41,z+b*.41])box(x,.26,z2,a*.84,.52,.064,c.charcoal)
   const far=x<0?-1:1
   for(let i=0;i<4;i++)box(x+(i-1.5)*.167,.49,z,.151,.078,b,c.wood,0,2)
   for(let i=0;i<3;i++)box(x+far*a*.43,.69+i*.116,z,.067,.102,b,c.wood,0,2)
  }else if(kind==='locker'){
   box(x,1.08,z,a,2.16,b,c.deep,0,3)
   for(const z2 of [z-b*.266,z+b*.266]){
    box(x+a/2,1.09,z2,.061,1.99,b*.477,0x44615d,0,3)
    for(let i=0;i<5;i++)box(x+a/2+.033,1.74+i*.05,z2,.018,.019,b*.27,0x253735,0,3)
    box(x+a/2+.069,1.05,z2+.13,.087,.20,.030,c.brass,0,3)
   }
  }else if(kind==='crates'){
   for(let j=0;j<3;j++){
    box(x-.52+j*.52,.24,z,.46,.48,b*.86,j%2?0xa5805c:c.deep)
    for(let i=0;i<4;i++)box(x-.52+j*.52,.101+i*.112,z+b*.44,.448,.081,.017,c.oak,0,2)
   }
  }else{
   box(x,.48,z,a,.96,b,kind==='dispatch'?c.deep:c.wood,0,2)
   box(x,1,z,a+.11,.11,b+.11,c.charcoal,0,3)
   box(x,1.22,z-.19,.49,.33,.13,c.deep,0,3)
   box(x,1.26,z-.114,.418,.23,.022,0x8cb4a6,0,4)
   for(const offset of [-.3,.28]){
    box(x+offset,.817,z+b/2+.011,.18,.027,.02,c.brass)
   }
   // An original low-poly clerk positioned on the far side of the counter.
   const counterZ=station?z-.47:z+.75
   box(x+.46,1.28,counterZ,.40,.61,.262,kind==='dispatch'?0x65818a:0x6a8d75)
   box(x+.46,1.72,counterZ,.223,.275,.212,0xc79976)
   box(x+.46,1.865,counterZ,.236,.065,.23,0x4c3a31)
   for(const dir of [-1,1]){
    box(x+.46+dir*.247,1.397,counterZ,.106,.258,.162,kind==='dispatch'?0x65818a:0x6a8d75)
    box(x+.46+dir*.258,1.247,counterZ+.059,.091,.143,.156,0xc79976)
   }
   box(x+.46,1.55,counterZ+.114,.088,.11,.027,0xe2d6c6)
  }
 }
 if(station){
  for(const [i,x,z] of room.products)for(let j=0;j<3;j++)packet(box,i,x-.15+j*.15,1.065,z-.26)
  box(0,2.37,.19,2.16,.65,.13,c.deep)
  box(0,2.37,.262,2.02,.52,.019,0xbaced0)
  for(let i=0;i<7;i++)box(-.74+i*.235,2.36,.274,.14,.088,.015,0x4f6970)
 }else{
  box(0,2.37,.17,4.4,.51,.08,c.deep)
  for(let i=0;i<15;i++)box(-3.52+i*.51,.35,.167,.46,.63,.079,i%4?c.deep:c.wood)
 }
 const mesh=m.upload()
 roomMeshes.set(id,mesh)
 return mesh
}
function renderDoor(room){
 const m=builder(),z=room.depth-.061,c=roomPalette
 for(const sign of [-1,1]){
   const leaf=.919,a=sign*openDoor*1.37
   const hinge=sign*.948,px=hinge-sign*Math.cos(a)*leaf/2,pz=z+sign*Math.sin(a)*leaf/2
   m.box(px,1.13,pz,leaf,2.25,.092,c.deep,a)
   m.box(px,1.522,pz-.001,leaf-.124,1.03,.099,0x87a5a9,a,4)
   m.box(px,1.014,pz,leaf*.44,.048,.155,c.brass,a,3)
 }
 const meshes=roomMovables.get(insideRoom.id)||{}
 meshes.door=m.upload(meshes.door);roomMovables.set(insideRoom.id,meshes)
 display(meshes.door)
}
function renderLitter(room){
 if(!room.litter||life.state.job?.id!=='clean')return
 const built=roomMovables.get('station')
 const mask=life.state.job.progress
 if(built.mask!==mask){
  const m=builder()
  for(const [i,[x,z]] of room.litter.entries())if(!(mask&(1<<i))){
   m.box(x,.018,z,.21,.03,.13,0xe8eddf,.35+i*.41)
   m.box(x+.08,.041,z-.042,.083,.012,.074,0xbcc9c0,-.34)
  }
  built.litter=m.upload(built.litter);built.mask=mask
 }
 display(built.litter)
}
function renderRoom(started){
 const room=rooms[insideRoom.id]
 const ratio=Math.min(devicePixelRatio,widths[profile]/innerWidth,widths[profile]*.75/innerHeight)*graphics.scale*renderScale
 const w=Math.max(2,Math.round(innerWidth*ratio)),h=Math.max(2,Math.round(innerHeight*ratio))
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,w,h)
 gl.clearColor(.15,.20,.21,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
 gl.enable(gl.DEPTH_TEST)
 const pg=roomPainter(),f=[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)]
 const r=[Math.cos(yaw),0,Math.sin(yaw)],up=cross(r,f),eye=[insideRoom.x,chair?1.14:1.69,insideRoom.z]
 const lens=h>w?1.18:1.53
 gl.useProgram(pg)
 for(const [key,value] of Object.entries({eye,forward:f,right:r,up}))gl.uniform3fv(u(pg,key),value)
 gl.uniform2f(u(pg,'projection'),lens*h/w,lens)
 gl.uniform1f(u(pg,'daylight'),Math.max(0,Math.sin((environment.state().hour-6)*Math.PI/12)))
 gl.uniform1f(u(pg,'deep'),room.depth);gl.uniform1f(u(pg,'wide'),room.width/2)
 display(interiorMesh(insideRoom.id))
 const cached=roomMovables.get(insideRoom.id)
 if(!cached?.door||cached.amount!==openDoor){
  renderDoor(room)
  roomMovables.get(insideRoom.id).amount=openDoor
 }else display(cached.door)
 renderLitter(room)
 renderStock(room)
 updateSigns({eye,f,r,up,lens})
 drawMs=performance.now()-started
 refreshHUD()
 dirty=Boolean(doorMotion||openDoor)
}

function renderStock(room){
 if(insideRoom.id!=='shop')return
 const cached=roomMovables.get('shop'),stock=life.state.store[1],key=stock.join(',')
 if(cached.stockKey!==key){
  const m=builder()
  for(const [i,x,z,nx] of room.products){
   const count=stock[i]
   for(let j=0;j<count;j++){
    const shelf=Math.floor(j/4),column=j%4
    packet(m.box,i,x-nx*.15,[.666,1.131,1.601][shelf],z+(column-1.5)*.24)
    if(i===2)m.box(x-.08,1.68,z+(column-1.5)*.24,.037,.083,.194,0xe9f3ea,0,5)
   }
  }
  cached.stock=m.upload(cached.stock);cached.stockKey=key
 }
 display(cached.stock)
}
const roomSigns={
 station:[['ČEKÁRNA',[0,2.61,.12]],['OBČERSTVENÍ',[-3.0,2.19,.13]],['SLUŽBY',[2.7,2.16,.13]]],
 shop:[['POTRAVINY',[0,2.37,.11]],['PEČIVO',[-4.9,2.07,7.76]],['OVOCE',[-1.6,2.07,7.76]],
       ['SVAČINY',[1.85,2.07,7.76]],['POKLADNA',[3.55,2.22,9.23]]]
}
let signRoom=null
function updateSigns(camera){
 const layer=$('lifeSigns')
 if(!camera){
  if(signRoom){layer.replaceChildren();signRoom=null}
  return
 }
 const id=insideRoom.id,{eye,f,r,up,lens}=camera
 if(signRoom!==id){
  layer.replaceChildren(...roomSigns[id].map(([label])=>{
   const node=document.createElement('span');node.textContent=label;return node
  }))
  signRoom=id
 }
 roomSigns[id].forEach(([,point],i)=>{
  const ray=point.map((v,j)=>v-eye[j]),dot=axis=>ray.reduce((sum,v,j)=>sum+v*axis[j],0)
  const d=dot(f),node=layer.children[i]
  node.hidden=d<.7
  if(node.hidden)return
  const screenX=innerWidth*.5+dot(r)/d*lens*innerHeight*.5
  const screenY=innerHeight*.5-dot(up)/d*lens*innerHeight*.5
  node.style.left=screenX+'px';node.style.top=screenY+'px'
  node.style.transform='translate(-50%,-50%) scale('+clamp(4.4/d,.52,1.36)+')'
 })
}
