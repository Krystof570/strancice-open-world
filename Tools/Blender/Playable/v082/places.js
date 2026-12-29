district(732,1001,22,m=>{
 zebra(m,732.07,999.85,-.351,6)
 const {at}=frontage(m,732.07,999.85,-.351)
 for(const d of [-2.88,2.88])ribbon(m,at(-1.35,d),at(1.35,d),.42,0xac735e,23,.024)
})
district(173.19,598.84,42,m=>{
 const axis=z=>172.62+(z-571.38)*1.14/54.93
 const p=(z,w,h)=>[axis(z)+w,-12.22+(z-560)*.0196+roadTop+h,z]
 const strip=(a,b,h,k,w,u,c)=>m.quad(p(a,w,h),p(b,w,h),p(b,u,k),p(a,u,k),c)
 for(let j=0;j<20;j++){
  const a=571.38+j*54.93/20,b=a+54.93/20
  strip(a,b,-.76,-.76,-4.82,3.39,0x646560)
  for(const s of [-1,1]){
   const w=s<0?-4.79:3.36,edge=s<0?-4.59:3.12
   strip(a,b,-.77,.116,w,w,0x9f9e96)
   strip(a,b,.116,.116,edge,w,0xbfb8ab)
   for(const y of [.51,.85,1.21]){
    strip(a,b,y,y+.087,w,w,0x436174)
    strip(a,b,y+.087,y+.087,w,w-.082*s,0x648395)
   }
   for(let k=0;k<4;k++){
    const [x,y,z]=p(a+k*(b-a)/4,w,.68)
    m.box(x,y,z,.082,1.25,k?.047:.121,0x526978)
   }
   const [x,,z]=p((a+b)*.5,w,0)
   fixedWalls.push([x,z,.02075,.999785,1.41,.138])
  }
 }
 for(const z of [571.38,626.31]){
  const [x,y]=p(z,-.72,-.74)
  m.box(x,y+.37,z,8.16,.74,.18,0x99978c)
  for(const w of [-4.79,3.36]){
   const [u,v]=p(z,w,.64)
   m.box(u,v,z,.137,1.31,.135,0x446175)
  }
 }
 for(const z of [573,625]){
  const [x,y]=p(z,-.72,-.74),h=Math.max(2.4,y-earth(x,z)+.75)
  m.box(x,y-h/2,z,8.16,h,1.18,0x938e82)
 }
})
