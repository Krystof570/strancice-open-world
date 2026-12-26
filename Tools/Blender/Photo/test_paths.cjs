// Exercise the exact movement code and collision grid shipped in the offline HTML.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync('Saved/Review/Strancice_V076_prochazka.html','utf8')
const spec=JSON.parse(html.split('const spec=')[1].split(';')[0])
const bytes=require('node:zlib').gunzipSync(Buffer.from(html.split("unzip('")[2].split("'")[0],'base64'))
const world=vm.createContext({grid:Uint8Array.from(bytes).buffer,spec,geo:{byteLength:spec.triangles*30}})
function excerpt(a,b){return html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)))}
vm.runInContext('let x,s,flight=0;const clamp=(x,l,h)=>Math.max(l,Math.min(x,h));'+
    excerpt('const W=853','function program(')+excerpt('const clear=(a,b)','function jump(')+
    'function reset([a,b,h]){x=a;s=b;deck=h}function state(){return [x,s,deck,height(x,s)]}',world)
let count=0
function follow(a,b){
  const n=Math.ceil(Math.hypot(a[0]-b[0],a[1]-b[1])/.07)
  for(let i=1;i<=n;i++){
    const [x,s,z]=a.map((v,k)=>v+(b[k]-v)*i/n)
    assert(world.step(x,world.state()[1]) && world.step(x,s),JSON.stringify({a,b,i,at:world.state()}))
    const [,,deck,h]=world.state()
    assert(Math.abs((deck??h)-z)<.33,JSON.stringify({x,s,z,deck,h}))
    assert(world.safe(x,s,deck))
    count++
  }
}
for(const k of new Set(spec.photo.map(p=>p[3]))){
  const path=spec.photo.filter(p=>p[3]===k)
  if(k==='lift')continue
  const start=path[0][0],end=path.at(-1)[1]
  world.reset(start)
  for(const [a,b] of path)follow(a,b)
  if(k!=='196689676'){
    const a=path.at(-1)[0],len=Math.hypot(end[0]-a[0],end[1]-a[1])
    const off=[end[0]+(end[0]-a[0])/len,end[1]+(end[1]-a[1])/len,end[2]]
    follow(end,off)
    assert.equal(world.state()[2],null)
    follow(off,end)
  }
  for(const [a,b] of path.reverse())follow(b,a)
  assert.equal(world.state()[2],start[2])
}
world.reset([906.5,881.05,-7.55])
assert(!world.step(912,888))
assert(!world.safe(906.5,881.05,20))
console.log('PASS',count,'paired steps, both directions, deck edge and invalid height')
