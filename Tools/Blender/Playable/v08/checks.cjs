const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const page=fs.readFileSync(process.argv[2]||'Saved/Review/Strancice_V08.html','utf8')
const spec=JSON.parse(page.split('const spec=')[1].split(';')[0])
const bytes=require('node:zlib').gunzipSync(Buffer.from(page.split('const grid=await unzip("')[1].split('"')[0],'base64'))
const dem=new Uint16Array(Uint8Array.from(require('node:zlib').gunzipSync(Buffer.from(spec.region.raw,'base64'))).buffer)
const sections=spec.paving&&new Uint16Array(Uint8Array.from(require('node:zlib').gunzipSync(Buffer.from(spec.paving.raw,'base64'))).buffer)
const world=vm.createContext({grid:Uint8Array.from(bytes).buffer,spec,console,dem,sections})
function part(a,b){const i=page.indexOf(a),j=page.indexOf(b,i);assert(i>=0&&j>i,a);return page.slice(i,j)}
const run=s=>vm.runInContext(s,world)
run(`let x,s,yaw=0,pitch=0,flight=0,dirty=false,drivingNow=false
const clamp=(x,l,h)=>Math.max(l,Math.min(x,h)),car={x:-10,s:-10,y:0}
const activeCars=()=>[],reset=()=>{},message=()=>{},$=()=>({})
`+part('const W=853','function program(')+part('const clear=passable','function jump(')+
 part('const lifts=spec.lifts','function renderLifts()')+
 'function set([a,b,h]){x=a;s=b;deck=h}function state(){return [x,s,deck,height(x,s)]}')
let count=0
function follow(a,b){
 const n=Math.ceil(Math.hypot(a[0]-b[0],a[1]-b[1])/.07)
 for(let i=1;i<=n;i++){
  const [x,s,z]=a.map((v,k)=>v+(b[k]-v)*i/n)
  assert(world.step(x,world.state()[1])&&world.step(x,s),JSON.stringify({a,b,i,at:world.state()}))
  const [,,deck,h]=world.state()
  assert(Math.abs((deck??h)-z)<.33)
  assert(world.safe(x,s,deck));count++
 }
}
for(const k of new Set(spec.photo.map(p=>p[3]))){
 if(k==='lift')continue
 const path=spec.photo.filter(p=>p[3]===k)
 const end=path.at(-1)[1]
 world.set(path[0][0])
 for(const [a,b] of path)follow(a,b)
 if(k!=='196689676'){
   const a=path.at(-1)[0],len=Math.hypot(end[0]-a[0],end[1]-a[1])
   const off=[end[0]+(end[0]-a[0])/len,end[1]+(end[1]-a[1])/len,end[2]]
   follow(end,off);assert.equal(world.state()[2],null);follow(off,end)
 }
 for(const [a,b] of path.reverse())follow(b,a)
}
for(const [i,[,,, ,a,b,c,d]] of spec.lifts.entries()){
 world.set([c,d,null])
 for(const up of [true,false]){
  assert.equal(world.approach().i,i)
  world.requestLift()
  assert(run('ride!==null'))
  for(let j=0;j<90;j++)world.animateLift(.05)
  assert(run('deck < -7.55 && deck > ride.l.h && ride.l.open===0'))
  for(let j=0;j<90;j++)world.animateLift(.05)
  assert(run('ride===null'))
  const [x,s,z]=world.state()
  assert(world.safe(x,s,z));assert.equal(z,up?-7.55:null)
  assert(Math.hypot(x-(up?a:c),s-(up?b:d))<.01)
 }
}
console.log('PASS',count,'walk steps, four stairs, 8 lift trips')
for(let y=1;y<2016;y+=8)for(let x=1;x<2016;x+=8){
 const h=world.height(x,y)
 assert(Number.isFinite(h)&&h>-45&&h<46)
}
assert(!world.passable(1415,1020),'kindergarten footprint')
assert(!world.passable(-1,500))
assert(world.passable(1396,1017))
run('const places=[];'+part('const extraStops=','places.forEach(([name,a,b],i)=>{'))
assert(run('places.every(p=>clear(p[1],p[2]))'))
for(const [k,pair] of Object.entries(spec.chunks)){
 for(const [i,s] of pair.entries()){
  const [offset,width,count,groups]=spec.batches[k][i]
  const data=require('node:zlib').gunzipSync(Buffer.from(s,'base64'))
  assert.equal(offset+width*count,data.length)
  let first=0
  for(const [x,y,z,r,base,n] of groups){
   assert.equal(first,base)
   assert.equal(n%3,0)
   for(let j=base;j<base+n;j++){
    const v=data.readUIntLE(offset+width*j,width)*10
    assert(v+10<=offset)
    const a=data.readUInt16LE(v)/128+600,b=data.readUInt16LE(v+4)/128+spec.bias,h=data.readUInt16LE(v+2)/512-45
    assert((a-x)**2+(h-y)**2+(b-z)**2<=r*r)
   }
   first+=n
  }
  assert.equal(first,count)
 }
}
console.log('PASS indices and culling bounds for both detail levels')
console.log('PASS terrain, map boundaries, outside locations',run('places.map(p=>[p[0],Math.round(p[1]),Math.round(p[2])])'))
