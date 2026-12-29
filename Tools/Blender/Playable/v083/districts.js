// Pitches, finishes and heights inferred from the aerial and prior mesh.
// Sokolovna. Long hall between two pale end bays, lower return on the yard side.
district(839,935,42,m=>{
 const {box,point}=frontage(m,838.1,935.04,-.733)
 const P=(u,v)=>point(u,v,-.57-.234*Math.abs(v))
 for(const side of [-1,1]){
  const v=side*7.52
  m.quad(P(-15.42,0),P(15.42,0),P(15.42,v),P(-15.42,v),0x6a6b6c)
  for(let i=-14;i<=14;i+=2){
   m.quad(P(i,0),P(i+.047,0),P(i+.047,v),P(i,v),0x42494e)
  }
  const a=15.42*side
  m.tri(P(a,-7.52),P(a,7.52),P(a,0),0xd6cbb6)
  box(a+.5*side,0,-2.131,1.12,.31,15.46,0xbebdb8)
  box(0,v,-2.283,31.1,.19,.205,0x596566)
  for(const u of [-14.45,14.45])box(u,v,-6.29,.129,8.05,.13,0x52636c)
 }
 box(0,0,-.55,31,.134,.185,0x484e52)
 box(3.21,8.39,-2.265,16.3,.21,2.77,0x56807d)
 for(let j=0;j<7;j++)box(-4.4+j*2.52,8.39,-2.126,.043,.073,2.76,0x9daaaa)
})
// ZŠ. Fit separate fields to the gymnasium and the stepped eastern wing.
district(718,1134,58,m=>{
 const {box}=frontage(m,695.4,1115.8,-.452)
 function array(x,z,w,d,n,k){
  box(x,z,12.224,w,.144,d,0xd1d2cc)
  for(const sign of [-1,1])box(x+sign*w/2,z,12.357,.146,.26,d,0x9ea5a4)
  for(let i=0;i<n;i++)for(let j=0;j<k;j++){
   const a=x+(w-2.2)*((i+.5)/n-.5),b=z+(d-2.22)*((j+.5)/k-.5)
   const W=(w-2.2)/n-1.11,D=(d-2.22)/k-.28
   box(a,b,12.4,W,.097,D,0x3e5164,2)
   for(let h=-2;h<=2;h++)box(a+h*W/6,b,12.456,.029,.019,D,0x92a1a5)
  }
 }
 array(8.83,13.07,17.33,25.89,2,12)
 array(28.09,43.32,7.87,19.65,1,9)
 array(19.34,37.31,7.77,10.48,1,5)
 array(10.43,49.12,7.73,10.11,1,5)
 for(const a of [1.4,5.75,10,14.37]){
  box(a,-.08,8.62,.189,6.43,.34,0x96836c)
  box(a,-.19,7.35,.17,.51,.168,0xe3dbc1)
 }
 box(8.11,-.21,11.91,16.3,.16,.51,0x747e81)
})
// Sokolská. Articulate the municipal roof along its existing eaves.
district(918,904,35,m=>{
 const {box}=frontage(m,901.18,906.81,-.496)
 for(const i of [1.95,9.37,16.46,22.07]){
  box(i,-.17,-10.51,.112,6.08,.133,0x785046)
  box(i,-.19,-7.57,.196,.32,.182,0x6c5142)
 }
 for(const i of [6.82,18.6]){
  box(i,4.87,-3.95,.654,2.31,.629,0x984f39)
  box(i,4.87,-2.78,.84,.13,.81,0xd1c4ac)
 }
 box(4.12,-.49,-10.74,2.61,.14,1.06,0x686966)
 for(const i of [3.23,5.02])box(i,-.51,-11.03,.095,.64,.85,0x515e62)
})
// Two independent motorway decks at the Kunická underpass.
district(266,1799,57,m=>{
 for(const [a,b,c,d] of [[251.45,1784.47,284.66,1798.24],[248,1799.17,281.75,1813]]){
  const u=c-a,v=d-b,L=Math.hypot(u,v)
  const {box}=frontage(m,(a+c)/2,(b+d)/2,Math.atan2(v,u))
  box(0,0,32.33,L+1.6,1.01,11.41,0x94948b)
  box(0,0,32.89,L+1.66,.156,10.86,0x4a4b4c,22)
  for(let i=-16;i<=16;i+=6)box(i,0,32.98,3,.023,.127,0xe6e5d6)
  for(const side of [-1,1]){
   box(0,side*5.48,32.99,L+.95,.41,.42,0xbebbb2)
   box(0,side*5.36,33.71,L+.96,.22,.115,0x8e999b)
   for(let t=-17;t<=17;t+=2)box(t,side*5.36,33.35,.08,.91,.08,0x596369)
   box(side*13,0,29.03,1.77,6.33,11.36,0x9f9e96)
  }
 }
})
district(1966,1258,33,m=>{
 const {box}=frontage(m,1966.41,1258.71,.523)
 for(const side of [-1,1]){
  box(side*9.15,0,-27.9,2.69,5.43,10.27,0xa7a49a)
  box(side*9.15,0,-25.34,2.84,.49,10.56,0xbfbdaf)
  for(const a of [-1,1])box(side*10.31,a*4.86,-27.8,5.79,5.23,.57,0x949387)
 }
})
// Loose aggregate to the edge of the platform rather than a strip of grass.
district(945,865,95,m=>{
 for(const path of spec.railways.slice(0,4))for(let i=1;i<path.length;i++){
  const a=path[i-1],b=path[i]
  if(a[0]<853||a[0]>1024)continue
  const p=([x,z,y],r)=>[x,y-.292,z+r]
  for(const f of [-1,1])m.quad(p(a,f*1.52),p(a,f*2.49),p(b,f*2.49),p(b,f*1.52),0x7d7b78,29)
 }
})
