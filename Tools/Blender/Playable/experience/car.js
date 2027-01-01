const CAR={size:[4.34,1.78,1.48],seat:[.224,1.248,-.387],axles:[-1.27,1.31],radius:.329}
const paintColors=[0x3e668f,0x964938,0x838b91,0x73865a]
const vehicleGlass=[]
let carDoor=null
const playerDrive=makeDrive(next=>road.fit(next),next=>occupied(next,car),pose=>road.slope(pose),gripAt,
 ()=>['wet','rain'].includes(environment.state().weather))
function gripAt(a,b){
 const label=roadType(a,b)
 return label===7?.86:label===6?.73:label>=0?.98:.56
}
function bodySlice(u,lo,hi,width){
 const w=width
 return [[u,lo,-w*.84],[u,lo+.122,-w],[u,hi-.11,-w],[u,hi,-w*.83],[u,hi,w*.83],[u,hi-.11,w],[u,lo+.122,w],[u,lo,w*.84]]
}
function wheelArch(u){
 const away=Math.min(...CAR.axles.map(x=>Math.abs(x-u)))
 return away>=.397?.372:.325+Math.sqrt(.397**2-away**2)
}
function face(m,a,b,c,d,ink,kind=0){m.quad(a,b,c,d,ink,kind)}
function carBody(m){
 const {box}=m,paint=0x456b8c,black=0x20272a
 // Latitudinal shoulders and separate wing panels leave true tyre and door openings.
 const ends=[[-2.17,.392,.755,.714],[-2.09,.312,.858,.817],[-1.95,.300,.89,.878],
  [-1.76,.299,.90,.888],[-1.54,.297,.90,.89],[-1.28,.302,.90,.89],[-1.02,.302,.908,.889],
  [-.82,.297,.915,.885],[-.40,.305,.919,.880],[-.35,.305,.918,.878],[.84,.305,.912,.879],
  [.90,.305,.904,.883],[1.04,.305,.888,.895],[1.31,.302,.887,.889],[1.56,.312,.865,.885],
  [1.73,.315,.831,.879],[1.96,.32,.799,.859],[2.10,.352,.757,.811],[2.17,.393,.703,.733]]
 const rs=ends.map(q=>bodySlice(...q))
 for(let i=1;i<rs.length;i++){
  const a=rs[i-1],b=rs[i]
  for(const k of [0,2,3,4,6,7]){
   if(k===3&&ends[i-1][0]>-1.96&&ends[i][0]<1.05)continue
   face(m,a[k],b[k],b[(k+1)%8],a[(k+1)%8],k===7?black:paint,k===7?0:59)
  }
  const [u,,h,w]=ends[i-1],[v,,j,d]=ends[i]
  if(u>=-.351&&v<=.841)continue
  for(const side of [-1,1]){
   const steps=Math.max(2,Math.ceil((v-u)/.078))
   for(let q=0;q<steps;q++){
    const clip=t=>{
     const x=u+(v-u)*t, y=h+(j-h)*t-.103, b=w+(d-w)*t
     return [[x,wheelArch(x),side*(b-.009)],[x,y,side*b]]
    }
    const [p0,p1]=clip(q/steps),[s0,s1]=clip((q+1)/steps)
    face(m,p0,s0,s1,p1,paint,59)
    if(wheelArch(p0[0])>.4)rigBeam(m,[p0[0],p0[2],p0[1]],[s0[0],s0[2],s0[1]],.034,.025,black)
   }
  }
 }
 capRing(m,rs[0],paint,59,true);capRing(m,rs.at(-1),paint,59)
 // Roof crown, curved pillars and closed rear quarter.
 const roof=[[-1.426,1.344,.647],[-1.31,1.447,.666],[-.98,1.482,.665],[-.65,1.488,.647],[-.25,1.48,.63],[.11,1.465,.602],[.39,1.421,.564]]
 const rings=roof.map(([u,h,w])=>[[u,h-.056,-w],[u,h-.018,-w*.78],[u,h+.014,0],[u,h-.018,w*.78],[u,h-.056,w]])
 for(let j=1;j<rings.length;j++)for(let q=0;q<4;q++)face(m,rings[j-1][q],rings[j][q],rings[j][q+1],rings[j-1][q+1],paint,59)
 for(const v of [-1,1]){
  rigBeam(m,[.42,v*.57,1.395],[.976,v*.845,.905],.103,.073,paint,59)
  rigBeam(m,[-1.405,v*.646,1.318],[-1.89,v*.84,.893],.115,.115,paint,59)
  rigBeam(m,[-.416,v*.65,1.424],[-.409,v*.854,.89],.083,.061,black)
  for(let i=1;i<rings.length;i++){
   const a=rings[i-1][v<0?0:4],b=rings[i][v<0?0:4]
   rigBeam(m,[a[0],a[2],a[1]-.015],[b[0],b[2],b[1]-.015],.051,.045,paint,59)
  }
  box(-.714,.924,v*.861,.31,.024,.042,black)
  box(-.73,.835,v*.885,.164,.035,.038,0xa0a5a4,0,32)
  box(-1.48,.432,v*.882,.69,.031,.04,black)
  box(1.98,.653,v*.694,.27,.15,.128,0xdbe4dd,-v*.22,7)
  box(2.064,.647,v*.602,.093,.069,.153,0xb7c7c7)
  box(-2.082,.718,v*.719,.159,.217,.217,0x8e3231,v*.24,7)
  box(-2.135,.743,v*.698,.075,.089,.147,0xbd5043)
  box(1.02,1.005,v*.967,.221,.106,.183,paint,-v*.12,59)
  box(.908,1.013,v*1.012,.025,.077,.102,0x8d9996,0,7)
  rigBeam(m,[.96,v*.87,.921],[1.017,v*.927,.989],.053,.052,black)
 }
 for(const u of [-2.167,2.164]){
  const n=Math.sign(u)
  box(u,.515,0,.048,.122,1.135,black)
  box(u+n*.016,.574,0,.038,.061,.445,0xe4e3d3)
  box(u+n*.042,.574,0,.01,.036,.375,0x536064)
 }
 for(let i=0;i<5;i++)box(2.188,.455+i*.024,0,.018,.012,.97,0x384043)
 box(-1.36,1.389,0,.138,.049,1.22,paint,0,59)
 box(-1.134,1.51,0,.030,.091,.03,black,.12)
}
function carGlass(m){
 const glass=0x6a8f9b
 face(m,[.399,1.367,-.552],[.399,1.367,.552],[.965,.93,.799],[.965,.93,-.799],glass,58)
 face(m,[-1.419,1.325,.610],[-1.419,1.325,-.610],[-1.885,.91,-.781],[-1.885,.91,.781],glass,58)
 for(const v of [-1,1]){
  face(m,[-1.402,1.336,v*.63],[-.444,1.369,v*.654],[-.451,.929,v*.843],[-1.825,.932,v*.838],glass,58)
 }
}
function carDoorMesh(m,side,glass=false){
 const v=side,paint=0x456b8c,black=0x263031
 const upper=[[-1.202,.92,v*.855],[-1.202,1.367,v*.648],[-.549,1.370,v*.564],[-.048,.914,v*.845]]
 if(glass){face(m,...upper,0x688997,58);return}
 const {box}=m
 face(m,[-1.205,.424,v*.881],[-.004,.426,v*.884],[-.015,.923,v*.861],[-1.205,.924,v*.865],paint,59)
 face(m,[-1.202,.424,v*.848],[-1.199,.885,v*.829],[-.016,.912,v*.817],[-.006,.422,v*.851],0x384547,60)
 for(let q=0;q<=3;q++){
  const p=upper[q],a=upper[(q+1)%4]
  rigBeam(m,[p[0],p[2],p[1]],[a[0],a[2],a[1]],.039,.030,black)
 }
 box(-.987,.858,v*.889,.165,.029,.041,0xc0c8c0,0,32)
 box(-.932,.731,v*.827,.226,.069,.060,0x4c5758)
 box(-.241,.529,v*.831,.503,.171,.035,0x324142)
}
function carCabin(m){
 const {box}=m,black=0x252f32,grey=0x4c5558,stitch=0x6a7271,cloth=0x59626a
 box(-.43,.389,0,2.82,.068,1.54,black,0,60)
 box(.894,.834,0,.347,.268,1.611,black,0,60)
 box(.834,.954,0,.345,.051,1.608,grey,0,60)
 box(.66,.775,0,.147,.175,.84,0x424e50,0,60)
 box(.720,.974,-.386,.109,.212,.412,black,0,60)
 for(const v of [-.478,-.291]){
  const dial=Array.from({length:24},(_,j)=>[.658,.979+Math.sin(j*Math.PI/12)*.086,v+Math.cos(j*Math.PI/12)*.086])
  capRing(m,dial,0x132125)
  for(let i=0;i<9;i++){
   const a=-2.3+i*.575
   rigBeam(m,[.655,v+Math.sin(a)*.059,.979+Math.cos(a)*.059],
          [.655,v+Math.sin(a)*.080,.979+Math.cos(a)*.080],.004,.003,0xa7bab0,62)
  }
 }
 for(const v of [-.65,-.08,.12,.645]){
  box(.661,.871,v,.031,.080,.147,0x232e31)
  for(let n=0;n<3;n++)box(.642,.848+n*.019,v,.012,.009,.124,stitch)
 }
 box(.612,.881,0,.039,.127,.323,0x273b40)
 lensLabel(m,'LÍPA',.589,.892,0,.247,.067,(u,y,v)=>[u,y,v],0xabc5b2)
 box(-.065,.532,0,1.202,.19,.211,black,0,60)
 box(.194,.682,0,.096,.222,.078,grey,0,60)
 box(.216,.804,0,.076,.057,.085,0xbcbaae,0,32)
 for(const [u,v] of [[-.26,-.423],[-.26,.423],[-1.372,-.418],[-1.372,.418]]){
  box(u,.617,v,.565,.162,.433,cloth,0,60)
  box(u,.705,v-.148,.475,.072,.10,grey,0,60)
  box(u,.705,v+.148,.475,.072,.10,grey,0,60)
  box(u-.294,.851,v,.130,.556,.419,cloth,0,60)
  box(u-.279,1.123,v,.133,.16,.265,black,0,60)
  box(u-.287,1.238,v,.138,.12,.216,cloth,0,60)
 }
 box(.325,1.346,0,.069,.137,.234,0x41494b)
 box(.287,1.343,0,.027,.090,.196,0xaebabb,0,7)
 for(const v of [-.747,.747])for(const u of [-1.2,.92]){
  box(u,.411,v,.192,.022,.141,0x747e80,0,32)
 }
}
function steeringWheel(m){
 const n=28,ring=.167
 const rows=Array.from({length:6},(_,i)=>Array.from({length:n},(_,j)=>{
  const t=j*Math.PI*2/n,a=i*Math.PI/3
  return [.019*Math.sin(a),Math.cos(t)*(ring+.018*Math.cos(a)),Math.sin(t)*(ring+.018*Math.cos(a))]
 }))
 ringSurface(m,[...rows,rows[0]],0x262f30,60)
 m.box(0,0,0,.062,.139,.148,0x373f42)
 for(const v of [-1,1])rigBeam(m,[.001,0,-.013],[0,v*.145,.047],.054,.05,0x364043)
 rigBeam(m,[0,0,0],[0,0,-.147],.054,.045,0x354044)
}
function tyre(m,n=20,bus=false){
 const R=bus?.445:CAR.radius,w=bus?.134:.113
 const rings=[[-w-.002,R*.75],[-w,R*.89],[-w*.69,R],[-w*.30,R*1.005],[w*.31,R*1.005],[w*.70,R],[w,R*.90],[w+.002,R*.76]].map(([v,r])=>
  Array.from({length:n},(_,j)=>[Math.cos(j*2*Math.PI/n)*r,Math.sin(j*2*Math.PI/n)*r,v]))
 ringSurface(m,rings,0x242729,60)
 for(const dir of [-1,1]){
  const v=dir*(w+.006),r=R*(bus?.60:.64)
  const a=Array.from({length:n},(_,j)=>[Math.cos(j*2*Math.PI/n)*r,Math.sin(j*2*Math.PI/n)*r,v])
  capRing(m,a,0x535f64,32,dir<0)
  for(let i=0;i<(bus?8:5);i++){
   const t=i*Math.PI*2/(bus?8:5)
   m.quad([.05*Math.cos(t-.4),.05*Math.sin(t-.4),v+dir*.002],
           [r*.94*Math.cos(t-.12),r*.94*Math.sin(t-.12),v+dir*.004],
           [r*.95*Math.cos(t+.13),r*.95*Math.sin(t+.13),v+dir*.004],
           [.06*Math.cos(t+.38),.06*Math.sin(t+.38),v+dir*.002],0xbfc6bf,32)
  }
  m.box(0,0,v+dir*.009,.091,.091,.027,0x7d8b8c)
 }
}
function rotatedWheel(axes,angle){
 const c=Math.cos(angle),s=Math.sin(angle)
 return [axes[0].map((v,i)=>c*v+s*axes[1][i]),axes[1].map((v,i)=>c*v-s*axes[0][i]),axes[2]]
}
function carRigPose(vehicle,player){
 const [p,r]=player?[playerDrive.pose.pitch,playerDrive.pose.roll]:[0,0]
 return {origin:[vehicle.x,bodyHeight(vehicle.x,vehicle.s,vehicle.y)+.018,vehicle.s],
   axes:rigAxes(vehicle.y,road.slope(vehicle)+p,r)}
}
function drawCars(vehicles){
 const body=[],cabins=[],tyres=[],glass=[],doors=[[],[]],doorPanes=[[],[]],wheels=[]
 for(const [vehicle,index] of vehicles){
  const player=index===0,color=paintColors[index%paintColors.length]
  const {origin,axes}=carRigPose(vehicle,player)
  const model=rigPose(origin,axes,color)
  body.push(model);cabins.push(model);glass.push(model)
  for(const [i,v] of [-1,1].entries()){
   const t=player&&carDoor&&v===carDoor.side?Math.sin(carDoor.progress*Math.PI)*1.13:0
   const hinge=rigAt(origin,axes,.86,0,0)
   const leafAxes=rigAxes(vehicle.y-v*t,road.slope(vehicle))
   const shift=rigAt([0,0,0],axes,0,0,v*.851).map((q,k)=>q-rigAt([0,0,0],leafAxes,0,0,v*.851)[k])
   const o=hinge.map((q,k)=>q+shift[k])
   const model=rigPose(o,leafAxes,color)
   doors[i].push(model);doorPanes[i].push(model)
  }
  for(const a of CAR.axles)for(const v of [-.777,.777]){
   const q=rigAt(origin,axes,a,0,v)
   q[1]=bodyHeight(q[0],q[2],vehicle.y)+CAR.radius
   const yaw=vehicle.y+(a>0?(vehicle.turn||0)*.44:0)
   tyres.push(rigPose(q,rotatedWheel(rigAxes(yaw,road.slope(vehicle)),player?playerDrive.pose.wheel:sim*vehicle.v/ CAR.radius)))
  }
  if(player||Math.hypot(x-vehicle.x,s-vehicle.s)<16){
   wheels.push(rigPose(rigAt(origin,axes,.514,.995,-.377),[axes[0],...rotatedWheel([axes[1],axes[2],axes[0]],-2.8*(vehicle.turn||0)).slice(0,2)]))
  }
 }
 if(!body.length)return
 rigDraw(rigMesh('lp-body',carBody),body)
 rigDraw(rigMesh('lp-cabin',carCabin),cabins)
 rigDraw(rigMesh('lp-wheel',m=>tyre(m,profile>=2?24:16)),tyres)
 rigDraw(rigMesh('lp-steering',steeringWheel),wheels)
 if(drivingNow&&camera===1){
  const {origin,axes}=carRigPose(car,true)
  const dials=[[-.478,Math.abs(car.v)/22],[-.291,playerDrive.pose.rpm/5200]]
  const needles=dials.map(([v,f])=>rigPose(rigAt(origin,axes,.651,.979,v),
    [axes[0],...rotatedWheel([axes[1],axes[2],axes[0]],2.3-4.6*clamp(f,0,1)).slice(0,2)]))
  rigDraw(rigMesh('lp-needle',m=>m.box(0,.026,0,.005,.073,.006,0xe58756,0,62)),needles)
 }
 for(const [i,v] of [-1,1].entries()){
  rigDraw(rigMesh('lp-door'+i,m=>carDoorMesh(m,v)),doors[i])
  vehicleGlass.push([rigMesh('lp-door-pane'+i,m=>carDoorMesh(m,v,true)),doorPanes[i]])
 }
 vehicleGlass.push([rigMesh('lp-window',carGlass),glass])
}
function driverEye(){
 const {origin,axes}=carRigPose(car,true)
 return rigAt(origin,axes,...CAR.seat)
}
function safeDriverSpace(a,b){
 if(!clear(a,b)||blocked(a,b)||train.block(a,b,.20))return false
 return ![...activeCars(),...localTraffic].some(v=>{
  const dx=a-v.x,dz=b-v.s,forward=Math.abs(dx*Math.sin(v.y)-dz*Math.cos(v.y))
  const side=Math.abs(dx*Math.cos(v.y)+dz*Math.sin(v.y))
  return forward<(v.bus?4.71:2.41)&&side<(v.bus?1.52:1.26)
 })
}
function vehicleDoorSite(nearPlayer){
 const {origin,axes}=carRigPose(car,true),sites=[]
 for(const side of [-1,1])for(const f of [.30,.57,-.12]){
  const sweep=[1.09,1.27,1.49,1.69,1.82].map(v=>rigAt(origin,axes,f,0,side*v))
  if(!sweep.every(([a,,b])=>safeDriverSpace(a,b)))continue
  const [a,,b]=sweep.at(-1),distance=Math.hypot(x-a,s-b)
  if(nearPlayer&&(distance>1.61||!worldLine(a,b)))continue
  sites.push({a,b,side,distance})
 }
 return sites.sort((a,b)=>a.distance-b.distance)[0]
}
function selectCarDoor(automatic=false){
 if(carDoor)return true
 if(Math.abs(car.v)>.35){notice('Nejdřív zastav.');return true}
 const entering=!drivingNow
 const site=vehicleDoorSite(entering&&!automatic)
 if(!site){notice('Přijdi k volným předním dveřím.');return true}
 carDoor={...site,entering,progress:0,start:[x,groundEye(),s]}
 if(!entering)carDoor.start=driverEye()
 car.v=0
 reset();playCue('door');dirty=true
 return true
}
function tickDriverDoor(dt){
 if(!carDoor)return
 const d=carDoor
 d.progress=Math.min(1,d.progress+dt/.84)
 if(d.progress<1){dirty=true;return}
 // Revalidate at the end of the animation in case a vehicle has arrived.
 if(d.entering){
  drivingNow=true;flight=0;deck=null;camera=1
  centerLook();playerDrive.reset();sync()
 }else if(safeDriverSpace(d.a,d.b)){
  drivingNow=false;x=d.a;s=d.b;yaw=car.y-d.side*Math.PI/2;pitch=-.06
  car.v=0;hardBrake=false;playerDrive.reset();resetGait()
 }else notice('Výstup blokuje překážka.')
 carDoor=null;dirty=true;changedLife()
}
function carDoorEye(){
 const d=carDoor,f=clamp((d.progress-.20)/.65,0,1),t=f*f*(3-2*f)
 const seat=driverEye(),ground=[d.a,height(d.a,d.b)+1.62,d.b]
 const end=d.entering?seat:ground
 return end.map((q,i)=>d.start[i]+(q-d.start[i])*t)
}
function updateDashboard(){
 const active=drivingNow&&camera===1
 $('driverReadout').hidden=!active
 document.body.classList.toggle('vehicleCabin',active)
 if(active){
  const {gear,rpm}=playerDrive.pose,{head,turn}=life.state.signals
  textIn('instrumentSpeed',String(Math.round(Math.abs(car.v)*3.6)))
  textIn('instrumentStatus',(gear<0?'R':Math.abs(car.v)<.12?'N':gear)+'  ·  '+Math.round(rpm/50)*50+' ot/min'+
   (head?'  ·  světla':'')+(turn===2?'  ·  výstraha':turn===-1?'  ·  ◂':turn===1?'  ·  ▸':''))
 }
}
