// Distances run along the continuous series of railway edges, in metres.
const arcs=[0]
for(let i=1;i<line.length;i++){
 const [a,b]=line[i-1],[c,d]=line[i]
 arcs.push(arcs[i-1]+Math.hypot(a-c,b-d))
}
function interp(t,array){
 let j=1
 while(j<array.length-1&&array[j]<t)j++
 return [j,(t-array[j-1])/(array[j]-array[j-1])]
}
const along=X=>{
 const [j,t]=interp(X,line.map(p=>p[0]))
 return arcs[j-1]+t*(arcs[j]-arcs[j-1])
}
const start=along(950),end=along(1404),crossing=along(1272.6)
const mix=(a,b,t)=>a+(b-a)*t
const ease=t=>t*t*(3-2*t)
const heightsRail=line.map(([a,b])=>{
 const h=earth(a,b)+.159
 return mix(-14.97-.003*(a-910),h,ease(clamp((a-986)/62,0,1)))
})
function track(t){
 const [j,f]=interp(t,arcs),p=line[j-1],q=line[j]
 return [mix(p[0],q[0],f),mix(heightsRail[j-1],heightsRail[j],f),mix(p[1],q[1],f)]
}
function pose(t,r=9.5){
 const a=track(t-r),b=track(t+r)
 const ang=Math.atan2(b[2]-a[2],b[0]-a[0])
 return [(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,ang,(b[1]-a[1])/(2*r)]
}
function local(p,u,v,h=0){
 const c=Math.cos(p[3]),k=Math.sin(p[3])
 return [p[0]+u*c-v*k,p[1]+u*p[4]+h,p[2]+u*k+v*c]
}
const offsets=[26.4,0,-26.4]
// Couple rigid car ends with a flexible bellows. Body, axles and wheels keep
// their independent poses. Blend the gangway floor and the eye in the same frame.
function coupling(j){
 const a=poses[j+1],b=poses[j]
 const p=local(a,13.2,0),q=local(b,-13.2,0)
 const mid=p.map((v,k)=>(v+q[k])*.5)
 const angle=(a[3]+b[3])*.5
 return {pose:[...mid,angle,(a[4]+b[4])*.5],delta:q.map((v,k)=>v-p[k])}
}
function cabinPoint(i,u,v,h=0){
 const p=local(poses[i],u,v,h)
 if(Math.abs(u)<=12.6||i===0&&u>0||i===2&&u<0)return p
 const j=u>0?i-1:i
 const f=ease(clamp((Math.abs(u)-12.6)/.6,0,1))
 const q=local(coupling(j).pose,u-Math.sign(u)*13.2,v,h)
 return p.map((a,k)=>mix(a,q[k],f))
}
let poses,t=start,speed=0,dir=1,phase='station',hold=38,open=1,arms=0,elapsed=0,warning=false
let rider=null
function station(){
 t=start;speed=0;dir=1;phase='station';hold=38;open=1;arms=0;warning=false;rider=null
 poses=offsets.map(q=>pose(t+q))
}
function advance(dt){
 elapsed+=dt
 if(phase==='station'){
  hold-=dt
  open=ease(clamp(hold/2.1,0,1))*ease(clamp((40-hold)/1.8,0,1))
  if(hold<=0){phase='out';open=0;dir=1}
 }else if(phase==='turn'){
  if((hold-=dt)<=0){phase='in';dir=-1}
 }else{
  const left=dir>0?end-t:t-start
  const next=Math.min(17.5,speed+.78*dt,Math.sqrt(Math.max(0,1.76*left)))
  const dx=(speed+next)*dt*.5
  speed=next
  if(dx>=left||left<.006){
   speed=0;t=dir>0?end:start
   phase=dir>0?'turn':'station';hold=dir>0?6:40
  }else t+=dir*dx
 }
 const front=dir*(crossing-t)
 warning=dir>0?t>=crossing-217:t>=crossing-45
 arms=clamp(arms+(warning?1:-1)*dt/4.2,0,1)
 poses=offsets.map(q=>pose(t+q))
}
function block(a,b,r){
 if(arms>.2&&Math.abs(a-1273)<4.4+r&&Math.abs(Math.abs(b-881)-8.6)<.25+r)return true
 return poses.some(p=>{
  const c=Math.cos(p[3]),k=Math.sin(p[3]),u=a-p[0],v=b-p[2]
  return Math.abs(c*u+k*v)<13.21+r&&Math.abs(c*v-k*u)<1.53+r
 })
}
