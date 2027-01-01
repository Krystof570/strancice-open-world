// Lazily subdivide each loaded 32 m tile into 4 m bins. The triangle
// ordering and the inclusive edge test match the original linear lookup.
const surfaceBins92=new Map()
function roadType(x,z){
 const idx=tileId(x,z),g=layers[idx]
 if(!g)return -1
 const a=(x-Math.floor(x/32)*32)*500,b=(z-Math.floor(z/32)*32)*500
 let bins=surfaceBins92.get(idx)
 if(!bins){
  bins=Array.from({length:64},()=>[])
  for(let j=g[0],end=j+7*g[1];j<end;j+=7){
   if(pavingCategory(sections[j])>=8)continue
   const p=sections[j+1],q=sections[j+2],r=sections[j+3],s=sections[j+4],t=sections[j+5],v=sections[j+6]
   const maxX=Math.min(7,Math.floor(Math.max(p,r,t)/2000)),maxZ=Math.min(7,Math.floor(Math.max(q,s,v)/2000))
   for(let i=Math.floor(Math.min(p,r,t)/2000);i<=maxX;i++)
    for(let k=Math.floor(Math.min(q,s,v)/2000);k<=maxZ;k++)bins[i+8*k].push(j)
  }
  surfaceBins92.set(idx,bins)
 }
 const list=bins[Math.min(7,Math.floor(a/2000))+8*Math.min(7,Math.floor(b/2000))]
 for(const j of list){
  const p=sections[j+1],q=sections[j+2],r=sections[j+3],s=sections[j+4],t=sections[j+5],v=sections[j+6]
  const A=(r-p)*(b-q)-(s-q)*(a-p),B=(t-r)*(b-s)-(v-s)*(a-r),C=(p-t)*(b-v)-(q-v)*(a-t)
  if((A>=0&&B>=0&&C>=0)||(A<=0&&B<=0&&C<=0))return pavingCategory(sections[j])
 }
 return -1
}
