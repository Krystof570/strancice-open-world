// Local details in the original metric frame.
// u follows the frontage, positive depth faces the viewer.
function frontage(m,x,z,yaw){
 const u=Math.cos(yaw),v=Math.sin(yaw)
 const at=(d,r=0)=>[x+d*u-r*v,z+d*v+r*u]
 const base=(d,r)=>height(...at(d,r))
 const point=(d,r,y)=>{const [a,b]=at(d,r);return [a,y,b]}
 function box(d,r,y,w,h,t,c,k=0){
  const [a,b]=at(d,r);m.box(a,y,b,w,h,t,c,yaw,k)
 }
 function wall(d,r,w,t){
  fixedWalls.push([...at(d,r),u,v,w/2+.11,t/2+.18])
 }
 function paint(d,r,w,l,h,c,k=0){
  drape(m,[[d-w/2,r-l/2],[d-w/2,r+l/2],[d+w/2,r+l/2],[d+w/2,r-l/2]].map(p=>point(...p,0)),h,c,k)
 }
 // Rasterize each short, original inscription once into horizontal runs.
 function label(text,d,r,y,w,h,c,ink=0xfff9ec){
  box(d,r,y,w,h,.066,c)
  const el=document.createElement('canvas'),H=el.height=22,W=el.width=Math.round(H*w/h)
  const ctx=el.getContext('2d')
  ctx.font='bold 16px Arial';ctx.textAlign='center'
  ctx.fillText(text,W/2,17,W-6)
  const pix=ctx.getImageData(0,0,W,H).data
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){
   const filled=k=>k<W&&pix[(j*W+k)*4+3]>106
   if(!filled(i))continue
   const left=i
   while(filled(i))i++
   const q=(a,b)=>point(d+(a/W-.5)*w,r+.039,y+(.5-b/H)*h)
   m.quad(q(left,j),q(left,j+1),q(i,j+1),q(i,j),ink)
  }
 }
 return {at,base,point,box,wall,paint,label}
}
function nameplate(m,a,b,ang,name){
 const {base,box,label}=frontage(m,a,b,ang),y=base(0,0)
 box(0,0,y+1.23,.081,2.46,.081,0x697175)
 box(0,0,y+.34,.23,.69,.23,0x9f9e94)
 box(0,0,y+2.28,1.52,.38,.09,0xf5ebd6)
 label(name,0,.038,y+2.28,1.46,.32,0xad302c)
}
district(1402,1019,32,(m,post)=>{
 const {at,base,box,wall,paint,label,point}=frontage(m,1402.9,1019.35,1.9)
 for(let j=-5;j<=6;j++){
  const t=2.75*j-1.375,h=base(t,0)
  box(t,0,h+.89,.37,1.94,.37,0x98948a)
  for(let k=1;k<7;k++)box(t,0,h+.255*k,.39,.027,.39,0x77776f)
  box(t,0,h+1.86,.48,.1,.48,0xb3afa3)
  if(j===6)break
  const d=t+1.375,y=base(d,0)
  if(j!==0)box(d,0,y+.17,2.65,.43,.28,0x878478)
  for(const height of [.41,1.49])box(d,0,y+height,2.53,.042,.049,0x3c4946)
  for(let k=-8;k<=8;k++)box(d+k*.14,0,y+.94,.018,1.28,.022,0x434d46)
  wall(d,0,2.73,.26)
 }
 const y=base(0,0)
 label('MŠ STRANČICE',0,.08,y+1.14,1.51,.44,0xf3ecd9,0x343d3a)
 paint(0,-3.96,2.53,7.88,.059,0xb29c88,23)
 paint(0,2.31,26,4.14,.051,0x515354,22)
 for(let i=-4;i<=4;i++){
  paint(i*2.7,2.98,.089,1.53,.081,0xe9e5d7)
  paint(i*2.7,3.7,.76,.092,.082,0xe9e5d7)
 }
 for(const i of [-8,10])tree(m,...at(i,-3.1),6.2,3)
 const g=base(6,-5)
 for(let i of [5.63,6.37])box(i,-5,g+.91,.11,1.84,.12,0xffcb38)
 box(6,-5,g+1.26,.9,.16,.85,0xf8ce39)
 m.quad(point(5.64,-4.59,g+1.32),point(6.36,-4.59,g+1.32),point(6.36,-2.83,g+.22),point(5.64,-2.83,g+.22),0xe73e69)
})
district(748,982,24,m=>{
 const {base,box,label,wall}=frontage(m,748,981.5,-.677)
 const y=base(0,1.05)
 box(0,.27,y+1.42,14.4,3.12,.66,0xe1d6bd)
 box(0,.79,y+2.87,14.7,.19,1.36,0x236149)
 for(let k=-4;k<=4;k++){
  const d=1.53*k
  box(d,.63,y+1.36,1.52,2.37,.11,0xf1eddd)
  box(d,.71,y+1.36,1.39,2.23,.08,0x244653,2)
  box(d,.78,y+2.04,1.41,.054,.05,0xd4e1d3)
  if(k===0){
   box(0,.8,y+1.15,.048,2.24,.05,0xbab9ad)
   box(.14,.83,y+1.11,.03,.44,.03,0xffffff)
  }else{
   box(d,.78,y+.63,1.39,.62,.05,0xbdd489)
   box(d,.82,y+.87,1.38,.085,.03,0xbb453a)
  }
 }
 wall(0,.42,14,.91)
 for(const d of [-5,5]){
  box(d,1.37,base(d,1.37)+.23,.89,.53,.73,0xad7e5d)
  box(d,1.37,base(d,1.37)+.63,.69,.42,.56,0x42633d,6)
 }
 label('POTRAVINY',0,1.46,y+2.82,5.4,.69,0x287347)
})
district(962,1098,28,(m,post)=>{
 nameplate(m,961.08,1094.11,-2.07,'PARTYZÁNSKÁ')
 const {paint}=frontage(m,963.15,1096.4,-.538)
 paint(0,0,.31,4.45,.082,0xe1dfd2)
 for(let j=0;j<4;j++)post(960.3+j*1.58,1093.76-j*.99,.69,.13,0xcac7b9)
 const a=963.92,b=1099.65
 post(a,b,4.51,.095,0x55595d)
 m.box(a,height(a,b)+4.53,b,.44,.16,.44,0x515555)
})
district(670,457,22,m=>nameplate(m,667.35,459,-.31,'ÚZKÁ'))
district(1099,850,14,m=>nameplate(m,1094.83,848.5,-.32,'8. KVĚTNA'))
district(1360,828,51,m=>{
 // Leave the opening towards the north bank clear.
 for(const [x,z] of [[1322,831],[1325,847],[1331,856],[1348,855],[1362,854],[1384,852],[1397,839],[1398,817],[1388,805]]){
  if(passable(x,z)&&!byRoad(x,z,null))tree(m,x,z,5+x%5,x)
 }
 const ring=geoData.ponds.find(r=>contains(r,1361,829))
 if(!ring)return
 for(let i=1;i<ring.length;i++){
  const [a,b]=ring[i-1],[x,z]=ring[i]
  for(let j=0;j<20;j++){
   const k=(j+.75)/20,X=a+k*(x-a),Z=b+k*(z-b)
   if(Z<818||j%6<2)continue
   for(let f=-1;f<=1;f++){
    const h=height(X,Z),y=h+.25+(i*j%7)*.055
    m.tri([X-.11,h,Z],[X+.11,h,Z+.09],[X+f*.23,y,Z+.08],0x758047,6)
   }
  }
 }
})
district(1377,1061,18,m=>{
 const {paint}=frontage(m,1376.9,1060.9,.357)
 for(let i=-3;i<=3;i++)paint(0,i*.83,3.1,.425,.079,0xeae6d8)
 for(const i of [-1,1])paint(0,i*3.86,3.1,1.37,.192,0xac6350,23)
})
district(606,580,46,(m,post)=>{
 const {paint,at}=frontage(m,606.3,578.05,.829)
 for(const side of [-1,1]){
  paint(0,1.43*side,2.08,1.64,.082,0x94372a)
  for(let j=-1;j<=1;j++)for(let d of [-.85,.85])paint(d,side*1.43+j*.49,.28,.31,.096,0xe5d6be)
 }
 for(let d=-22;d<32;d+=23){
  const [a,b]=at(d,4.69)
  post(a,b,6.95,.18,0x898581)
  m.box(a,height(a,b)+6.65,b,.9,.16,.2,0x626461,.83)
 }
})
district(863,756,34,(m,post)=>{
 const {base,box,wall}=frontage(m,861.4,754.63,.404)
 for(let j=-4;j<=6;j++){
  if(j===0)continue
  const d=j*2.52,y=base(d,0)
  box(d,0,y+.21,2.52,.53,.24,0x777068)
  box(d-1.25,0,y+.95,.11,1.9,.11,0x555955)
  if(j===1||j===2||j===3)box(d,0,y+.99,2.49,1.55,.09,0xc97829,24)
  else{
   for(let i=-5;i<=5;i++)box(d+i*.22,0,y+1,.023,1.46,.023,0x494945)
   box(d,0,y+1.68,2.52,.056,.06,0x43474a)
  }
  wall(d,0,2.52,.19)
 }
})
// Keep both approaches unobstructed. Gates are static in their raised state.
district(1273,881,89,(m,post)=>{
 for(const side of [-1,1]){
  const x=1273+side*2.39,z=881+side*8.6,y=height(x,z)
  post(x,z,3.22,.13,0x6a6b69)
  m.box(x,y+.58,z,.56,1.14,.55,0x504e43)
  for(let i=0;i<11;i++)m.box(x,y+1.24+i*.49,z,.13,.5,.13,i%2?0xf9eed5:0xb53128)
  const a=x+side*.61
  post(a,z,3.28,.085,0x545450)
  m.box(a,y+2.03,z,.79,.69,.19,0x222326)
  for(const d of [-.178,.178])m.box(a+d,y+2.1,z,.234,.222,.23,0x702c21)
  for(let f of [-1,1]){
   for(let i=-1;i<=1;i++){
    const p=(j,h)=>[a+j*.47,y+2.99+j*f*.31+h,z+f*.02]
    m.quad(p(i/1.5-.33,-.073),p(i/1.5+.33,-.073),p(i/1.5+.33,.073),p(i/1.5-.33,.073),i?0xcf352e:0xf6f1e4)
   }
  }
  const {paint}=frontage(m,1273-side*1.41,z+side*1.45,.14)
  paint(0,0,5.63,.24,.086,0xedece4)
 }
 for(let j=0;j<20;j++){
  const x=1264-j*3,z=869.8-j*.27,y=height(x,z)
  m.box(x,y+1.49,z,3.05,3.44,.2,0x688973,.09)
  post(x+1.5,z+.13,3.31,.16,0x464e4b)
  for(let i=1;i<4;i++)m.box(x,y+.8*i,z,3.05,.033,.23,0x526653,.09)
  fixedWalls.push([x,z,.996,.09,1.54,.32])
 }
})
// Discrete gantries and suspended wire runs follow the rail centre lines.
for(const [x,z,r,angle,tracks] of [[1273,881,6.1,.102,[-2.49,2.49]],[915,866.4,14,.017,[-12,-3,1.4,12.24]]]){
 district(x,z,97,(m,post)=>{
  const {base,box,at,point}=frontage(m,x,z,angle)
  const h=base(0,0)+5.49
  for(let i=-2;i<=1;i++){
   const d=i*38+18
   for(const t of [-r,r]){
    const g=base(d,t)
    if(h>g)box(d,t,(g+h+.49)/2,.19,h+.49-g,.21,0x555e61)
   }
   box(d,0,h+.38,.16,.17,2*r+.4,0x424e50)
   for(const t of tracks){
    box(d,t,h+.04,.07,.63,.055,0x414244)
    if(i===1)continue
    // Narrow underside of the overpass has clearance for the contact wire.
    box(d+19,t,h-.27,38,.024,.027,0x303638)
    for(let k=0;k<4;k++){
     const a=d+4.75+9.5*k
     box(a,t,h-.135,.02,.275,.023,0x535756)
    }
   }
  }
 })
}
