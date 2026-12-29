// Run actual walk / full car collision code at <= 1 m spacing in both builds.
const {load}=require('../v082/rides.cjs'),vm=require('node:vm'),fs=require('node:fs')
const version=process.argv[2]||'V083core'
const {world:w,spec}=load(version)
const report=vm.runInContext(`(()=>{
 const zones=Array.from({length:64},()=>({roads:0,walks:0,rails:0,houses:0,trees:0,fences:0,asphalt:0,fail:0,step:0}))
 const zone=(a,b)=>zones[clamp(a/252|0,0,7)+8*clamp(b/252|0,0,7)]
 const car=driving(spec.route,passable,height,hitsWall),bad=[],steps=[],trees=[],walls=[]
 const props=[...buckets.values()].flatMap(t=>t.props)
 for(const [a,b,u,v,w,d] of [...fixedWalls,...props]){
  zone(a,b).fences++
  if(overlapsPaving(a,b,u,v,w,d))walls.push([a,b,u,v,w,d,roadType(a,b)])
 }
 for(const [p] of geoData.homes)zone(...p[0]).houses++
 for(const [k,g] of Object.entries(layers))zone(32*(k%128),32*(k>>7)).asphalt+=g[1]
 const oldTree=tree
 tree=(m,x,z,h,i)=>{zone(x,z).trees++;if(overlapsPaving(x,z,1,0,.17,.17))trees.push([x,z])}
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
    if(!passable(x,z)||blocked(x,z))bad.push([...f,'foot'])
    continue
   }
   Q.roads++
   if(car.fit({x,s:z,y}))continue
   Q.fail++
   let alt=0
   for(const d of [.45,-.45,.9,-.9,1.35,-1.35]){
    const a=x+Math.cos(y)*d,b=z+Math.sin(y)*d,k=roadType(a,b)
    if(k>=0&&k<=4&&car.fit({x:a,s:b,y})){alt=d;break}
   }
   bad.push([...f,hitsWall(x,z,Math.cos(y),Math.sin(y))?'wall':'mask',alt])
  }
 }
 return {zones,bad,steps,trees,walls}
})()`,w)
fs.writeFileSync('Saved/Review/audit'+version+'.json',JSON.stringify(report))
for(const k of ['bad','steps','trees','walls'])console.log(k,report[k].length,report[k].slice(0,2))
