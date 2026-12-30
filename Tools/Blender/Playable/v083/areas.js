// The two stretches of hedge opposite the green galleries in views 22 and 69.
// CP edges supply direction only. Keep the road shoulder and driveway clear.
district(1198,818,40,m=>{
 for(const [a,b] of [[[1170.14,822.58],[1196.8,817.18]],[[1201.5,816.22],[1223,811.75]]]){
  const len=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(len/1.45)
  const u=(b[0]-a[0])/len,v=(b[1]-a[1])/len
  const {at,box,wall,base}=frontage(m,...a,Math.atan2(v,u))
  for(let i=0;i<n;i++){
   const w=len/n,d=(i+.5)*w,r=-1.52
   const [x,z]=at(d,r)
   if(overlapsPaving(x,z,u,v,w/2+.16,.49))continue
   if(![-.5,0,.5].every(k=>[-.41,.41].every(t=>passable(...at(d+w*k,r+t)))))continue
   const y=base(d,r)
   box(d,r,y+.15,w+.012,.42,.29,0x807469,28)
   box(d,r,y+1.06,w+.025,1.74,.72,0x49543a,1)
   box(d,r,y+1.94,w+.01,.17,.59,0x5b6342,1)
   wall(d,r,w,.61)
  }
 }
})
district(922,867,126,m=>makePlatforms(m))
district(920,854,123,m=>{
 const areas=[
  [[874.6,887],[901.9,888.3],7.9,0xaaa79f,23],
  [[902,888.4],[914.1,890.2],6.7,0xa59f94,23],
  [[913.8,890.15],[937,890.1],3.2,0xafa99c,23],
  [[906.2,889],[919.7,903.5],3.4,0xb0a79a,23],
  [[913.8,848],[952.6,848.2],6.35,0x9c9b96,23],
  [[924.6,844.1],[930.7,850.2],5.4,0xb4ada4,23],
  [[951.8,848.1],[981.9,848.8],3.22,0xaaa8a1,23],
  [[875.2,902.2],[893,902.6],3.32,0x82817e,22]
 ]
 for(const [a,b,w,c,k] of areas)ribbon(m,a,b,w,c,k,.027)
})
district(1010,848,60,m=>{
 ribbon(m,[994,845.2],[1054,846.68],1.43,0xaca89c,23)
 ribbon(m,[994,846],[1054,847.48],.166,0xb7b4af,27)
})
district(267,1799,72,m=>{
 // Separate the two D1 decks from the lower road. Connected ramps at each end.
 for(const lane of decks){
  const {a,b,c,d}=lane
  const p=(u,v,h)=>[a+u*c-v*d,upperD1(a+u*c-v*d,b+u*d+v*c,lane)+h,b+u*d+v*c]
  for(let j=-54;j<54;j+=2){
   const band=(l,r,h,col,k)=>m.quad(p(j,l,h),p(j,r,h),p(j+2,r,h),p(j+2,l,h),col,k)
   band(-5.4,5.4,0,0x4c5051,22)
   if(j%6===0)band(-.072,.072,.013,0xeee9d9)
   for(const side of [-1,1]){
    band(5.1*side,5.21*side,.012,0xe6e1d1)
    const w=5.39*side
    m.quad(p(j,w,0),p(j+2,w,0),p(j+2,w,-.62),p(j,w,-.62),0x777a76)
    if(Math.abs(j)<28){
     const [x,y,z]=p(j+1,w,.47)
     m.box(x,y,z,2.01,.22,.11,0x8c9393,Math.atan2(d,c))
     m.box(x,y-.22,z,.084,.61,.09,0x656969)
    }
   }
   band(-5.39,5.39,-.61,0x7d7a74)
  }
  for(const u of [-12.5,12.5]){
   const [x,y,z]=p(u,0,-.52)
   const bottom=earth(x,z)-1
   m.box(x,(y+bottom)/2,z,1.07,y-bottom,10.6,0x96948b,Math.atan2(d,c))
  }
 }
})
