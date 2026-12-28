// Split each strip along the DMR grid and its diagonals, so a convex
// slope cannot poke through an asphalt triangle between its vertices.
function half(poly,fn){
 const out=[]
 for(let i=0;i<poly.length;i++){
  const p=poly[i],q=poly[(i+1)%poly.length],a=fn(p),b=fn(q)
  if(a>=0)out.push(p)
  if((a<0)!==(b<0)){
   const t=a/(a-b)
   out.push([p[0]+(q[0]-p[0])*t,0,p[2]+(q[2]-p[2])*t])
  }
 }
 return out
}
function drape(m,poly,h,color,kind){
 const floor=x=>Math.floor(x/2)*2
 function emit(poly,fn){
  if(poly.length<3)return
  const p=poly.map(([x,,z])=>[x,fn(x,z)+h,z])
  for(let i=2;i<p.length;i++)m.tri(p[0],p[i-1],p[i],color,kind)
 }
 const xs=poly.map(p=>p[0])
 for(let x=floor(Math.min(...xs));x<Math.max(...xs);x+=2){
  const cut=half(half(poly,p=>p[0]-x),p=>x+2-p[0])
  if(!cut.length)continue
  const zs=cut.map(p=>p[2])
  for(let z=floor(Math.min(...zs));z<Math.max(...zs);z+=2){
   const cell=half(half(cut,p=>p[2]-z),p=>z+2-p[2])
   if(!cell.length)continue
   const a=height(x,z),b=height(x,z+2),c=height(x+2,z+2),d=height(x+2,z)
   const diag=p=>p[2]-z-p[0]+x
   emit(half(cell,diag),(u,v)=>a+((b-a)*(v-z)+(c-b)*(u-x))*.5)
   emit(half(cell,p=>-diag(p)),(u,v)=>a+((d-a)*(u-x)+(c-d)*(v-z))*.5)
  }
 }
}
function pitchedRoof(m,p,h,tile,wall){
 let L=0,u,v
 for(let i=1;i<p.length;i++){
  const dx=p[i][0]-p[i-1][0],dz=p[i][1]-p[i-1][1],l=Math.hypot(dx,dz)
  if(l>L){u=-dz/l;v=dx/l;L=l}
 }
 const projection=p.map(([x,z])=>x*u+z*v)
 const hi=Math.max(...projection),lo=Math.min(...projection),mid=(hi+lo)/2
 const slope=Math.min(.59,6.8/(hi-lo))
 const dist=a=>a[0]*u+a[2]*v-mid
 const top=a=>[a[0],h+((hi-lo)/2-Math.abs(dist(a)))*slope,a[2]]
 const parts=pts=>[half(pts,dist),half(pts,a=>-dist(a))]
 roof({tri:(a,b,c)=>{
   for(const f of parts([a,b,c]))for(let i=2;i<f.length;i++)m.tri(top(f[0]),top(f[i-1]),top(f[i]),tile)
 }},p,h,tile)
 for(let i=1;i<p.length;i++){
  const a=[p[i-1][0],h,p[i-1][1]],b=[p[i][0],h,p[i][1]]
  const mid=dist(a)*dist(b)<0?half([a,b],dist).find(t=>Math.abs(dist(t))<1e-5):null
  const line=mid?[a,[mid[0],h,mid[2]],b]:[a,b]
  for(let j=1;j<line.length;j++){
   const l=line[j-1],r=line[j]
   m.quad(l,r,top(r),top(l),wall)
  }
 }
}
const yards=new Map([
 ['Úzká',[3.35,0x645443]],['Topolová',[3.55,0x5e5746]],['Spojovací',[4.1,0x87857c]],
 ['U Parku',[4.45,0x925344]],['Pražská',[4.25,0x605543]],['Partyzánská',[3.36,0x6d6053]],
 ['8. května',[3.85,0x535147]],['Průmyslová',[5.1,0x6a695e]],['Na Vráž',[4.13,0x65483c]],
 ['Na Vyhlídce',[3.02,0x92908a]],['Na Výsluní',[3.14,0xb1aba1]],['Na Sídlišti',[3.98,0x61715f]],
 ['V Březince',[3.84,0x74746b]],['Hrdinů',[5.15,0x486553]],['Revoluční',[5.15,0x695f53]],
 ['K Pískovně',[5.28,0x57534f]],['Březová',[3.95,0x645242]]
])
function verges(m,tile,near){
 for(const [a,b,name] of tile.lines){
  if(!yards.has(name))continue
  const [offset,col]=yards.get(name)
  const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz),u=dx/L,v=dz/L,yaw=Math.atan2(v,u)
  if(L<4)continue
  for(const sign of [-1,1]){
   const point=(d,w=offset)=>[a[0]+u*d-sign*v*w,a[1]+v*d+sign*u*w]
   const [x,z]=point(L/2)
   if(core(x,z)||name==='Na Vráž'&&z>1380&&x>1160&&sign===-1)continue
   const seed=Math.abs(Math.floor(x*19+z*13))
   const hedge=name==='8. května'||seed%4===0
   const high=name==='Na Vyhlídce'||name==='Na Výsluní'
   const h=high?1.83:hedge?1.56:1.04
   const isYard=nearHomes(x,z,24)||high||hedge
   if(!isYard)continue
   for(let j=2;j<L-1.6;j+=2){
    if(j>=L*.42&&j<L*.42+3.1)continue
    const [a,b]=point(j)
    if(!passable(a,b)||byRoad(a,b,name))continue
    tile.props.push([a,b,u,v,1.12,hedge?.42:.26])
    const y=height(a,b)
    m.box(a,y+.14,b,2,.41,.19,0x8c867d,yaw)
    m.box(a,y+.22+h/2,b,1.98,h,hedge?.47:.09,hedge?0x3e613b:col,yaw,hedge?6:24)
    if(near){
     const [l,r]=point(j-1)
     m.box(l,y+.16+h/2,r,.14,h+.49,.18,0x908679,yaw)
     m.box(l,y+.45+h,r,.2,.08,.23,0xb7b0a7,yaw)
    }
   }
   if(seed%3!==0){
    const [a,b]=point(3,offset+1.4)
    if(passable(a,b)&&!byRoad(a,b,name))tree(m,a,b,4+seed%5,seed)
   }
  }
 }
}
function nearHomes(x,z,r){
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
  const t=buckets.get(tileId(x+32*i,z+32*j))
  if(t?.homes.some(([poly])=>Math.hypot(poly[0][0]-x,poly[0][1]-z)<r))return true
 }
 return false
}
function byRoad(x,z,name){
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
  const t=buckets.get(tileId(x+32*i,z+32*j))
  if(t?.lines.some(([p,q,n])=>{
   if(n===name)return false
   const u=q[0]-p[0],v=q[1]-p[1],k=clamp(((x-p[0])*u+(z-p[1])*v)/(u*u+v*v),0,1)
   return Math.hypot(x-p[0]-k*u,z-p[1]-k*v)<3.45
  }))return true
 }
 return false
}
