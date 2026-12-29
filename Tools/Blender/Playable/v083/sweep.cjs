// Inspect the actual runtime geometry builders for every occupied tile.
const {load}=require('./rides.cjs'),vm=require('node:vm'),assert=require('node:assert/strict')
const {world}=load('V083')
vm.runInContext(`
let faces=0,total=0,heads=0,gaugeError=0,sleepers=0,ties=0,bad=0,ballast=0,wire=0,err=[],low=0,worst=[0],clashes=new Map()
const check=p=>{if(!p.every(Number.isFinite))bad++}
const m={
 tri(a,b,c,col,k){
  faces++
  check(a);check(b);check(c)
  if(k!==22&&k!==25&&k!==23&&k!==27&&k!==26)return
  const x=(a[0]+b[0]+c[0])/3,z=(a[2]+b[2]+c[2])/3,h=(a[1]+b[1]+c[1])/3
  if(x>151&&x<196&&z>554&&z<644)return
  if(k===22&&col!==0xe3e1d5){
   const delta=h-roadBase(x,z)-roadTop
   err.push(Math.abs(delta));if(Math.abs(delta)>worst[0])worst=[Math.abs(delta),x,z]
   if(!core(x,z)&&earth(x,z,1009)>h+.002){low++;const q=tileId(x,z);clashes.set(q,(clashes.get(q)||0)+1)}
  }
 },
 module(x,y,z,w,h,d,c){
  check([x,y,z,w,h,d])
  if(w===2.62)sleepers++
 },
 quad(a,b,c,d,col,k){
  check(a);check(b);check(c);check(d)
  if(k===29)ballast++
  if(col===0x373a38)wire++
  if(col===0xc0c0ba){
   if(heads%2===0)lastHead=d
   else gaugeError=Math.max(gaugeError,Math.abs(Math.hypot(a[0]-lastHead[0],a[2]-lastHead[2])-1.435))
   heads++
  }
 },box(...args){check(args)}
}
let lastHead
for(const [id,t] of buckets){
 drawWays(m,t,true)
 total+=t.rails?.length||0
}
console.log({total,heads,gaugeError,sleepers,ballast,wire,bad})
if(bad||gaugeError>1e-6||heads!==total*2)throw Error('Rail builder')
for(const k of Object.keys(layers)){
 pave(m,k%128*32,(k>>7)*32)
}
err.sort((a,b)=>a-b)
console.log({tiles:Object.keys(layers).length,faces,bad,asphalt:err.length,low,median:err[err.length>>1],p99:err[Math.floor(err.length*.99)],max:err.at(-1)})
console.log(worst,[...clashes].sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,n])=>[k%128*32,(k>>7)*32,n]));if(bad)throw Error("Paving")
`,world)
