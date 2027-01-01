const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const motion=fs.readFileSync(require('node:path').join(__dirname,'motion.js'),'utf8')
vm.runInNewContext(motion+`
function scenario(pattern,grip=.97,grade=0,wet=false){
 const model=makeDrive(c=>Math.abs(c.s)<13,()=>false,()=>grade,()=>grip,()=>wet)
 const c={x:0,s:0,y:Math.PI*.5,v:0,turn:0}
 function turn(seconds,a,b,brake){
  let at=0,i=0
  while(at<seconds-1e-10){
   const dt=Math.min(pattern[i++%pattern.length],seconds-at)
   model.update(c,a,b,brake,dt);at+=dt
  }
 }
 turn(3,1,0,false);const speed=c.v,start=c.x
 turn(3,0,0,true);const stop=c.x-start
 assert(c.v===0)
 turn(2,-1,0,false)
 return {speed,stop,x:c.x,v:c.v}
}
const result=[30,60,144,0].map(fps=>scenario(fps?[1/fps]:[.028,.009,.071,.019,.062]))
const a=result[0]
for(const b of result)for(const key of Object.keys(a))assert(Math.abs(a[key]-b[key])<.0005,{a,b})
assert(a.speed>8&&a.stop>1&&a.stop<17&&a.v< -1.7)
const wet=scenario([1/60],.97,0,true),hill=scenario([1/60],.97,.095)
assert(wet.stop>a.stop&&hill.speed<a.speed)
const blocked=makeDrive(c=>c.x<4,()=>false,()=>0,()=>1,()=>false)
const car={x:0,y:Math.PI/2,s:0,v:0,turn:0}
for(let i=0;i<240;i++)blocked.update(car,1,0,false,1/60)
assert(car.x<4&&car.v<.4)
const move = (dts) => {
 let v=0,x=0
 for(const dt of dts){const [next,dx]=movementAxis(v,2.55,dt,.095);v=next;x+=dx}
 return x
}
const at30=move(Array(90).fill(1/30)),at144=move(Array(432).fill(1/144))
assert(Math.abs(at30-at144)<1e-8)
console.log({stable:result,wet,hill,wall:car.x,walkDelta:Math.abs(at30-at144)})
console.log('PASS physics, mobile input integration, wet grip, uphill, braking, reverse and solid boundary')
`,{console,assert,Math})
