// Supplemental street lamps are visual estimates, not collision or cadastral data.
for(const [a,b,name,k] of geoData.lines){
 if(!['residential','tertiary'].includes(k))continue
 const angle=Math.atan2(b[1]-a[1],b[0]-a[0]),L=Math.hypot(b[0]-a[0],b[1]-a[1])
 for(let j=0;j<Math.ceil(L/30);j++){
  const t=(j+.5)/Math.ceil(L/30),x=a[0]+t*(b[0]-a[0]),z=a[1]+t*(b[1]-a[1])
  if(lamps84.some(p=>Math.hypot(p[0]-x,p[2]-z)<24))continue
  for(const off of [4.1,-4.1,5.45,-5.45,6.6,-6.6]){
   const X=x+Math.sin(angle)*off,Z=z-Math.cos(angle)*off
   if(!passable(X,Z)||overlapsPaving(X,Z,1,0,.32,.32)||blocked(X,Z)||roadType(X,Z)>=0||railAt(X,Z)[0]<5||Math.abs(height(X,Z)-height(x,z))>1.3)continue
   district(X,Z,7,m=>lamp(m,X,Z,angle+Math.sign(off)*Math.PI/2))
   break
  }
 }
}

const clusters84=new Map()
for(const pt of @crowns@){
 const [x,y,z]=pt,k=tileId(x,z)
 if(!clusters84.has(k))clusters84.set(k,[])
 clusters84.get(k).push(pt)
}
for(const points of clusters84.values()){
 const [a,y,b]=points[0]
 district(a,b,46,m=>points.forEach(([x,y,z],i)=>spray84(m,x,y,z,.27+.21*Math.abs(Math.sin(i*37+x)),i)))
 districts.at(-1).range=99
}
clusters84.clear()
// Align lights to the platform's vertical datum. Avoid the lift and bridge corridor.
for(const i of [1,2])for(const x of [839,864,883,947,971,995,1016]){
 const [a,b]=platformBounds(i,x),z=(a+b)/2,y=platformY(x)
 if(!isFinite(z)||b-a<3||railAt(x,z)[0]<3.2||blocked(x,z))continue
 district(x,z,7,m=>{
  m.box(x,y+2.45,z,.103,4.91,.103,0x526066,0,32)
  m.box(x,y+4.91,z,.29,.12,1.52,0x566367)
  m.box(x,y+4.835,z,.22,.044,1.37,0xffefd7,0,31)
 })
 lamps84.push([x,y+4.77,z])
}
// Existing cornices, openings and spans from the V083 roof survey.
district(947,982,46,m=>{
 const f=frontage(m,926.4,977.61,.643)
 const breaks=[0,7.53,14.7,22.09,29.52,36.57,44.1]
 for(const d of [3.77,18.42,25.79,40.31]){
  f.box(d,-.31,2.025,1.54,.085,.29,0x756963,32)
  f.box(d,-.335,2.36,.071,.541,.052,0xf5ebd7)
  for(const sign of [-1,1]){
   const edge=t=>f.point(d+sign*t*3.63,-.26,3.37-t*1.69)
   const top=t=>f.point(d+sign*t*3.63,-.26,3.47-t*1.69)
   m.quad(edge(0),edge(1),top(1),top(0),0x6a483d)
  }
 }
 for(const d of breaks.slice(1,-1)){
  f.box(d,-.188,1.48,.19,.28,.255,0x534c48,32)
 }
 const n=frontage(m,936.98,965.15,-2.202)
 for(let j=0;j<3;j++){
  const d=1.832+3.664*j
  for(const side of [-1,1])n.box(d+1.644*side,-.16,-9.207,.295,.13,.166,0xf8e8d2)
  n.box(d,-.19,-8.664,.23,.265,.137,0xe9ddd0)
 }
 n.box(5.49,-.13,-8.32,10.96,.104,.235,0xb19d83)
 n.box(5.49,-.13,-8.24,10.96,.078,.31,0xe9dfcd)
})
district(748,981,15,m=>{
 const f=frontage(m,748,981.5,-.677),y=f.base(0,1.05)
 for(const x of [-7,6.98]){
  f.box(x,.83,y+.22,.298,.42,.336,0x737674)
  for(const h of [.4,2.42,2.72])f.box(x,.83,y+h,.29,.061,.282,0x465a4d,32)
 }
 for(let i=-4;i<=4;i++)f.box(i*1.53,1.63,y+2.749,1.496,.047,.155,0xcac1a3)
 f.box(0,1.59,y+3.02,14.78,.084,.144,0x3c4741,32)
})
