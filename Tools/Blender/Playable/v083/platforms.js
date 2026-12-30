function platformBounds(i,x){
 const p=spec.rail83.platform[i]
 let lo=Infinity,hi=-Infinity
 for(let j=1;j<p.length;j++){
  const [a,b]=p[j-1],[u,v]=p[j]
  if(x<Math.min(a,u)||x>Math.max(a,u)||a===u)continue
  const z=b+(v-b)*(x-a)/(u-a)
  lo=Math.min(lo,z);hi=Math.max(hi,z)
 }
 if(i===1&&x>=865&&x<=1025){
  const line=spec.rail83.line
  let j=1
  while(line[j][0]<x)j++
  const [a,b]=line[j-1],[u,v]=line[j]
  const z=b+(v-b)*(x-a)/(u-a)
  const blend=clamp(Math.min((x-865)/25,(1025-x)/20),0,1)
  hi+=(z-1.566-hi)*blend
 }
 return [lo,hi]
}
const platformY=x=>-14.4-.003*(x-910)
function onPlatform(x,z){
 if(x<808||x>1036||z<853||z>878)return false
 const [a,b]=platformBounds(z<865?2:1,x)
 return z>=a&&z<=b
}
function makePlatforms(m){
 for(const i of [1,2]){
  const p=spec.rail83.platform[i],xs=p.map(q=>q[0])
  const lo=Math.min(...xs)+.025,hi=Math.max(...xs)-.025
  const points=[lo,hi,...xs.filter(x=>x>lo&&x<hi)]
  for(let x=Math.ceil(lo);x<hi;x++)points.push(x)
  points.sort((a,b)=>a-b)
  const strip=x=>{
   const [l,h]=platformBounds(i,x)
   return [l,l+.27,l+.32,l+.46,h-.46,h-.32,h-.27,h].map(z=>[x,platformY(x),z])
  }
  for(let j=1;j<points.length;j++){
   if(points[j]-points[j-1]<.001)continue
   const a=strip(points[j-1]),b=strip(points[j])
   for(let k=0;k<7;k++){
    const warn=k===2||k===4,slab=k===0||k===6
    m.quad(a[k],a[k+1],b[k+1],b[k],warn?0xe8c23e:slab?0xc0beb8:0xa7a49d,warn?0:slab?27:23)
   }
   for(const k of [0,7]){
    const down=p=>[p[0],p[1]-1.12,p[2]]
    m.quad(a[k],b[k],down(b[k]),down(a[k]),0x827d72,28)
   }
  }
 }
}
