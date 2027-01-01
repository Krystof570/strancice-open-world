const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const page=fs.readFileSync(process.argv[2]||'Saved/Review/Strancice_V093.html','utf8')
const rail=page.split('const train=await (async function(unit,line){')[1].split(' jump(0);quality(2);begin();')[0]
const line=JSON.parse(rail.slice(rail.lastIndexOf('},[[')+2,rail.lastIndexOf(')')))
const unit=JSON.parse(rail.slice(rail.lastIndexOf('})({"doors"')+3,rail.lastIndexOf('},[[')+1))
const raw=require('node:zlib').gunzipSync(Buffer.from(unit.raw,'base64'))
const [start,count]=unit.ranges.body0,shoes=[]
for(let j=start;j<start+count;j++){
 const [x,y,z]=[0,2,4].map(i=>raw.readInt16LE(10*j+i)/2000)
 if(y>5.81)shoes.push([x,y,z])
}
assert(shoes.length===72&&page.includes('bar(0,5.817,.027,.02,0x373a38)'))
assert(page.includes('q.y+=wireDisplacement*smoothstep(4.938,5.678,q.y)'))
vm.runInNewContext(rail.split('// A separate coach')[0]+`
let before=0,after=0,side=0,count=0,residual=0
for(let d=west;d<=end;d+=.25){
 const p=pose(d+offsets[0])
 const [dy,z,station]=contact93(d,p)
 const a=local(p,-9.805,z,5.817),b=track(station)
 before=Math.max(before,Math.abs(a[1]-b[1]-5.797))
 after=Math.max(after,Math.abs(a[1]+dy-b[1]-5.797))
 residual=Math.max(residual,Math.hypot(a[0]-b[0],a[2]-b[2]))
 side=Math.max(side,Math.abs(z));count++
}
console.log({count,before,after,side,residual})
assert(after<1e-5&&side<.60&&residual<.002)
`,{console,line,assert,clamp:(v,a,b)=>Math.max(a,Math.min(v,b))})
const platform=page.slice(page.indexOf('const platformY='),page.indexOf('function onPlatform'))
vm.runInNewContext(platform+rail.split('// A separate coach')[0]+`
let trials=0,maxStep=0
for(const cutoff of [0,5,8,11,16,30,34,36,37.5]){
 station()
 let prev=riders93(),peak=0
 for(let j=0;j<2400&&phase==='station';j++){
  if(j===cutoff*60&&cutoff>4)callDeparture93()
  advance(1/60)
  const people=riders93()
  assert.equal(people.length,2)
  people.forEach((q,i)=>{
   const p=prev[i]
   assert([q.x,q.s,q.y,q.h].every(Number.isFinite))
   if(q.v<-.2&&open<.99)throw Error('passenger in closed door')
   maxStep=Math.max(maxStep,Math.hypot(p.x-q.x,p.s-q.s,p.h-q.h))
   peak=Math.max(peak,-q.v)
   trials++
  })
  prev=people
 }
 if(!cutoff)assert(peak>3.2)
 assert(phase==='out'&&prev.every(p=>p.v>.78))
}
console.log('Door exchange and early departures',trials,'samples, max 3D step',maxStep)
`,{console,line,unit,assert,clamp:(v,a,b)=>Math.max(a,Math.min(v,b))})
