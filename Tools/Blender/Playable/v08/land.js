// The detailed grid is kept intact. Outside it, use the project's 2m DMR.
const geoData=spec.region,chunk=32
function core(a,b){return a>=630&&a<1056&&b>=734&&b<1216}
function height(a,b){
 if(core(a,b))return centreHeight(a,b)
 const x=clamp(a*.5,0,1007.999),s=clamp(b*.5,0,1007.999)
 const i=Math.floor(x),j=Math.floor(s),u=x-i,v=s-j,k=j*1009+i
 const g=dem
 return ((g[k]*(1-u)+g[k+1]*u)*(1-v)+(g[k+1009]*(1-u)+g[k+1010]*u)*v-32768)/512
}
const buckets=new Map(),scenery=new Map()
function tileId(a,b){return Math.floor(a/chunk)+Math.floor(b/chunk)*128}
function bucket(a,b){
 const id=tileId(a,b)
 if(!buckets.has(id))buckets.set(id,{homes:[],lines:[],solids:[],cover:[],water:[],props:[]})
 return buckets.get(id)
}
function bounds(ring){
 const a=ring.map(p=>p[0]),b=ring.map(p=>p[1])
 return [Math.min(...a),Math.min(...b),Math.max(...a),Math.max(...b)]
}
function contains(ring,x,y){
 let ok=false
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [a,b]=ring[i],[c,d]=ring[j]
  if((b>y)!=(d>y)&&x<(c-a)*(y-b)/(d-b)+a)ok=!ok
 }
 return ok
}
function indexRing(ring,kind,entity){
 const [a,b,c,d]=bounds(ring)
 for(let i=Math.floor(a/chunk);i<=Math.floor(c/chunk);i++)
  for(let j=Math.floor(b/chunk);j<=Math.floor(d/chunk);j++)bucket(i*chunk,j*chunk)[kind].push(entity)
 return [(a+c)/2,(b+d)/2]
}
for(const entry of geoData.homes){
 const [a,b]=indexRing(entry[0],'solids',entry[0])
 if(!core(a,b))bucket(a,b).homes.push(entry)
}
for(const ring of geoData.ponds){
 indexRing(ring,'solids',ring)
 indexRing(ring,'water',ring)
}
for(const f of geoData.cover)indexRing(f[0],'cover',f)
for(const l of geoData.lines){
 const [a,b]=l
 const x=(a[0]+b[0])/2,z=(a[1]+b[1])/2
 bucket(x,z).lines.push(l)
}
function passable(a,b){
 if(!(a>.4&&b>.4&&a<2015.6&&b<2015.6))return false
 if(core(a,b))return heights[cell(a,b)]>-30000&&!obstacle(a,b)
 const list=buckets.get(tileId(a,b))?.solids
 return !list||!list.some(poly=>contains(poly,a,b))
}
function terrainTile(m,tile,x,z){
 const p=(a,b)=>[a,height(a,b),b]
 const cover=tile.cover.find(([ring])=>contains(ring,x+16,z+16))?.[1]
 const color=({farmland:0xa69c6d,industrial:0x958e83,forest:0x556c43,scrub:0x6a824b,meadow:0x91a45e})[cover]||0x82934f
 for(let a=x;a<x+chunk;a+=2)for(let b=z;b<z+chunk;b+=2){
  if(core(a,b))continue
  m.quad(p(a,b),p(a,b+2),p(a+2,b+2),p(a+2,b),color,1)
 }
 for(const ring of tile.water){
  if(core(x+16,z+16))continue
  roof({tri:(a,b,c)=>{
   let cell=half(half([a,b,c],p=>p[0]-x),p=>x+chunk-p[0])
   cell=half(half(cell,p=>p[2]-z),p=>z+chunk-p[2])
   if(cell.length>2)drape(m,cell,.035,0x335559,3)
  }},ring,0,0)
 }
}
function drawWays(m,tile,near){
 for(const [a,b,name,kind,surface] of tile.lines){
  const rail=kind==='rail',path=kind==='paths',major=kind==='tertiary'
  const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz)
  const u=dx/L,v=dz/L
  const w=rail?1.52:path?.82:kind==='motorway'?5.4:major?3.13:kind==='track'?1.68:kind==='service'?1.89:
   ({'Úzká':1.9,'Průmyslová':2.96,'Ke Školce':2.37,'K Pískovně':2.93,'Partyzánská':2.22,'8. května':2.32})[name]||2.52
  const paved=['sett','paving_stones'].includes(surface)
  const gravel=kind==='track'||surface==='ground'||surface==='gravel'
  const color=rail?0x655f59:gravel?0x998e7c:paved?0xa9a39d:path?0x998e81:name==='Na Vráž'?0x454949:0x575958
  function at(t,d,h){
   const x=a[0]+u*t-v*d,z=a[1]+v*t+u*d
   return [x,height(x,z)+h,z]
  }
  const N=Math.ceil(L/1.4)
  for(let j=0;j<N;j++){
   const t=L*j/N,q=L*(j+1)/N
   const [x,,z]=at((t+q)*.5,0,0)
   if(core(x,z))continue
   function band(l,r,h,c,k=0){
    drape(m,[at(t-.035,l,h),at(t-.035,r,h),at(q+.035,r,h),at(q+.035,l,h)],h,c,k)
   }
   band(-w,w,rail?.058:.036,color,paved?23:gravel?0:22)
   if(rail){
    for(const d of [-.718,.718])band(d-.057,d+.057,.154,0x939899)
    if(near){
     for(const e of [t,(q+t)/2]){
      const [x,y,z]=at(e,0,.099)
      m.box(x,y,z,.21,.062,2.52,0x544d46,Math.atan2(v,u))
     }
    }
   }else if(!path){
    const sidewalk=name==='Průmyslová'||name==='Hrdinů'||name==='Revoluční'||name==='Rudé armády'
    if(sidewalk||name==='K Pískovně'){
     const side=name==='Průmyslová'||name==='K Pískovně'?1:-1
     const edge=w*side,outer=(w+1.45)*side
     const apron=name==='Průmyslová'&&Math.floor((x+z)/5)%6===1
     const h=apron?.073:.161
     band(edge,outer,h,apron?0xb77561:0xbdb9b2,23)
     band(edge,edge+side*.145,h+.013,0xdddad1)
     m.quad(at(t,edge,.01),at(t,edge,h),at(q,edge,h),at(q,edge,.01),0x827d78)
    }
    if(major)for(const d of [-w+.19,w-.19])band(d-.055,d+.055,.081,0xdedbc8)
   }
  }
 }
}
function roof(m,ring,y,c){
 // Ear clipping for concave cadastral footprints.
 const det=(a,b,d)=>(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
 const pts=ring.slice(0,-1)
 if(pts.reduce((s,p,i)=>s+det([0,0],p,pts[(i+1)%pts.length]),0)<0)pts.reverse()
 const lift=p=>[p[0],y,p[1]]
 while(pts.length>2){
  let found=false
  for(let i=0;i<pts.length;i++){
   const a=pts[(i+pts.length-1)%pts.length],b=pts[i],d=pts[(i+1)%pts.length]
   if(det(a,b,d)<0)continue
   if(pts.some(p=>p!==a&&p!==b&&p!==d&&det(a,b,p)>0&&det(b,d,p)>0&&det(d,a,p)>0))continue
   m.tri(lift(d),lift(b),lift(a),c)
   pts.splice(i,1);found=true;break
  }
  if(!found)break
 }
}
function house(m,[p,id,storeys,use],near){
 const school=id==14546574
 const levels=clamp(+storeys||1,1,6)
 const z=p.map(([x,s])=>height(x,s)),base=z.reduce((s,n)=>s+n,0)/z.length
 const modern=p[0][1]>1475&&p[0][0]>850&&p[0][0]<1145
 const wall=school?0xe3e1d7:modern?0xe2e1da:[0xd8c6b0,0xd4c6a1,0xe7dcbf,0xe6e1d8,0xc0ad9d,0xc28868,0xbcc5ae][Math.abs(id)%7]
 const eave=base+.43+levels*2.94
 const bottom=Math.min(...z)-.37
 const tile=modern?0x44464b:[0x944f3a,0x574b47,0x694337,0x7d4634,0x4e5056][Math.abs(id)%5]
 const gable=!school&&p.length===5&&levels<=3
 for(let i=1;i<p.length;i++){
  const [x,s]=p[i-1],[u,v]=p[i],d=Math.hypot(u-x,v-s)
  if(d<.05)continue
  m.quad([x,bottom,s],[u,bottom,v],[u,eave,v],[x,eave,s],wall)
  if(!near||d<2.1)continue
  const yaw=Math.atan2(v-s,u-x),count=Math.max(1,Math.floor(d/(school?1.92:3.34)))
  const along=(f,y,w,h,t,c,k=0)=>m.box(x+(u-x)*f,y,s+(v-s)*f,w,h,t,c,yaw,k)
  along(.5,base+.145,d,.52,.11,0x92867c)
  along(.5,eave-.07,d,.15,.25,0x5c5148)
  for(let j=0;j<count;j++)for(let level=0;level<levels;level++){
   const f=(j+.5)/count,h=base+1.96+level*2.94
   if(!school&&i===1&&level===0&&j===0){
    along(f,base+1.21,1.14,2.34,.16,0x544436)
    along(f,base+2.49,1.51,.12,.98,0x535151)
    continue
   }
   const w=school?1.47:1.26
   along(f,h,w+.14,1.55,.135,modern?0x4b4d50:0xf5f2e5)
   along(f,h,w,1.39,.16,0x3e5361,2)
   along(f,h,.052,1.42,.19,0xe1e0df)
   along(f,h-.76,w+.22,.079,.32,0xc2bcb2)
   if(school&&j<count-1)along((j+1)/count,h,.27,1.65,.18,[0xdf647c,0x68a1bc,0xe7c44c][(j+level)%3])
  }
 }
 if(!gable){
  if(!school&&levels<=3&&p.length<=28)pitchedRoof(m,p,eave,tile,wall)
  else roof(m,p,eave,school?0x575958:tile)
  return
 }
 const [a,b,c,d]=p
 const r=[a,b,c,d].map(([x,s])=>[x,eave,s])
 if(Math.hypot(a[0]-b[0],a[1]-b[1])>Math.hypot(c[0]-b[0],c[1]-b[1]))r.push(r.shift())
 const [A,B,C,D]=r
 const top=eave+Math.min(3.55,Math.hypot(A[0]-B[0],A[2]-B[2])*.34)
 const l=[(A[0]+B[0])/2,top,(A[2]+B[2])/2],t=[(C[0]+D[0])/2,top,(C[2]+D[2])/2]
 m.tri(A,B,l,wall);m.tri(C,D,t,wall)
 m.quad(A,l,t,D,tile);m.quad(B,C,t,l,tile)
}
function tileObjects(m,tile,a,b,near){
 tile.props.length=0
 terrainTile(m,tile,a,b)
 drawWays(m,tile,near)
 for(const h of tile.homes)house(m,h,near)
 verges(m,tile,near)
 if(tile.cover.some(([r,t])=>t==='forest'||t==='scrub')){
  for(let i=0;i<24;i++){
   const x=a+((i*97.83+a*7.31)%32),z=b+((i*i*31.16+b*5.61)%32)
   if(core(x,z)||!tile.cover.some(([r,t])=>(t==='forest'||t==='scrub')&&contains(r,x,z)))continue
   if(tile.lines.some(([p,q])=>Math.abs((q[1]-p[1])*(x-p[0])-(q[0]-p[0])*(z-p[1]))<4*Math.hypot(q[1]-p[1],q[0]-p[0])))continue
   tree(m,x,z,5+(i%5),i)
  }
 }
}
function tree(m,x,z,h,i){
 const y=height(x,z)
 m.box(x,y+h*.23,z,.24,h*.5,.24,0x584838)
 const color=[0x486541,0x6b833f,0x789244,0x445d35][i%4]
 const p=(j,f,r)=>[x+Math.cos(j*.8976)*h*r,y+h*(f+.026*Math.sin(i+j*3)),z+Math.sin(j*.8976)*h*r]
 for(let j=0;j<7;j++){
  const q=(j+1)%7,a=p(j,.48,.24),b=p(q,.48,.24),c=p(q,.74,.29),d=p(j,.74,.29)
  m.tri([x+h*.04,y+h,z],d,c,color,6)
  m.quad(a,b,c,d,color,6)
  m.tri([x,y+h*.28,z],b,a,color,6)
 }
}
const fixedWalls=[]
function blocked(a,b){
 const hit=([x,z,u,v,w,d])=>Math.abs((a-x)*u+(b-z)*v)<w&&Math.abs((b-z)*u-(a-x)*v)<d
 if(fixedWalls.some(hit))return true
 const k=tileId(a,b)
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)
  if(buckets.get(k+i*128+j)?.props.some(hit))return true
 return false
}
let landRevision=0
function streamLand(span){
 const todo=[]
 const reach=span+39
 for(const [k,v] of scenery)if(Math.hypot(x-v.x,s-v.s)>reach+42){
  gl.deleteBuffer(v.mesh.obj);scenery.delete(k)
 }
 for(let i=Math.max(0,Math.floor((x-reach)/chunk));i<=Math.min(62,Math.floor((x+reach)/chunk));i++)
  for(let j=Math.max(0,Math.floor((s-reach)/chunk));j<=Math.min(62,Math.floor((s+reach)/chunk));j++){
   const a=i*chunk,b=j*chunk,k=i+j*128
   if(core(a,b)&&core(a+32,b+32))continue
   const d=Math.hypot(a+16-x,b+16-s)
   if(d>reach)continue
   const e=scenery.get(k),near=d<63+profile*16+(e?.near?9:0)
   if(!e||e.near!==near)todo.push({k,a,b,near,d})
  }
 todo.sort((a,b)=>a.d-b.d)
 for(const {a,b,k,near} of todo.slice(0,3)){
  const m=builder()
  tileObjects(m,bucket(a,b),a,b,near)
  const old=scenery.get(k)
  if(old)gl.deleteBuffer(old.mesh.obj)
  scenery.set(k,{x:a+16,s:b+16,mesh:m.upload(),near})
  revision++
 }
 landRevision=Math.max(0,todo.length-3)
}
function renderLand(span,dir){
 for(const e of scenery.values()){
  const dx=e.x-x,dz=e.s-s
  if(Math.hypot(dx,dz)>span+44)continue
  if(dir&&dx*dir[0]+dz*dir[2]<-48-Math.abs(dir[1])*70)continue
  display(e.mesh)
 }
}
