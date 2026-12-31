// Test the assembled controller and the polyline shared with rendered rail heads.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const page=fs.readFileSync(process.argv[2]||'Saved/Review/Strancice_V084.html','utf8')
const rail=page.split('const train=await (async function(unit,line){')[1].split(' jump(0);quality(2);begin();')[0]
const line=JSON.parse(rail.slice(rail.lastIndexOf('},[[')+2,rail.lastIndexOf(')')))
const spec=JSON.parse(page.split('const spec=')[1].split(';')[0])
const edges=new Set(spec.railways.flatMap(path=>path.slice(1).map((b,j)=>path[j].slice(0,3)+'/'+b.slice(0,3))))
for(let j=1;j<line.length;j++)assert(edges.has(line[j-1]+'/'+line[j]))
for(const fps of [20,30,60,0]){
 const world=vm.createContext({assert,line,console,fps,clamp:(v,a,b)=>Math.max(a,Math.min(v,b))})
 vm.runInContext(rail.split('// A separate coach')[0]+`
 station()
 let count=0,maxRoll=0,gap=0,stops=0,moving=0,turns=0,n=0,maxAxle=0,acc=0,brake=0
 let westbound=false,eastbound=false
 while(elapsed<465){
  const dt=fps?1/fps:[.016,.031,.047,.097][count%4],prev=speed,last=t,stage=phase
  advance(dt);count++
  if(speed>.01){assert(open===0);moving++}
  if(open>0)assert(speed===0&&phase==='station'&&t===start)
  if(phase==='in'&&stage==='turn')turns++
  if(phase==='station'&&stage==='in')stops++
  acc=Math.max(acc,(speed-prev)/dt);brake=Math.max(brake,(prev-speed)/dt)
  assert(speed>=0&&speed<=17.5)
  if(Math.abs(t-crossing)<41){
   assert(arms>.99&&block(1273,872.4,1))
   if(dir>0)eastbound=true;else westbound=true
  }
  for(let j=0;j<3;j++){
   const p=poses[j]
   maxRoll=Math.max(maxRoll,Math.abs(p[4]))
   if(j===0)continue
   const a=cabinPoint(j,13.2,.2),b=cabinPoint(j-1,-13.2,.2)
   gap=Math.max(gap,Math.hypot(...a.map((v,k)=>v-b[k])))
  }
  if(count%12===0)for(const d of [15.78,34.78,-9.5,9.5,-15.78,-34.78]){
   const p=pose(t+d,1.24)
   for(const r of [-1.31,1.31])maxAxle=Math.max(maxAxle,Math.abs(local(p,r,0)[1]-track(t+d+r)[1]))
  }
 }
 console.log({fps,arcs:arcs.at(-1),count,turns,stops,maxRoll,gap,maxAxle,acc,brake,eastbound,westbound})
 assert(brake<.881&&stops>=2&&turns>=2&&eastbound&&westbound&&maxAxle<.01&&gap<.0001)
 `,world)
}
