// The footprint and storey count always come from the project registry.
// Facade families are keyed to observed groups; frontage offsets are estimates.
const terraces=new Set([108114988,108117421,107601869,107603268,115264612])
function facadeData(id){
 if(terraces.has(+id))return [0xebe9e2,0x44464b]
 if(id==14546451)return [0xe3dfcd,0x5c5952]
 if(id==14547031)return [0xefe3bf,0x76473b]
 if(id==14547678)return [0xe5e4dc,0x444447]
 if(id==14547929||id==14547899||id==14547988)return [0xe7d9c0,0x904537]
 if(id>=14547619&&id<=14547660)return [0xd8d1c5,0xa45b45]
 if(id==14545276)return [0xdfd7bd,0x963c30]
 if(id==14546574)return [0xedece4,0x424a4d]
}
function customFront(m,id,p,base,eave){
 const front=(a,b)=>frontage(m,(a[0]+b[0])/2,(a[1]+b[1])/2,Math.atan2(b[1]-a[1],b[0]-a[0]))
 if(id==14546451){
  // Green projecting galleries seen from both directions on 8. května.
  const {box}=front(p[5],p[1])
  for(const d of [-6.91,-2.62,2.52,6.83])box(d,.18,base+4.57,.14,9.25,.17,0x435345)
  for(const y of [base+3.26,base+6.2]){
   box(0,.71,y,13.89,.16,1.52,0xcac5b9)
   box(0,1.42,y+.51,13.89,.81,.115,0x48664c,24)
   box(0,1.42,y+1.01,13.94,.054,.084,0x334538)
   for(let j=-6;j<=6;j++)box(j*1.14,1.455,y+.535,.049,1.03,.099,0x344c3a)
   for(const d of [-6.9,6.9])box(d,.72,y+.51,.09,.86,1.39,0x516f4a)
  }
  box(0,.69,eave-.07,14.18,.18,1.63,0x405441)
 }
 if(terraces.has(+id)){
  // Find the SE-facing edge of each module, never the party wall.
  const edges=p.slice(1).map((b,j)=>[p[j],b]).filter(([a,b])=>Math.abs(a[0]-b[0])>3)
  const score=([a,b])=>a[1]+b[1]-.68*(a[0]+b[0])
  const [a,b]=edges.sort((u,v)=>score(v)-score(u))[0]
  const {box}=a[0]<b[0]?front(a,b):front(b,a)
  const L=Math.hypot(a[0]-b[0],a[1]-b[1])
  if(L<5)return
  box(0,.09,base+3.15,L,.39,.2,0x666766)
  box(-L*.29,.16,base+1.32,L*.32,2.52,.23,0x484d55,24)
  for(let k=0;k<8;k++)box(-L*.29,.30,base+.25+.284*k,L*.32,.017,.024,0x898c8b)
  box(.19,.21,base+1.27,1.13,2.43,.2,0x615347)
  box(.42,.34,base+1.51,.44,1.23,.035,0x3e5961,2)
  box(.18,.58,base+2.68,1.82,.14,1.13,0x4c5051)
  box(1.91,.54,base+3.23,2.68,.17,1.11,0xd3cfc6)
  box(1.91,1.045,base+3.74,2.65,.91,.06,0x506671,7)
  for(let k=-1;k<=1;k++)box(1.91+k*1.3,1.08,base+3.76,.045,1.05,.045,0x434a4f)
  box(1.91,1.08,base+4.29,2.7,.054,.054,0x40464b)
 }
 if(id==14546574){
  const {box}=front(p[1],p[0])
  for(let j=0;j<3;j++){
   box(0,.13,base+2.85+j*2.94,8.35,.245,.21,0xf6f5f0)
   for(const d of [-3.92,3.92])box(d,.12,base+1.68+j*2.94,.15,2.85,.13,0xbfbeb6)
  }
  box(0,.03,eave+.09,8.67,.24,.84,0x4a5358)
 }
}
function broadleaf(m,x,z,h,i){
 const y=height(x,z)
 m.box(x,y+.22*h,z,.031*h,.48*h,.031*h,0x635043)
 const crown=(a,b,c,r,k)=>{
  const palette=[0x4f6734,0x627d41,0x435d37,0x788741,0x64732b]
  const point=(j,t)=>[a+Math.cos(j*1.0472+t)*r,b+(t-.23)*r*1.98,c+Math.sin(j*1.0472+t)*r*.9]
  for(let j=0;j<6;j++){
   const A=point(j,0),B=point(j+1,0),C=point(j+1,.48),D=point(j,.48)
   m.tri(A,B,[a,b-r*.87,c],palette[(k+2)%5],6)
   m.quad(A,D,C,B,palette[k%5],6)
   m.tri(D,[a+.05*r,b+1.04*r,c],C,palette[k%5],6)
  }
 }
 crown(x,y+.67*h,z,h*.27,i)
 crown(x+Math.sin(i+1)*h*.18,y+.56*h,z+Math.cos(i+1)*h*.17,h*.21,i+1)
 crown(x-Math.cos(i)*h*.14,y+.78*h,z+Math.sin(i)*h*.14,h*.185,i+3)
}
