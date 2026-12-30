// Emit exactly the building faces used by the game. Project coordinates are
// right-handed, Y up. Component nodes retain local, metre-scale geometry.
const fs=require('node:fs'),assert=require('node:assert/strict')
const scene={nodes:[]}
const doc={asset:{version:'2.0',generator:'Strancice Online V084A'},scene:0,
 scenes:[scene],nodes:[],meshes:[],materials:[],buffers:[],bufferViews:[],accessors:[]}
const sites=new Map(),slots=new Map(),blocks=[]
const sub=(a,b)=>a.map((x,i)=>x-b[i])
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const unit=a=>{const n=Math.hypot(...a);assert(n>1e-8);return a.map(x=>x/n)}
function entry(map,key,make){
 if(!map.has(key))map.set(key,make())
 return map.get(key)
}
let size=0,count=0
function accessor(data,n){
 const bin=Buffer.from(new Float32Array(data).buffer)
 const bufferView=doc.bufferViews.push({buffer:0,byteOffset:size,byteLength:bin.length,target:34962})-1
 blocks.push(bin);size+=bin.length
 const min=Array(n).fill(Infinity),max=Array(n).fill(-Infinity)
 for(let i=0;i<data.length;i++){
  const v=bin.readFloatLE(i*4)
  assert(Number.isFinite(v))
  min[i%n]=Math.min(v,min[i%n]);max[i%n]=Math.max(v,max[i%n])
 }
 return doc.accessors.push({bufferView,componentType:5126,count:data.length/n,type:'VEC'+n,min,max})-1
}
global.capture84=(id,component,slot,col,p,origin)=>{
 const site=entry(sites,id,()=>({origin,parts:new Map()}))
 const part=entry(site.parts,component,()=>new Map())
 const name=slot+'-'+col.toString(16).padStart(6,'0')
 const material=entry(slots,name,()=>doc.materials.push({name,extras:{slot},
  pbrMetallicRoughness:{baseColorFactor:[16,8,0].map(d=>(((col>>d)&255)/255)**2.2).concat(1),
   roughnessFactor:slot==='glass'?.21:.75,metallicFactor:slot==='metal'?.6:0}})-1)
 const {P,N,T}=entry(part,material,()=>({P:[],N:[],T:[]}))
 for(let i=2;i<p.length;i++){
  const n=unit(cross(sub(p[i-1],p[0]),sub(p[i],p[0])))
  const u=Math.abs(n[1])>.9999?[1,0,0]:unit(cross([0,1,0],n)),v=unit(cross(n,u))
  for(const point of [p[0],p[i-1],p[i]]){
   const q=sub(point,origin)
   P.push(...q);N.push(...n);T.push(dot(q,u),-dot(q,v))
  }
  count++
 }
}
require('./load.cjs').load('V084A')
assert(sites.size>=13)
for(const [id,{origin,parts}] of sites){
 const children=[]
 scene.nodes.push(doc.nodes.push({name:id,translation:origin,children})-1)
 for(const [name,groups] of parts){
  const primitives=[]
  for(const [material,{P,N,T}] of groups){
   primitives.push({material,attributes:{POSITION:accessor(P,3),NORMAL:accessor(N,3),TEXCOORD_0:accessor(T,2)}})
  }
  const mesh=doc.meshes.push({name:id+'/'+name,primitives})-1
  children.push(doc.nodes.push({name,mesh})-1)
 }
}
doc.buffers.push({byteLength:size})
const json=Buffer.from(JSON.stringify(doc)),pad=Buffer.alloc((4-json.length%4)%4,32)
const word=(...a)=>Buffer.from(new Uint32Array(a).buffer)
const L=json.length+pad.length
const glb=Buffer.concat([word(0x46546c67,2,28+L+size,L,0x4e4f534a),json,pad,word(size,0x004e4942),...blocks])
assert.equal(glb.readUInt32LE(8),glb.length)
fs.writeFileSync('Saved/Review/Architecture084.glb',glb)
console.log({sites:sites.size,components:doc.meshes.length,materials:slots.size,triangles:count,bytes:glb.length})
