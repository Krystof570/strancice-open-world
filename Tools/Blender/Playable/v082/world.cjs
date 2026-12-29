// Test the actual generated game functions, and export collider polygons for
// an independent polygon intersection check in verify.py.
const {load}=require('./rides.cjs'),vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict')
const {world:w,spec}=load('V082')
const run=s=>vm.runInContext(s,w)
const fences=run('[...buckets.values()].flatMap(t=>t.props)')
fs.writeFileSync('Saved/Review/fences082.json',JSON.stringify(fences))
console.log('Padded fence colliders',fences.length)
assert(fences.length>100)
const stats=run(`(()=>{
 let doors=0,short=0,miss=[],water=[],triangles=0
 const m={tri:(a,b,c,color,k)=>{if(k===3)water.push(a[1],b[1],c[1]);triangles++},quad:noop,box:noop}
 for(const [key,tile] of buckets){
  if(tile.water.some(r=>contains(r,1361,829)))terrainTile(m,tile,(key%128)*32,(key>>7)*32)
  for(const entry of tile.homes){
   const [p,id]=entry
   let door=false
   house({...m,box:(x,y,z,w,h,d)=>{if((w===1.09&&h===2.24)||(w===1.13&&h===2.43))door=true}},entry,true)
   if(door)doors++
   else miss.push(id)
   if(Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1])<2.1)short++
  }
 }
 return {doors,short,miss,waterVertices:water.length,waterY:[...new Set(water)],triangles}
})()`)
console.log(stats)
assert.equal(stats.doors,1175)
assert.equal(stats.short,145)
assert.equal(stats.waterY.length,1)
assert(stats.waterVertices>0&&!w.passable(1361,829))
for(const [x,z,z1] of [[719.9,735.38,734],[859.2,1215.74,1216]]){
 const profile=Array.from({length:81},(_,i)=>w.height(x,z1+(i-40)*.05))
 const change=Math.max(...profile.slice(1).map((a,i)=>Math.abs(a-profile[i])))
 console.log('Edge',x,z,w.height(x,z),'m, max delta in 5 cm',change)
 assert(change<.19)
}
for(const [x,z] of [[1267.94,872.4],[1275.84,889.6]]){
 assert(w.blocked(x,z))
 assert(!w.overlapsPaving(x,z,1,0,.37,.38))
}
for(const [id,p] of spec.annex){
 const [a,b,c,d]=w.bounds(p)
 assert(!w.passable((a+c)/2,(b+d)/2),id)
}
for(const [x,z] of [[927.57,867.94],[901.28,867.52],[875.04,867.1]])assert(w.blocked(x,z))
for(const [a,b,c,d] of [[848.6,896.72,866.1,897.01],[619.1,596,622.11,599],[622.11,599,627.53,604],[627.53,604,631.52,608],[1269.57,874.4,1269.65,878.55],[1269.65,878.55,1267.41,891.7]]){
 let bad=[],max=0,prev,types={}
 for(let i=0;i<=120;i++){
  const x=a+(c-a)*i/120,z=b+(d-b)*i/120,y=w.height(x,z)
  types[w.roadType(x,z)]=(types[w.roadType(x,z)]||0)+1; if(!w.passable(x,z)||w.blocked(x,z))bad.push([x,z])
  if(i)max=Math.max(max,Math.abs(y-prev))
  prev=y
 }
 console.log('Footpath',a,b,bad.length,bad[0],max,types)
 assert.equal(bad.length,0)
 assert(Object.keys(types).every(k=>k==='5'||k==='7'))
 assert(max<.3)
}
const bridge=[]
for(let j=0;j<=650;j++){
 const z=564+j*.11,x=172.62+(z-571.38)*1.14/54.93
 for(const u of [0,-3.85]){
  assert(w.passable(x+u,z)&&!w.blocked(x+u,z))
  if(572<z&&z<625)assert.equal(w.roadType(x+u,z),u?5:0)
 }
 bridge.push(w.height(x,z))
}
const grade=Math.max(...bridge.slice(1).map((y,i)=>Math.abs(y-bridge[i])/.11))
assert(grade<.08)
console.log('Bridge maximum longitudinal grade',grade,'vertical separation at track',w.deckLift(173.36,606.75))
