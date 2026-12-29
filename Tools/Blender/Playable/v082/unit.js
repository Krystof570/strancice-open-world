// Original static double-decker. X follows the measured rails in the release.
// Draw each car as a single district, fittings as a second, short-range batch.
const consist=[[927.57,1,471],[901.28,0,71],[875.04,-1,971]]
function railcar(m,X,dir,series,detail){
 const axle=X>920?.017:X<885?.012:.0156
 const Z=867.956+(X-928)*.01594,Y=-15-(X-928)*.00026
 const {box,point,wall,label}=frontage(m,X,Z,Math.atan(axle)+(dir<0?Math.PI:0))
 const p=(u,v,h)=>point(u,v,Y+h)
 const block=(u,v,h,w,d,l,c,k=0)=>box(u,v,Y+h,w,l,d,c,k)
 const blue=0x185988,light=0x4498bd,white=0xe6e8df,glass=0x182b39,black=0x292f33
 const end=dir?10.3:12.87,mid=(end-12.87)/2,L=end+12.87
 if(!detail){
  wall(0,0,25.79,2.84)
  // Form the lower saloon, waist, upper deck and curved shoulders.
  const contour=[[-1.21,.54],[-1.42,.84],[-1.42,2.56],[-1.39,3.98],[-1.26,4.27],[-.96,4.49],[.96,4.49],[1.26,4.27],[1.39,3.98],[1.42,2.56],[1.42,.84],[1.21,.54]]
  const section=(u,scale=1,slope=0)=>contour.map(([v,h])=>p(u-slope*Math.max(0,h-2.14),v*scale,h))
  function join(a,b,colors){
   for(let j=0;j<a.length;j++){
    const k=(j+1)%a.length
    m.quad(a[j],a[k],b[k],b[j],colors[j])
   }
  }
  const cap=(a,u)=>a.forEach((v,j)=>m.tri(v,a[(j+1)%a.length],p(u,0,2.14),white))
  const A=section(-12.87),B=section(end)
  join(A,B,[blue,white,white,light,blue,0xa0a5a6,blue,light,white,white,blue,black])
  cap(A,-12.87)
  if(dir){
   const C=section(12.1,.962,.32),D=section(12.86,.782,.46)
   join(B,C,[blue,white,white,light,blue,blue,blue,light,white,white,blue,black])
   join(C,D,[blue,light,glass,blue,blue,blue,blue,blue,glass,light,blue,black])
   cap(D,12.86)
   const face=(v,h)=>p(12.899-.46*Math.max(0,h-2.14),v,h)
   const panel=(a,b,w,t,color,k=0)=>m.quad(face(-w,a),face(w,a),face(t,b),face(-t,b),color,k)
   panel(.61,1.31,1.01,1.13,blue)
   panel(1.31,1.56,1.12,1.12,light)
   panel(1.56,1.99,1.12,1.12,white)
   panel(2,2.14,1.12,1.12,0x263c48)
   panel(2.14,3.89,1.12,1.064,glass,2)
   panel(3.89,4.26,1.064,.965,blue)
   panel(4.26,4.49,.965,.747,blue)
   block(12.96,0,.91,.46,.54,.31,black)
   block(12.97,0,1.74,.092,.84,.105,0x18639c)
   for(const side of [-1,1]){
    block(12.94,side*.77,1.79,.084,.54,.237,black)
    for(const a of [.65,.89])block(12.99,side*a,1.8,.044,.155,.132,a<.8?0xffebbd:0xb73b38)
    const v=side*1.398
    m.quad(p(9.79,v,2.23),p(11.9,v*.98,2.23),p(11.42,v*.97,3.57),p(9.79,v,3.57),glass,2)
   }
   block(11.974,0,4,.104,.34,.15,0xffefcb)
  }else cap(B,end)
  for(const s of [-1,1]){
   block(mid,s*1.424,1.03,L,.035,.43,blue)
   block(mid,s*1.427,2.46,L,.032,.17,light)
   for(const h of [1.777,3.49]){
    block(0,s*(h<2?1.426:1.415),h,14.55,.026,1.04,blue)
    for(let i=-4;i<=4;i++)block(i*1.59,s*(h<2?1.457:1.446),h,1.35,.052,.843,glass,2)
   }
   for(const d of [-8.44,8.44]){
    block(d,s*1.449,1.671,1.76,.083,2.31,black)
    for(const k of [-1,1]){
     block(d+k*.409,s*1.495,1.68,.78,.045,2.23,0xcb4337)
     block(d+k*.409,s*1.529,2.05,.575,.038,1,glass,2)
    }
    block(d,s*1.46,.537,1.85,.226,.083,0x999e9d)
    block(d,s*1.405,3.48,1.58,.052,.81,glass,2)
   }
   for(const d of dir?[-11.14]:[-11.14,11.14])block(d,s*1.43,2.41,1.97,.048,.87,glass,2)
  }
  for(const u of [-9.28,9.28]){
   block(u,0,.622,4.31,2.44,.63,black)
   block(u,0,4.57,3.22,1.54,.18,0x808689)
   for(const k of [-1,1])block(u+k*1.24,0,.37,.59,1.58,.74,0x333333)
  }
  if(dir>=0)block(-13.14,0,2.41,.63,2.25,3.44,0x383c3d)
  if(series===471){
   block(-4.3,0,4.58,2.44,1.62,.18,0x535553)
   const contact=height(915,866.4)+5.22-Y
   const arm=(a,b,h,k,r)=>m.quad(p(a,r,h),p(b,r,k),p(b,r,k+.068),p(a,r,h+.068),0x414044)
   for(const r of [-.46,.46]){
    arm(-4.96,-3.38,4.65,(4.65+contact)/2,r)
    arm(-3.38,-4.58,(4.65+contact)/2,contact-.07,r)
   }
   block(-4.58,0,contact-.009,.09,1.94,.04,black)
  }
 }else{
  for(const s of [-1,1]){
   for(const d of [-9.28,9.28])for(const offset of [-1.24,1.24]){
    const a=d+offset
    for(let j=0;j<12;j++){
     const rim=i=>p(a+.412*Math.cos(i*Math.PI/6),s*.801,.415+.412*Math.sin(i*Math.PI/6))
     m.tri(p(a,s*.801,.415),rim(j),rim(j+1),0x5b6062)
    }
    block(a,s*1.238,.442,.422,.06,.298,0x66696b)
   }
   for(let j=-4;j<=4;j++)for(const h of [1.987,3.70])block(j*1.59,s*(h<2?1.489:1.48),h,1.36,.018,.036,0x607786)
   for(const d of [-7.4,7.4])block(d,s*1.46,1.54,.089,.033,.11,0xf4ca36)
  }
  if(dir){
   // White divider on the raked cab windscreen and two wipers.
   const pt=(v,h)=>p(12.93-.46*(h-2.14),v,h)
   m.quad(pt(-.026,2.14),pt(.026,2.14),pt(.026,3.89),pt(-.026,3.89),black)
   for(const v of [-.8,.21])m.quad(pt(v,2.19),pt(v+.04,2.19),pt(v+.45,2.95),pt(v+.41,2.95),black)
  }
 }
}
for(const [x,dir,id] of consist){
 district(x,868,18,m=>railcar(m,x,dir,id,false))
 district(x,868,2,m=>railcar(m,x,dir,id,true))
 districts[districts.length-1].range=42
}
