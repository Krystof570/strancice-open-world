// Run actual walk / full car collision code at <= 1 m spacing in both builds.
const vm=require('node:vm'),fs=require('node:fs')
const version=process.argv[2]||'V084A'
const {load}=require(process.argv[3]||'./load.cjs')
const {world:w,spec}=load(version)
const report=vm.runInContext(`(()=>{
 const zones=Array.from({length:64},()=>({roads:0,walks:0,rails:0,houses:0,trees:0,fences:0,asphalt:0,fail:0,step:0}))
 const zone=(a,b)=>zones[clamp(a/252|0,0,7)+8*clamp(b/252|0,0,7)]
 const car=driving(spec.route,passable,height,hitsWall),bad=[],steps=[],trees=[],walls=[]
 const boundsOnly=[],collisions=[],foot=[]
 const inside=(x,z)=>x>.4&&z>.4&&x<2015.6&&z<2015.6
 const unbounded=driving(spec.route,(x,z)=>!inside(x,z)||passable(x,z),height,hitsWall)
 const props=[...buckets.values()].flatMap(t=>t.props)
 for(const [a,b,u,v,w,d] of [...fixedWalls,...props]){
  zone(a,b).fences++
  if(overlapsPaving(a,b,u,v,w,d))walls.push([a,b,u,v,w,d,roadType(a,b)])
 }
 for(const [p] of geoData.homes)zone(...p[0]).houses++
 for(const [k,g] of Object.entries(layers))zone(32*(k%128),32*(k>>7)).asphalt+=g[1]
 const oldTree=tree
 tree=(m,x,z,h,i)=>{
  let emitted=false
  const mark=()=>{emitted=true}
  oldTree({tri:mark,quad:mark,box:mark,beam:mark,module:mark},x,z,h,i)
  if(emitted){
   zone(x,z).trees++
   if(overlapsPaving(x,z,1,0,.17,.17))trees.push([x,z])
  }
 }
 const m=builder()
 for(const [k,tile] of buckets)if(tile.cover.length||tile.lines.length)tileObjects(m,tile,(k%128)*32,(k>>7)*32,true)
 tree=oldTree
 for(const [a,b,name,kind] of geoData.lines){
  const u=b[0]-a[0],v=b[1]-a[1],L=Math.hypot(u,v),n=Math.ceil(L)
  if(L<.01)continue
  const y=Math.atan2(u,-v)
  let prev
  for(let j=0;j<n;j++){
   const x=a[0]+u*(j+.5)/n,z=a[1]+v*(j+.5)/n,Q=zone(x,z)
   const f=[+x.toFixed(2),+z.toFixed(2),name,kind]
   if(kind==='rail'){Q.rails++;continue}
   const h=kind==='motorway'&&typeof bodyHeight==='function'?bodyHeight(x,z,y):height(x,z)
   if(j&&Math.abs(h-prev)>.25){steps.push([...f,+(h-prev).toFixed(3)]);Q.step++}
   prev=h
   if(kind==='paths'){
    Q.walks++
    if(!passable(x,z)||blocked(x,z)){
     bad.push([...f,'foot'])
     const deck=(spec.photo||[]).some(([p,q,r])=>{
      const dx=q[0]-p[0],dz=q[1]-p[1],t=clamp(((x-p[0])*dx+(z-p[1])*dz)/(dx*dx+dz*dz),0,1)
      return Math.hypot(x-p[0]-dx*t,z-p[1]-dz*t)<r
     })
     const lift=spec.lifts.some(([a,b])=>Math.hypot(a-x,b-z)<2.33)
     const house=geoData.homes.find(([p])=>contains(p,x,z))
     let off=null
     for(const d of [.15,-.15,.3,-.3,.5,-.5,.75,-.75,1,-1,1.3,-1.3]){
      const a=x+d*v/L,b=z-d*u/L
      if(passable(a,b)&&!blocked(a,b)){off=d;break}
     }
     foot.push([...f,!inside(x,z)?'edge':house?'building '+house[1]:lift?'lift':deck?'deck':'ground',off])
    }
    continue
   }
   Q.roads++
   if(car.fit({x,s:z,y}))continue
   Q.fail++
   if(unbounded.fit({x,s:z,y}))boundsOnly.push(f)
   else collisions.push(f)
   let alt=0
   for(const d of [.45,-.45,.9,-.9,1.35,-1.35]){
    const a=x+Math.cos(y)*d,b=z+Math.sin(y)*d,k=roadType(a,b)
    if(k>=0&&k<=4&&car.fit({x:a,s:b,y})){alt=d;break}
   }
   bad.push([...f,hitsWall(x,z,Math.cos(y),Math.sin(y))?'wall':'mask',alt])
  }
 }
 const checks=[]
 const clear=(x,z)=>passable(x,z)&&!blocked(x,z)
 for(const [name,a,b,c,d] of [
  ['bridge path',172.62,571.38,181.5,576.2],['school gate',1395.5,1017,1405.6,1020.3],
  ['rack',850,897.33,869,897.65],['station',869.5,882.34,891.5,882.4],
  ['passage',867.35,885,867.35,895.2],['forecourt',995.29,1556.73,1001.28,1548.21]
 ]){
  const n=Math.ceil(Math.hypot(c-a,d-b)*10)
  const hits=[]
  for(let i=0;i<=n;i++){
   const x=a+(c-a)*i/n,z=b+(d-b)*i/n
   if(!clear(x,z))hits.push([+x.toFixed(2),+z.toFixed(2)])
  }
  checks.push([name,n+1,hits.length,hits[0],hits.at(-1)])
 }
 const joins=[]
 for(const [name,a,b,c,d] of [
  ['Rudé armády',172.45,555,174.15,631.92],['jižní napojení',174.15,631.92,177.96,643.83],['Hrdinů',1273.48,874.78,1271.23,892.28],
  ['podjezd',1973.69,1246.63,1958.17,1274.79],
  ['D1 dolní',274,1766,263,1817], ...decks.map((l,i)=>['D1 '+(i+1),l.a-l.c*45,l.b-l.d*45,l.a+l.c*45,l.b+l.d*45])
 ]){
  const n=Math.ceil(Math.hypot(c-a,d-b)*10),dir=Math.atan2(c-a,b-d)
  let last=bodyHeight(a,b,dir),max=0,at=null
  for(let i=1;i<=n;i++){
   const x=a+(c-a)*i/n,z=b+(d-b)*i/n
   const h=bodyHeight(x,z,dir)
   if(Math.abs(h-last)>max){max=Math.abs(h-last);at=[+x.toFixed(1),+z.toFixed(1)]}
   last=h
  }
  joins.push([name,n,+max.toFixed(4),at])
 }
 return {zones,bad,steps,trees,walls,foot,boundsOnly,collisions,checks,joins}
})()`,w)
fs.writeFileSync('Saved/Review/audit'+version+'.json',JSON.stringify(report))
for(const k of ['bad','steps','trees','walls','boundsOnly','collisions'])console.log(k,report[k].length,report[k].slice(0,2))
