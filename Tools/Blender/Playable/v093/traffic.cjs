const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const source=path.resolve(__dirname,'../v086/regress.cjs'),fixture={exports:{}}
vm.runInNewContext(fs.readFileSync(source,'utf8'),{module:fixture,require,__dirname:path.dirname(source),process,Buffer,console})
const {world:w,spec}=fixture.exports.load(process.argv[2]||'V093')
const page=fs.readFileSync('Saved/Review/Strancice_'+(process.argv[2]||'V093')+'.html','utf8')
const extract=(a,b)=>page.slice(page.indexOf(a),page.indexOf(b,page.indexOf(a)))
w.assert=require('node:assert/strict')
vm.runInContext(`
const clear=passable,profile=4,ranges=[50,70,112,154,222],train={inside:false,block:()=>false,stats:()=>({warning:false,phase:'out'})}
let x=345,s=1195,flight=12,deck=null,dirty=false
const $=()=>({getContext:()=>({})})
${extract(' const road=driving(spec.route','let busMesh')}
${extract('const activeCars=()=>','function occupied(')}
for(const r of feeder.slice(9)){
 let fail=0
 for(let j=0;j<r.path.length;j++){
  const p=onRoute(r,j)
  if(roadType(p.x,p.s)<0||!road.fit(p))fail++
 }
 console.log(r.street,r.path.length,fail,'invalid poses')
 assert(!fail)
}
const zebra=crossings85.find(q=>q.id==='namesti-jih')
assert(crossing93({x:zebra.x,s:zebra.z+7,y:0,v:5},[{x:zebra.x+.7,s:zebra.z}]))
assert(!crossing93({x:zebra.x,s:zebra.z+7,y:0,v:5},[{x:zebra.x+10,s:zebra.z}]))
console.log('Crossing yield and release OK')
let min=Infinity,parked=false,backed=false
for(let j=0;j<690;j++){
 localTraffic.length=0;park93(.09,[])
 const p=parking93
 if(!road.fit(p)||roadType(p.x,p.s)<0)throw Error('Parking path outside pavement')
 if(p.parked)parked=true
 if(parked&&p.dir<0&&p.x<328)backed=true
}
console.log('Parked and reversed',parked,backed,parking93.d)
assert(parked&&backed)
for(const i of [6,7]){
 const r=feeder[i],seen=new Set()
 let low=Infinity,high=0
 // Follow the bus from above. Keep the actual fit, stop and priority rules.
 for(let j=0;j<1400;j++){
  x=r.x;s=r.s
  regionalTick(.09)
  low=Math.min(low,r.d);high=Math.max(high,r.d)
  if(r.served!=null&&r.hold>0)seen.add(r.served)
  for(const other of localTraffic)if(other!==r)min=Math.min(min,distanceTo(other,r))
  if(seen.size===r.stations.length)break
 }
 console.log('Bus',i,'range',low,high,'stops',[...seen],'nearest local vehicle',min)
 if(seen.size!==r.stations.length)globalThis.failed=true
}
`,w)
if(w.failed)process.exitCode=1
