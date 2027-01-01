// Test the assembled collision functions, lift logic and procedural LODs.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const source=path.resolve(__dirname,'../v086/regress.cjs'),fixture={exports:{}}
vm.runInNewContext(fs.readFileSync(source,'utf8'),{module:fixture,require,__dirname:path.dirname(source),process,Buffer,console})
const version=process.argv[2]||'V092'
const {world:w,spec}=fixture.exports.load(version)
const page=fs.readFileSync('Saved/Review/Strancice_'+version+'.html','utf8')
const select=(a,b)=>page.slice(page.indexOf(a),page.indexOf(b,page.indexOf(a)))
w.assert=require('node:assert/strict')
w.paths=JSON.parse(fs.readFileSync(path.join(__dirname,'detours.json')))
vm.runInContext(`
for(const [id,path] of Object.entries(paths)){
 let steps=0,bad=0,grade=0,last,types=new Set()
 for(let i=1;i<path.length;i++){
  const [a,b]=path[i-1],[u,v]=path[i],n=Math.ceil(Math.hypot(u-a,v-b)/.125)
  for(let j=0;j<=n;j++){
   const x=a+(u-a)*j/n,z=b+(v-b)*j/n,h=height(x,z)
   for(const [dx,dz] of [[0,0],[.21,0],[-.21,0],[0,.21],[0,-.21]]){
    if(!passable(x+dx,z+dz)||blocked(x+dx,z+dz)){
     if(!bad)console.log(id,'blocked at',x+dx,z+dz)
     bad++
    }
    steps++
   }
   if(last!==undefined)grade=Math.max(grade,Math.abs(h-last))
   types.add(roadType(x,z));last=h
  }
 }
 console.log(id,steps,'tests, failed',bad,'max step',grade.toFixed(3),'categories',[...types])
 if(bad||grade>.19)globalThis.fails=true
}
{
 let deck=null,x,s,yaw=0,pitch,dirty,drivingNow=false,flight=0
 const train={inside:false},reset=()=>{},message=()=>{}
 ${select('const lifts=spec.lifts','function renderLifts()')}
 for(const l of lifts){
  x=l.lowX;s=l.lowS
  assert(passable(x,s)&&!blocked(x,s))
  for(let i=0;i<2;i++){
   requestLift();assert(ride?.l===l)
   for(let j=0;j<800&&ride;j++)animateLift(1/50)
   assert(!ride);assert.equal(deck,i?null:-7.55)
   assert(Math.hypot(x-(i?l.lowX:l.topX),s-(i?l.lowS:l.topS))<.001)
  }
  console.log('Lift',l.a,l.b,'both directions OK')
 }
}
if(spec.fronts92){
 const ids=new Set(),counts=[0,0],kinds=new Set()
 for(const tile of buckets.values())for(const h of tile.homes){
  if(!spec.fronts92[h[1]])continue
  assert(!ids.has(h[1]));ids.add(h[1])
  for(const near of [false,true]){
   const check=(...args)=>{
    assert(args.flat().every(Number.isFinite),h[1])
    counts[+near]++
   }
   const mesh={tri:check,quad:check,box(...args){
    check(...args);assert(args.slice(3,6).every(a=>a>0),h[1]);kinds.add(args[8])
   }}
   house(mesh,h,near)
  }
 }
 assert.equal(ids.size,Object.keys(spec.fronts92).length)
 console.log('Individual buildings',ids.size,'far / near primitives',counts,'box materials',[...kinds])
 console.log('Additional paving',spec.aprons92)
}
`,w)
if(w.fails)process.exitCode=1
