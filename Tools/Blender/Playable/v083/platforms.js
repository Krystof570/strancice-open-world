// Both the ride and the static meshes use the same per-node railhead heights.
const railMap=new Map(),railEdges=new Map(),railCells=new Map()
const xyKey=p=>p[0]+','+p[1]
let edgeNo=0
for(const l of geoData.lines){
 const [a,b,,k]=l
 if(k!=='rail')continue
 const pair=spec.rail83.profile[edgeNo++]
 const h=a[0]>b[0]?[pair[1],pair[0]]:pair
 railEdges.set(l,h)
 railMap.set(xyKey(a),h[0]);railMap.set(xyKey(b),h[1])
 for(let i=(Math.min(a[0],b[0])-5)>>5;i<=(Math.max(a[0],b[0])+5)>>5;i++)
 for(let j=(Math.min(a[1],b[1])-5)>>5;j<=(Math.max(a[1],b[1])+5)>>5;j++){
  const t=i+128*j
  if(!railCells.has(t))railCells.set(t,[])
  railCells.get(t).push(l)
 }
}
function railSample(x,z,limit){
 const list=railCells.get(tileId(x,z))
 if(!list)return null
 let gap=limit,y=null
 for(const l of list){
  const [a,b]=l,u=b[0]-a[0],v=b[1]-a[1]
  const f=clamp(((x-a[0])*u+(z-a[1])*v)/(u*u+v*v),0,1)
  const d=Math.hypot(x-a[0]-u*f,z-a[1]-v*f)
  if(d<gap){gap=d;const h=railEdges.get(l);y=h[0]+(h[1]-h[0])*f}
 }
 return y===null?null:[y,gap]
}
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
function drawWays(m,tile,near){
 for(const line of tile.lines){
  const h=railEdges.get(line)
  if(!h)continue
  const [a,b]=line,dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz),u=dx/L,v=dz/L
  const pt=(t,r,y)=>[a[0]+u*t-v*r,h[0]+(h[1]-h[0])*t/L+y,a[1]+v*t+u*r]
  const crossing=Math.min(a[0],b[0])<1281&&Math.max(a[0],b[0])>1264&&Math.abs(a[1]-881)<14
  const n=crossing?Math.ceil(L/.42):1
  for(let j=0;j<n;j++){
   const t=L*j/n-.018,e=L*(j+1)/n+.018
   const [x,,z]=pt((t+e)/2,0,0)
   const pad=crossing&&Math.abs(x-1272.64+.158*(z-883.53))<3.86
   function band(l,r,y,w,c,k=0){
    m.quad(pt(t,l,y),pt(t,r,w),pt(e,r,w),pt(e,l,y),c,k)
   }
   band(-1.32,1.32,-.207,-.207,0x776e62,30)
   if(x>1958&&x<1973&&Math.abs(z-1258)<9){
    band(-2.27,2.27,-.38,-.38,0x736d63,30)
    band(-2.27,2.27,-.98,-.98,0x777775)
    for(const i of [-2.27,2.27])band(i,i,-.98,-.38,0x88847e,27)
   }
   for(const side of [-1,1]){
    band(side*1.32,side*1.88,-.207,-.47,0x746b5f,30)
    const d=side*.7175
    band(d-.038,d+.038,0,0,0xc0c3c4)
    if(near){
     for(const k of [-.034,.034])band(d+k,d+k,-.17,-.001,0x6a483d)
     band(d-.068,d+.068,-.142,-.142,0x53463f)
    }
    if(pad)band(side*.79,side*1.53,-.006,-.006,0x43403e,22)
   }
   if(pad)band(-.62,.62,-.006,-.006,0x46433f,22)
  }
  const count=Math.ceil(L/.626)
  for(let j=0;j<count;j++){
   const [x,y,z]=pt((j+.5)*L/count,0,-.196)
   if(crossing&&Math.abs(x-1272.64+.158*(z-883.53))<3.86)continue
   if(near)m.box(x,y,z,.222,.102,2.52,0x958b7e,Math.atan2(v,u),27)
   else{
    const t=(j+.5)*L/count
    m.quad(pt(t-.11,-1.24,-.151),pt(t-.11,1.24,-.151),pt(t+.11,1.24,-.151),pt(t+.11,-1.24,-.151),0x897f73)
   }
  }
  if(near&&!(a[0]>858&&b[0]<969&&a[0]<969&&b[0]>858)){
   m.quad(pt(0,-.016,5.83),pt(0,.016,5.83),pt(L,.016,5.83),pt(L,-.016,5.83),0x333735)
  }
 }
}
