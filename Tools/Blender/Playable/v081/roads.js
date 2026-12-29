// The same planar triangles drive the tyre, foot and rendered surface heights.
// Local coordinates in packed road cells use 2 mm units.
const layers=spec.paving.tiles
const paveColors=[0x555755,0x444849,0x9f9e96,0x908c85,0x94826c,0xbbb7ad,0xd4d0c6,0xb0a795,0xe3e1d5]
const materials=[22,22,23,25,26,23,27,23,0]
const roadTop=.146
const groundAt=(i,j)=>(dem[j*1009+i]-32768)/512
function earth(x,z,rows=0){
 const a=clamp(x*.5,0,1007.999999),b=clamp(z*.5,0,1007.999999)
 const i=a|0,j=(b|0)+rows,u=a-i,v=b-(b|0)
 const A=groundAt(i,j),C=groundAt(i+1,j+1)
 return u<v?A*(1-v)+groundAt(i,j+1)*(v-u)+C*u:A*(1-u)+groundAt(i+1,j)*(u-v)+C*v
}
function roadType(x,z){
 const idx=tileId(x,z),g=layers[idx]
 if(!g)return -1
 const a=(x-Math.floor(x/32)*32)*500,b=(z-Math.floor(z/32)*32)*500
 const end=g[0]+7*g[1]
 for(let j=g[0];j<end;j+=7){
  const k=sections[j]
  if(k===8)continue
  const p=sections[j+1],q=sections[j+2],r=sections[j+3],s=sections[j+4],t=sections[j+5],v=sections[j+6]
  if(a<Math.min(p,r,t)||a>Math.max(p,r,t)||b<Math.min(q,s,v)||b>Math.max(q,s,v))continue
  const A=(r-p)*(b-q)-(s-q)*(a-p),B=(t-r)*(b-s)-(v-s)*(a-r),C=(p-t)*(b-v)-(q-v)*(a-t)
  if((A>=0&&B>=0&&C>=0)||(A<=0&&B<=0&&C<=0))return k
 }
 return -1
}
function kerb(x,z){
 // Ease down at the marked crossing, gate and lowered aprons.
 let d=99
 if(x>1360&&x<1390&&z>1048&&z<1073)d=Math.abs((x-1374.04)*.932+(z-1059.84)*.36)-1.5
 if(Math.abs(x-1178.28)<9&&Math.abs(z-950.48)<9)d=Math.abs((x-1178.28)*.896+(z-950.48)*.444)-1.56
 if(x>542&&x<742&&z<740)d=Math.min(d,Math.abs((x+z+3)%38-19)*.707-1.42)
 if(x>1245&&x<1295&&z>857&&z<900)d=Math.min(d,Math.abs(z-881)-7)
 const t=clamp(d/1.26,0,1)
 return .018+.106*t*t*(3-2*t)
}
const ca=Math.cos(.829),sa=Math.sin(.829)
function cushion(x,z){
 const a=x-606.3,b=z-578.05
 if(Math.abs(a)>3.2||Math.abs(b)>3.2)return 0
 const f=clamp((1.04-Math.abs(a*ca+b*sa))/.46,0,1)
 const g=clamp((.82-Math.abs(Math.abs(b*ca-a*sa)-1.43))/.23,0,1)
 return .068*f*f*(3-2*f)*g*g*(3-2*g)
}
function height(x,z){
 const kind=roadType(x,z)
 if(kind<0)return core(x,z)?originalGround(x,z):earth(x,z,1009)
 const y=earth(x,z)
 if(kind<5)return y+roadTop+cushion(x,z)
 if(kind===7)return y+.139
 return y+roadTop+kerb(x,z)
}
// Test curbside objects once per rigid body instead of for each terrain sample.
function hitsWall(x,z,co,si){
 const hit=([a,b,u,v,w,d])=>{
  const dx=a-x,dz=b-z
  if(Math.abs(dx)>w+3.1||Math.abs(dz)>w+3.1)return false
  const i=Math.abs(u*si-v*co),j=Math.abs(u*co+v*si)
  return Math.abs(dx*si-dz*co)<2.23+w*i+d*j&&Math.abs(dx*co+dz*si)<1.04+w*j+d*i&&
   Math.abs(dx*u+dz*v)<w+2.23*i+1.04*j&&Math.abs(dz*u-dx*v)<d+2.23*j+1.04*i
 }
 if(fixedWalls.some(hit))return true
 const k=tileId(x,z)
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)if(buckets.get(k+128*i+j)?.props.some(hit))return true
 return false
}
function streetCar(){
 if(ride||flight||deck!==null||drivingNow)return
 const options=[]
 for(const [a,b,n,k] of geoData.lines){
  if(k==='rail'||k==='paths'||k==='motorway')continue
  const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz)
  const t=clamp(((x-a[0])*dx+(s-a[1])*dz)/(L*L),0,1)
  const X=a[0]+t*dx,Z=a[1]+t*dz,d=Math.hypot(X-x,Z-s)
  if(d>12)continue
  const sign=dx*Math.sin(yaw)-dz*Math.cos(yaw)>0?1:-1
  const v={...road.spawn(),x:X,s:Z,y:Math.atan2(dx*sign,-dz*sign)}
  if(road.fit(v)&&!occupied(v,car))options.push([d,v,n])
 }
 if(!options.length)return message('Přejdi na volnou silnici')
 const [,v,n]=options.sort((a,b)=>a[0]-b[0])[0]
 gate=1;elapsedLap=0;camera=0
 Object.assign(car,v)
 x=car.x;s=car.s;enter()
 message(n||'Jízda po obci')
}
function pave(m,x,z){
 const g=layers[tileId(x,z)]
 if(!g)return
 const xyz=j=>[x+sections[j]/500,0,z+sections[j+1]/500]
 const edge=(p,q,offset)=>{
  const n=Math.ceil(Math.hypot(p[0]-q[0],p[2]-q[2])/.92)
  const point=i=>{
   const a=p[0]+(q[0]-p[0])*i/n,b=p[2]+(q[2]-p[2])*i/n
   return [a,earth(a,b),b]
  }
  for(let i=0;i<n;i++){
   const a=point(i),b=point(i+1)
   const top=p=>[p[0],p[1]+(typeof offset==='number'?offset:offset(p[0],p[2]))-.002,p[2]]
   m.quad(top(a),top(b),[b[0],b[1]-.02,b[2]],[a[0],a[1]-.02,a[2]],0x78766c)
  }
 }
 const sides=new Map()
 for(let j=g[0],end=j+7*g[1];j<end;j+=7){
  const kind=sections[j],tri=[xyz(j+1),xyz(j+3),xyz(j+5)]
  const walk=kind===5||kind===6
  const offset=walk?(u,v)=>roadTop+kerb(u,v):kind===7?.139:kind===8?roadTop+.009:roadTop
  const nearRamp=walk&&tri.some(([a,,b])=>kerb(a,b)<.123||a>540&&a<744&&b<740||Math.hypot(a-1178,b-950)<21||Math.hypot(a-1374,b-1060)<21)
  function patch(f,n){
   if(!n)return drape(m,f,offset,paveColors[kind],materials[kind])
   const [a,b,c]=f,mid=(p,q)=>[(p[0]+q[0])*.5,0,(p[2]+q[2])*.5]
   const u=mid(a,b),v=mid(b,c),w=mid(c,a)
   for(const t of [[a,u,w],[b,v,u],[c,w,v],[u,v,w]])patch(t,n-1)
  }
  patch(tri,nearRamp?2:0)
  if(kind===8)continue
  for(let i=0;i<3;i++){
   const a=tri[i],b=tri[(i+1)%3]
   const k=p=>Math.round(p[0]*500)*1100000+Math.round(p[2]*500)
   const u=k(a),v=k(b),key=(walk?'w':kind===7?'p':'r')+Math.min(u,v)+'/'+Math.max(u,v)
   if(sides.has(key))sides.delete(key)
   else sides.set(key,[a,b,offset])
  }
 }
 for(const s of sides.values())edge(...s)
}
function speedTable(m,side){
 const p=(u,v)=>{
  v+=1.43*side
  return [606.3+ca*u-sa*v,0,578.05+sa*u+ca*v]
 }
 for(let i=0;i<16;i++)for(let j=0;j<10;j++){
  const u=-1.04+i*.13,v=-.82+j*.164
  drape(m,[p(u,v),p(u+.13,v),p(u+.13,v+.164),p(u,v+.164)],(a,b)=>roadTop+.003+cushion(a,b),0x97392e,22)
 }
}
