const {load}=require('../v082/rides.cjs'),vm=require('node:vm'),fs=require('fs'),assert=require('node:assert/strict')
const page=fs.readFileSync('Saved/Review/Strancice_V083.html','utf8')
const rail=page.split('const train=await (async function(unit,line){')[1].split('// A separate coach')[0]
const {world:w,spec}=load('V083core')
const doors=JSON.parse(fs.readFileSync(__dirname+'/../v081/city/unit471.json','utf8')).doors
Object.assign(w,{assert,doors,line:spec.rail83.line})
const result=vm.runInContext(`(()=>{
${rail}
station()
const gaps=[],runs=[],measurements=[]
for(let j=1;j<line.length;j++)assert(geoData.lines.some(([a,b,n,k])=>k==='rail'&&((a+''===line[j-1]+''&&b+''===line[j]+'')||(b+''===line[j-1]+''&&a+''===line[j]+''))))
for(const i of [1,2]){
 const xs=spec.rail83.platform[i].map(p=>p[0])
 const [a,b]=platformBounds(i,930)
 measurements.push({i,lo:Math.min(...xs),hi:Math.max(...xs),width:b-a})
}
let clearance=Infinity
for(let i=0;i<3;i++){
 const p=poses[i]
 for(let j=-132;j<=132;j++){
  const [x,y,z]=local(p,j/10,-1.41,.55)
  clearance=Math.min(clearance,z-platformBounds(1,x)[1])
  for(const off of [0,.5,1,1.5,2,2.5,2.82])assert(!blocked(x,z+off),'prop at '+x+','+z)
 }
 for(const u of doors[i]){
  const [x,h,z]=local(p,u,-1.425,.55)
  const gap=z-platformBounds(1,x)[1],dy=h-platformY(x)
  assert(onPlatform(x,z-1.6))
  gaps.push({i,u,x,z,gap,dy})
 }
}
for(const fps of [20,30,60,0]){
 station();elapsed=0
 let count=0,maxGrade=0,joint=0,stops=0,turns=0,last='station',warnings=0,was=false
 while(elapsed<460){
  const dt=fps?1/fps:[.016,.031,.047,.097][count%4]
  advance(dt);count++
  if(speed>.01)assert(open===0)
  assert(speed>=0&&speed<=21)
  if(Math.abs(t-crossing)<41)assert(arms>.99)
  if(warning&&!was)warnings++
  was=warning
  for(let j=0;j<3;j++){
   const p=poses[j]
   maxGrade=Math.max(maxGrade,Math.abs(p[4]))
   if(j===0)continue
   const a=cabinPoint(j,13.2,.2),b=cabinPoint(j-1,-13.2,.2)
   joint=Math.max(joint,Math.hypot(...coupling(j-1).delta))
   assert(Math.hypot(...a.map((v,k)=>v-b[k]))<1e-6)
  }
  if(phase!==last&&phase==='turn')turns++
  if(phase!==last&&phase==='station'){assert(t===start&&speed===0);stops++}
  last=phase
  if(stops===2&&open>.99)break
 }
 assert(stops===2&&turns===2&&warnings===2)
 runs.push({fps,count,elapsed,maxGrade,joint,turns,stops,warnings})
}
return {measurements,clearance,gaps,runs,west:start-west,east:end-start}
})()`,w)
console.log(JSON.stringify(result))
fs.writeFileSync('Saved/Review/platform83.json',JSON.stringify(result,null,2))
assert(result.clearance>.01&&result.gaps.every(p=>Math.abs(p.dy)<.02&&p.gap>.02&&p.gap<.24))
