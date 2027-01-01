let busRide=null
const busNames={6:{12:'železniční stanice'},7:{60:'škola',343:'obchodní centrum'}}
const busEntrances=[1.32,-3.77]
const busRows=[-3.00,-2.16,-1.31,-.46,.38,2.38]
const busFloor=.515
const busActive=r=>r.served!==null&&r.hold>.15&&r.hold<7.12&&r.v<.05
function busPoint(r,long,side){
 return [r.x+Math.sin(r.y)*long+Math.cos(r.y)*side,r.s-Math.cos(r.y)*long+Math.sin(r.y)*side]
}
function busRigPose(r){
 return {axes:rigAxes(r.y,road.slope(r)),origin:[r.x,height(r.x,r.s),r.s]}
}
function busLocalAllowed(long,side){
 if(long < -4.25||long>2.82)return false
 if(Math.abs(side)<.285)return true
 return side<.26&&side> -1.02&&busEntrances.some(u=>Math.abs(u-long)<.39)
}
function walkBus(a,b,rate,dt){
 const q=busRide
 if(!q||q.seat||q.boarding>.0||(!a&&!b))return 0
 const rel=yaw-q.r.y
 const u=(a*Math.cos(rel)+b*Math.sin(rel))*Math.min(rate,1.45*dt)
 const v=(a*Math.sin(rel)+b*Math.cos(rel))*Math.min(rate,1.45*dt)
 const n=Math.max(1,Math.ceil(Math.hypot(u,v)/.065))
 const start=[q.u,q.v]
 for(let i=0;i<n;i++){
  if(busLocalAllowed(q.u+u/n,q.v))q.u+=u/n
  if(busLocalAllowed(q.u,q.v+v/n))q.v+=v/n
 }
 return Math.hypot(q.u-start[0],q.v-start[1])
}
function toggleBusSeat(){
 const q=busRide
 if(!q||q.boarding>0)return
 if(q.seat){q.stay=q.u;q.v=0;q.seat=false;playCue('switch');dirty=true;return}
 const row=busRows.reduce((n,u)=>Math.abs(q.u-u)<Math.abs(q.u-n)?u:n,busRows[0])
 if(Math.abs(q.u-row)>.69){notice('Přijdi k řadě sedadel.');return}
 q.u=row+.085
 const hand=Math.sin(yaw-q.r.y)
 q.v=hand<-.24?-.765:.765
 q.seat=true;yaw=q.r.y;pitch=-.09;playCue('switch');dirty=true
}
function busTarget(){
 if(busRide){
  const q=busRide,bus=q.r
  if(q.boarding>0)return null
  const door=busEntrances.find(u=>Math.abs(u-q.u)<.61)
  if(q.seat)return {title:'Vstát ze sedadla',hint:'C · sezení',act:toggleBusSeat}
  const name=busNames[feeder.indexOf(bus)][bus.served]
  if(door===undefined){
   if(busRows.some(a=>Math.abs(a-q.u)<.68))return {title:'Posadit se v autobusu',hint:name??'C · sezení',act:toggleBusSeat}
   return null
  }
  return {title:busActive(bus)?'Vystoupit z autobusu':'Autobus · za jízdy',hint:name??'Vystoupíš na obsluhované zastávce.',
   act:()=>{
    if(!busActive(bus)){notice('Počkej na zastávku.');return}
    for(const offset of [0,.45,-.45])for(const side of [-2.46,-3.22,-3.92]){
     const [a,b]=busPoint(bus,door+offset,side)
     if(!clear(a,b)||blocked(a,b)||train.block(a,b,.30))continue
     if([car,...activeCars(),...localTraffic].some(v=>v!==bus&&Math.hypot(a-v.x,b-v.s)<2.33))continue
     busRide=null;x=a;s=b;yaw=bus.y-Math.PI/2;pitch=-.11;reset();resetGait();playCue('door');changedLife()
     return
    }
    notice('Výstup blokuje překážka. Počkej na volný prostor.')
   }}
 }
 for(const i of [6,7]){
  const r=feeder[i]
  if(!busActive(r))continue
  for(const longitudinal of busEntrances){
   const [a,b]=busPoint(r,longitudinal,-1.23)
   const side=(x-r.x)*Math.cos(r.y)+(s-r.s)*Math.sin(r.y)
   if(side>-1.21||!facing(x,s,a,b,2.38,.36)||!worldLine(a,b))continue
   return {title:'Nastoupit do autobusu',hint:busNames[i][r.served],act:()=>{
    busRide={r,angle:r.y,u:longitudinal,v:-.12,seat:false,boarding:.42,start:[x,height(x,s)+1.62,s]}
    yaw=r.y;pitch=-.12;reset();playCue('door');dirty=true
   }}
  }
 }
 return null
}
function seatBus(dt=0){
 if(!busRide)return
 const q=busRide,r=q.r,turn=Math.atan2(Math.sin(r.y-q.angle),Math.cos(r.y-q.angle))
 yaw+=turn;q.angle=r.y;q.boarding=Math.max(0,q.boarding-dt)
 if(q.boarding===0){const point=busPoint(r,q.u,q.v);x=point[0];s=point[1]}
 dirty=true
}
function busEye(){
 const q=busRide,{origin,axes}=busRigPose(q.r)
 const eye=rigAt(origin,axes,q.u,busFloor+(q.seat?1.205:1.602+headBob()*.42),q.v)
 if(q.boarding<=0)return eye
 const t=1-q.boarding/.42,f=t*t*(3-2*t)
 return eye.map((a,i)=>q.start[i]+(a-q.start[i])*f)
}
function updateBusDash(){
 const q=busRide
 $('busReadout').hidden=!q
 if(q){
  const label=busNames[feeder.indexOf(q.r)][q.r.served]
  textIn('busReadout','Autobus · '+(label&&busActive(q.r)?label:Math.round(Math.abs(q.r.v)*3.6)+' km/h')+
    (q.seat?' · C vstát':' · W A S D ulička · C sednout'))
 }
}
const busPanels=[-4.50,-4.32,-3.77,-3.15,-2.48,-1.52,-.55,.38,.77,1.32,1.94,2.80,3.54,4.14,4.43]
function busOpenBay(u){return busEntrances.some(p=>Math.abs(u-p)<.584)}
function busBody(m){
 const {box}=m,paint=0xeee9da,red=0xb24642,black=0x2d3b3e
 const roofRings=[[-4.5,1.065,2.92],[-4.25,1.193,3.05],[-3.97,1.207,3.078],[3.75,1.213,3.078],[4.15,1.161,3.057],[4.43,1.041,2.957]]
    .map(([u,w,y])=>[[u,y-.16,-w],[u,y-.023,-w*.82],[u,y+.021,0],[u,y-.023,w*.82],[u,y-.16,w]])
 for(let j=1;j<roofRings.length;j++)for(let i=0;i<4;i++)face(m,roofRings[j-1][i],roofRings[j][i],roofRings[j][i+1],roofRings[j-1][i+1],paint,59)
 box(-.04,busFloor-.04,0,8.48,.08,2.32,0x596567,0,60)
 for(const sign of [-1,1]){
  const z=sign*1.194
  const lower=u=>{
   const dx=Math.min(Math.abs(u-2.79),Math.abs(u+2.81))
   return dx>.53?.365:.414+Math.sqrt(.53*.53-dx*dx)
  }
  for(let i=1;i<busPanels.length;i++){
   const a=busPanels[i-1],b=busPanels[i],mid=(a+b)*.5
   if(sign<0&&busOpenBay(mid)){
    box(mid,.472,z,b-a,.09,.175,black);continue
   }
   for(let j=0;j<Math.ceil((b-a)/.19);j++){
    const n=Math.ceil((b-a)/.19),u=a+(b-a)*j/n,w=a+(b-a)*(j+1)/n
    const l=lower(u),h=lower(w)
    face(m,[u,l,z],[w,h,z],[w,Math.max(h,.98),z],[u,Math.max(l,.98),z],red,59)
   }
   face(m,[a,.98,z],[b,.98,z],[b,1.7,z],[a,1.7,z],paint,59)
   box(mid,1.714,z,b-a,.078,.073,black)
   box(mid,2.754,z,b-a,.076,.065,black)
  }
  for(const u of busPanels.filter(x=>x>-4.29&&x<4.2))box(u,2.23,z,.047,1.027,.073,black)
  for(const u of [-4.18,-.68,3.74])box(u,.785,z+sign*.026,.17,.061,.041,0xc58244,0,62)
  box(4.16,2.18,z+sign*.253,.274,.261,.146,black)
  box(4.008,2.18,z+sign*.258,.028,.199,.116,0x9baeb0,0,7)
  rigBeam(m,[4.09,z,1.93],[4.14,z+sign*.241,2.081],.055,.052,black)
  box(4.392,.733,sign*.714,.113,.238,.401,0xcedcd7,sign*.10,58)
  box(-4.490,.906,sign*.844,.068,.328,.17,0x962d26,0,62)
  box(-4.473,.598,sign*.715,.103,.119,.211,red)
 }
 for(const [u,z] of [[4.43,1.06],[-4.5,1.075]]){
  box(u,1.051,0,.112,1.418,z*2,paint,0,59)
  box(u,.47,0,.144,.226,z*2,black)
  box(u,2.818,0,.104,.257,z*2,paint,0,59)
  for(const d of [-1,1])box(u,2.25,d*z,.078,1.116,.105,black)
 }
 for(let i=0;i<7;i++)box(-4.57,1.408+i*.072,0,.013,.024,1.07,0x41494b)
 box(4.449,2.671,0,.083,.177,1.42,0x1e2d30)
 lensLabel(m,'STRANČICE',4.497,2.678,0,1.24,.13,(u,h,v)=>[u,h,-v],0xe9b864)
 box(.41,3.113,0,2.028,.168,1.77,0xc2cacc,0,32)
 for(let i=0;i<12;i++)box(-.42+i*.151,3.201,0,.045,.02,1.64,0x728483)
}
function busGlass(m){
 for(const side of [-1,1]){
  const z=side*1.202
  for(let j=1;j<busPanels.length;j++){
   const a=busPanels[j-1]+.026,b=busPanels[j]-.026
   if(b<=a||side<0&&busOpenBay((a+b)*.5))continue
   face(m,[a,1.753,z],[b,1.753,z],[b,2.71,z],[a,2.71,z],0x819ca4,58)
  }
 }
 for(const u of [-4.535,4.462])face(m,[u,1.772,-1.026],[u,1.772,1.026],[u,2.684,1.026],[u,2.684,-1.026],0xa0b4b8,58)
}
function busDoorMesh(m,glass){
 const {box}=m,d=-1.195
 if(glass){
  box(0,1.934,d,.436,1.247,.026,0x89a6ab,0,58)
  return
 }
 box(0,.945,d,.531,.707,.055,0x38494d)
 for(const u of [-.249,.249])box(u,1.689,d,.051,2.209,.067,0x354447)
 box(0,2.765,d,.508,.074,.066,0x39464a)
 box(0,1.375,d,.505,.042,.029,0xe4c352,0,62)
}
function busCabin(m){
 const {box}=m,grey=0x59676b,blue=0x536d8f,yellow=0xd6ac39
 box(0,busFloor+.003,0,8.64,.022,2.35,0x627073,0,60)
 box(.13,busFloor+.018,0,8.18,.018,.532,0x748489,0,60)
 box(0,2.879,0,8.40,.074,2.24,0xc5ccc7)
 for(const v of [-.629,.629]){
  box(-.37,2.804,v,7.57,.087,.174,grey,0,60)
  box(-.37,2.751,v,7.39,.031,.083,0xeee8cb,0,62)
  box(-.29,2.534,v,7.55,.042,.042,yellow,0,32)
 }
 for(const u of busRows)for(const side of [-1,1]){
  if(side<0&&busEntrances.some(d=>Math.abs(u-d)<.46))continue
  const v=side*.755
  box(u,busFloor+.25,v,.395,.5,.122,0x465459)
  box(u+.08,busFloor+.404,v,.532,.151,.79,blue,0,60)
  box(u-.135,busFloor+.702,v,.108,.54,.79,0x617b9d,0,60)
  box(u-.16,busFloor+.963,v,.085,.116,.716,grey)
  box(u-.091,busFloor+.937,v-.198,.081,.090,.326,0x8499ac,0,60)
  box(u-.091,busFloor+.937,v+.198,.081,.090,.326,0x8499ac,0,60)
  box(u-.12,busFloor+.266,side*.333,.074,.383,.082,grey)
 }
 for(const u of busEntrances)for(const v of [-.278,.278]){
  box(u-.46,1.653,v,.047,2.227,.047,yellow,0,32)
  box(u-.445,1.347,v,.074,.118,.074,0x3c4650)
  box(u-.401,1.359,v,.040,.026,.046,0xdf5c44,0,62)
 }
 for(const u of busEntrances)box(u,busFloor+.008,-1.016,1.093,.040,.304,0xccaa42,0,60)
 box(3.045,1.406,.747,.109,1.762,.702,grey,0,60)
 box(3.92,.828,.573,.912,.54,1.004,0x3b4e56)
 box(3.59,1.212,.546,.433,.159,.721,grey,0,60)
 box(3.35,.968,.662,.497,.151,.665,blue,0,60)
 box(3.13,1.254,.662,.107,.678,.670,blue,0,60)
 box(2.946,2.555,0,.124,.234,1.22,0x172b32)
 lensLabel(m,'STRANČICE',2.882,2.556,0,1.072,.173,(u,y,v)=>[u,y,v],0xe4c368)
}
function drawBus(span,inView){
 const bodies=[],cabins=[],glass=[],leaves=[],leafPanes=[],tyres=[]
 const list=busRide&&!localTraffic.includes(busRide.r)?[...localTraffic,busRide.r]:localTraffic
 for(const r of list){
  if(!r.bus)continue
  const player=busRide?.r===r,d=Math.hypot(r.x-x,r.s-s)
  if(!player&&(d>span+5||!inView([r.x,height(r.x,r.s)+1.5,r.s,5.1,2.48,5.1])))continue
  const {origin,axes}=busRigPose(r),model=rigPose(origin,axes)
  bodies.push(model);glass.push(model)
  if(player||d<(profile<2?18:37))cabins.push(model)
  const open=r.stations&&r.hold>0&&r.served!==null?clamp(Math.min(r.hold,7.5-r.hold)*1.8,0,1):0
  for(const door of busEntrances)for(const side of [-1,1]){
   const pose=rigPose(rigAt(origin,axes,door+side*(.275+.464*open),0,0),axes)
   leaves.push(pose);leafPanes.push(pose)
  }
  for(const a of [-2.81,2.79])for(const v of [-1.019,1.019]){
   const center=rigAt(origin,axes,a,.445,v)
   tyres.push(rigPose(center,rotatedWheel(axes,sim*r.v/.445)))
  }
 }
 if(!bodies.length)return
 rigDraw(rigMesh('bus-body',busBody),bodies)
 rigDraw(rigMesh('bus-cabin',busCabin),cabins)
 rigDraw(rigMesh('bus-doors',m=>busDoorMesh(m,false)),leaves)
 rigDraw(rigMesh('bus-tyres',m=>tyre(m,18,true)),tyres)
 vehicleGlass.push([rigMesh('bus-panes',busGlass),glass])
 vehicleGlass.push([rigMesh('bus-door-pane',m=>busDoorMesh(m,true)),leafPanes])
}
