// Indoor geometry is not inferred from street imagery. All offsets are
// visual estimates in the local metre grid, not new survey measurements.
const districts=[]
function district(a,b,r,build){
 const m=builder(),{box}=m
 function post(x,z,h,w,color){box(x,height(x,z)+h/2,z,w,h,w,color)}
 function bench(x,z,yaw){
  const y=height(x,z)
  for(const end of [-1,1])box(x+end*.68*Math.cos(yaw),y+.24,z+end*.68*Math.sin(yaw),.08,.48,.47,0x354241,yaw)
  for(let i=-1;i<=1;i++)box(x-i*.16*Math.sin(yaw),y+.48,z+i*.16*Math.cos(yaw),1.85,.055,.147,0x98633e,yaw)
  for(let i=0;i<3;i++)box(x-.22*Math.sin(yaw),y+.64+i*.115,z+.22*Math.cos(yaw),1.85,.10,.045,0x976440,yaw)
 }
 build(m,post,bench)
 districts.push({a,b,r,mesh:m.upload()})
}
district(914,868,53,({box,beam},post,bench)=>{
 for(const [p,q,w,id] of spec.photo){
  if(id==='lift')continue
  const dx=q[0]-p[0],dz=q[1]-p[1],L=Math.hypot(dx,dz)
  if(L<.4)continue
  const at=(t,h,r)=>[p[0]+t*dx-r*dz/L,p[1]+t*dz+r*dx/L,p[2]+t*(q[2]-p[2])+h]
  if(id==='196689676'){
   for(let side of [-1,1]){
    for(const level of [.14,.98])beam(at(0,level,side*1.14),at(1,level,side*1.14),.069,.06,0x485a60)
    for(let i=0;i<L;i+=2.6){
     const [a,b,y]=at(i/L,2.44,side*.97)
     box(a,y,b,.13,.09,.13,0x435258)
    }
   }
  }else if(p[2]>q[2]){
   for(const t of [.04,.96]){
    const [a,b,y]=at(t,.035,0)
    box(a,y,b,.088,.035,w*1.87,0xffc948,Math.atan2(dz,dx))
   }
  }
 }
 // Platform furniture, refuse bin and curb edges.
 for(const [a,b] of [[935,873.65],[899,858.4],[944,873.94]]){
  bench(a,b,.021)
  post(a+1.53,b,.82,.39,0x486367)
  box(a+1.53,height(a+1.53,b)+.74,b,.41,.13,.42,0x25383d)
 }
 for(let i=0;i<9;i++){
  const a=936.6+i*.74,b=843+i*.16
  box(a,height(a,b)+.029,b,.105,.035,2.72,0xf2bc3c,-.51)
 }
 for(let i=0;i<5;i++){
  const a=943.5+i*.86,b=841.8
  for(const off of [-.32,.32])post(a,b+off,.76,.048,0x5a6869)
  box(a,height(a,b)+.77,b,.048,.048,.685,0x596a70)
 }
})
district(883,895,26,({box},post,bench)=>{
 // Station plinth, lamps, dark security grilles and a segmented gutter.
 for(const z of [884.84,897.66]){
  const y=height(881,z)
  for(const a of [874.2,888.1]){
   box(a,y+2.86,z,.54,.105,.39,0x36434a)
   box(a,y+2.79,z,.41,.05,.32,0xffe6aa)
  }
 }
 for(const a of [875.5,885.75]){
  const b=898.17
  post(a,b,6.1,.105,0x55585a)
  for(let k=0;k<4;k++)box(a,height(a,b)+.34+k*1.48,b,.15,.057,.15,0x44484a)
 }
 bench(873.6,898.12,Math.PI)
 for(let i=0;i<4;i++){
  let a=863.3+.89*i,b=896.7
  post(a,b,1.93,.84,i===0?0x447362:0x53646d)
  for(let j=0;j<5;j++)box(a,height(a,b)+.24+j*.36,b+.423,.79,.028,.03,0x233d44)
 }
})
district(932,975,36,({box},post,bench)=>{
 // STR-041..044: low rail at the approach, pale rings and paver bands.
 const yaw=.584
 for(const x of [892.25,894.5]){
  const z=988.04+(x-893.36)*.65
  for(const d of [-3.6,3.6]){
   const a=x-Math.sin(yaw)*d,b=z+Math.cos(yaw)*d
   post(a,b,.79,.094,0x283236)
   box(a,height(a,b)+.688,b,.106,.056,.106,0xc0caca)
  }
 }
 for(const [x,z] of [[937.8,969.9],[946.1,982.3],[921.6,970.8]]){
  const h=height(x,z)
  box(x,h+.033,z,.46,.046,.46,0x584f49,yaw)
  for(let j=0;j<6;j++)box(x+.056*(j-2.5),h+.06,z,.019,.021,.34,0x24292a)
 }
 for(const [a,b] of [[936.98,965.15],[930.49,956.28],[947.26,957.61]]){
  const h=height(a,b)
  for(const y of [3.15,6.16,9.17]){
   for(let i=0;i<11;i++){
    const t=.92+i*.135
    box(a+1.22*Math.cos(t),h+y-.12,b+1.22*Math.sin(t),.17,.064,.11,0x8c8176,t+1.57)
   }
  }
 }
})
district(976,768,24,({box},post,bench)=>{
 // Steel table-tennis net, green table and a two-tone bench.
 const a=980.5,b=766.3,h=height(a,b)
 box(a,h+.77,b,2.74,.07,1.525,0x336d5e,.64)
 box(a,h+.88,b,.034,.18,1.55,0xd1dad5,.64)
 for(const i of [-1,1])box(a+i*.76,h+.37,b+i*.56,.21,.76,1.11,0x606966,.64)
 bench(979.6,772.25,-.91)
})
function renderCentre(span){
 for(const d of districts)if(Math.hypot(x-d.a,s-d.b)<span+d.r)display(d.mesh)
}
