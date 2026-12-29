// Validate the full service, braking limits, signal interlock and stopping point
// with regular and irregular display intervals. No rendering, no position cheats.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const page=fs.readFileSync('Saved/Review/Strancice_V081S9.html','utf8')
const rail=page.split('const train=await (async function(unit,line){')[1].split(' jump(0);quality(1);begin();')[0]
const line=JSON.parse(rail.slice(rail.lastIndexOf('},[[')+2,rail.lastIndexOf(')')))
const spec=JSON.parse(page.split('const spec=')[1].split(';')[0])
const edges=new Set(spec.region.lines.filter(row=>row[3]==='rail').map(([a,b])=>a+'/'+b))
for(let i=1;i<line.length;i++){
 const a=line[i-1],b=line[i]
 assert(edges.has(a+'/'+b)||edges.has(b+'/'+a))
}
const dem=new Uint16Array(Uint8Array.from(require('node:zlib').gunzipSync(Buffer.from(spec.region.raw,'base64'))).buffer)
const profile=page.slice(page.indexOf('const groundAt='),page.indexOf('function roadType'))
for(const fps of [20,30,60,0]){
 const world=vm.createContext({assert,dem,line,console,fps,clamp:(v,a,b)=>Math.max(a,Math.min(v,b))})
 vm.runInContext(profile+rail.split('// A separate coach')[0]+`
 station()
 const origin=t
 let count=0,maxRoll=0,gap=0,stops=0,moving=0
 while(elapsed<147){
  const dt=fps?1/fps:[.016,.031,.047,.097][count%4],prev=speed,last=t
  advance(dt);count++
  if(speed>.01){assert(open===0);moving++}
  assert(speed>=0&&speed<=17.5)
  if(Math.abs(t-crossing)<41)assert(arms>.99)
  if(phase==='turn')stops++
  for(let j=0;j<3;j++){
   const p=poses[j]
   maxRoll=Math.max(maxRoll,Math.abs(p[4]))
   if(j===0)continue
   const a=cabinPoint(j,13.2,.2),b=cabinPoint(j-1,-13.2,.2)
   const link=coupling(j-1)
   assert(Math.hypot(...link.delta)<.4)
   const end=local(p,13.2,0)
   assert(link.pose.slice(0,3).every((v,k)=>Math.abs(v-link.delta[k]*.5-end[k])<1e-8))
   gap=Math.max(gap,Math.hypot(...a.map((v,k)=>v-b[k])))
  }
  if(stops&&phase==='station'&&open>.99)break
 }
 assert(stops&&moving&&open>.99&&t===origin&&speed===0&&gap<1e-6)
 console.log(fps||'variable',count,'frames',line.length-1,'edges; distance',(end-start).toFixed(2),'m, max link offset',gap.toFixed(3),'m, max grade',(maxRoll*100).toFixed(2),'%')
 `,world)
}
