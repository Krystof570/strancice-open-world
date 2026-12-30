// Offline deterministic steering runs through the actual physics in both HTML files.
// A car must advance from rest under throttle. No position overrides during a drive.
const fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib')
const routes=[
 ['Rudé armády',173,555,175,644],['Revoluční',901,966,926,934],
 ['Průmyslová',573,542,633,605],['Úzká',676,475,705,565],
 ['Rudé armády',703,895,749,956],['Partyzánská',1068,1061,1175,1057],
 ['Revoluční',779,981,854,1014],['Revoluční',1295,1018,1379,1062],
 ['Ke Školce',1400,1005,1386,1049],['Na Vráž',1090,1255,1156,1363],
 ['Hrdinů',1150,854,1249,851],['8. května',1148,826,1232,813],['K Pískovně',1040,1591,1125,1639],
 ['U Parku',965,582,953,669],['Spojovací',845,579,965,579],['Sokolská',788,957,837,911],
 ['Březová',1090,1248,1168,1207],['Pivovarská',716,1098,777,1138],
 ['Pražská',918,586,916,724],['V Březince',1227,1065,1315,1115],
 ['Hrdinů',1273,876,1272,891],['Družstevní',1239,1121,1258,1185]
]
function load(version){
 const page=fs.readFileSync('Saved/Review/Strancice_'+version+'.html','utf8')
 const spec=JSON.parse(page.split('const spec=')[1].split(';')[0])
 const unzip=b=>Uint8Array.from(zlib.gunzipSync(Buffer.from(b,'base64'))).buffer
 const grid=unzip(page.split('const grid=await unzip("')[1].split('"')[0])
 const dem=new Uint16Array(unzip(spec.region.raw)),sections=spec.paving&&new Uint16Array(unzip(spec.paving.raw))
 const world=vm.createContext({grid,spec,dem,sections,console,Math})
 const segment=(a,b)=>{const i=page.indexOf(a);if(i<0)throw Error(a);return page.slice(i,page.indexOf(b,i))}
 vm.runInContext('const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));'+segment('const W=853','function program(')+segment('function driving(','if(typeof module'),world)
 if(spec.paving)vm.runInContext(`
 const lamps84=[],noop=()=>{},document={createElement:()=>({getContext:()=>({fillText:noop,getImageData:()=>({data:[]})})})}
 const builder=()=>({module:noop,box:noop,tri:noop,quad:noop,beam:noop,upload:noop})
 for(const tile of buckets.values())verges(builder(),tile,true)
 `+segment('const districts=[]','const lifts=spec.lifts')+
 segment('// Local details in the original metric frame.',version!=='V082'?'const train=await':' jump(0);quality(1);begin();'),world)
 return {world,spec}
}
function path(lines,[name,x,z,X,Z]){
 const edges=lines.filter(e=>e[2]===name)
 if(!x){
  const line=edges.sort((a,b)=>len(...b)-len(...a))[0]
  return line.slice(0,2)
 }
 const pts=edges.flatMap(e=>e.slice(0,2))
 const pick=(a,b)=>pts.reduce((p,q)=>len([a,b],p)<len([a,b],q)?p:q)
 const first=pick(x,z),last=pick(X,Z)
 let queue=[[first]],seen=new Set()
 while(queue.length){
  const trail=queue.shift(),p=trail.at(-1)
  if(seen.has(p+''))continue
  if(len(p,last)<.01)return trail
  seen.add(p+'')
  for(const [a,b] of edges){
   if(len(a,p)<.01)queue.push([...trail,b])
   if(len(b,p)<.01)queue.push([...trail,a])
  }
 }
 throw Error(name+' disconnected')
}
function len(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1])}
function drive({world:w,spec},args){
 const line=path(spec.region.lines,args),track=[]
 let total=0
 for(let j=1;j<line.length;j++){
  const p=line[j-1],q=line[j],d=len(p,q)
  for(let i=0;i<Math.ceil(d);i++)track.push(p.map((v,k)=>v+(q[k]-v)*i/Math.ceil(d)))
  total+=d
 }
 track.push(line.at(-1))
 const road=w.driving(track,w.passable,w.height,w.hitsWall),car=road.spawn()
 car.y=Math.atan2(track[1][0]-car.x,car.s-track[1][1])
 const heights=[],slopes=[],lateral=[]
 let dist=0,next=0,status='OK',stopped=0
 const start=w.height(car.x,car.s)
 for(let i=0;i<2400&&car.i<track.length-4;i++){
  const x=car.x,z=car.s
  if(dist>=next){
   heights.push(w.height(x,z));slopes.push(road.slope(car));next+=.5
   const u=Math.cos(car.y),v=Math.sin(car.y)
   lateral.push(Math.abs(w.height(x+u,z+v)-w.height(x-u,z-v))/2)
  }
  road.follow(car,6,1/30,()=>false)
  dist+=Math.hypot(car.x-x,car.s-z)
  stopped=car.v===0?stopped+1:0
  if(stopped>=3){status='stop '+car.x.toFixed(1)+','+car.s.toFixed(1);break}
 }
 if(car.i<track.length-4&&status==='OK')status='limit'
 const changes=slopes.slice(1).map((v,i)=>Math.abs(v-slopes[i])*100)
 const rms=Math.sqrt(changes.reduce((a,b)=>a+b*b,0)/Math.max(1,changes.length))
 return {street:args[0],start:track[0],end:track.at(-1),metres:+dist.toFixed(1),rise:+(w.height(car.x,car.s)-start).toFixed(2),rms:+rms.toFixed(3),
  max:+Math.max(0,...changes).toFixed(3),cross:+(100*Math.max(...lateral)).toFixed(2),status}
}
module.exports={load}
if(require.main===module){
const old=load(process.argv[3]||'V083'),now=load(process.argv[4]||'V084')
const result=routes.map(args=>[drive(old,args),drive(now,args)])
for(const [a,b] of result)console.log(a.street,b.metres,a.rms,b.rms,b.cross,a.status,b.status)
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2))
if(result.some(([a,b])=>b.status!=='OK'||!b.metres))process.exitCode=1
}
