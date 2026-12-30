// Distances run along the continuous series of railway edges, in metres.
const arcs=[0]
for(let i=1;i<line.length;i++){
 const [a,b]=line[i-1],[c,d]=line[i]
 arcs.push(arcs[i-1]+Math.hypot(a-c,b-d))
}
function interp(t,array){
 let j=1
 let hi=array.length-1
 while(j<hi){const m=(j+hi)>>1;if(array[m]<t)j=m+1;else hi=m}
 return [j,(t-array[j-1])/(array[j]-array[j-1])]
}
const along=X=>{
 const [j,t]=interp(X,line.map(p=>p[0]))
 return arcs[j-1]+t*(arcs[j]-arcs[j-1])
}
const start=along(958),west=44,end=arcs.at(-1)-44,crossing=along(1272.6)
const mix=(a,b,t)=>a+(b-a)*t
const ease=t=>t*t*(3-2*t)
const heightsRail=line.map(p=>p[2])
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
  if(hold<=0){phase='out';open=0}
 }else if(phase==='turn'){
  if((hold-=dt)<=0){phase='in';dir*=-1}
 }else{
  const target=phase==='in'?start:dir>0?end:west
  const left=Math.abs(target-t)
  const margin=.44*dt
  const safe=Math.sqrt(Math.max(0,margin*margin+1.76*left-2*margin*speed))-margin
  const next=Math.min(17.5,speed+.78*dt,Math.max(0,safe))
  const dx=(speed+next)*dt*.5
  speed=next
  if(dx>=left||next===0&&left<.006){
   speed=0;t=target
   phase=target===start?'station':'turn';hold=target===start?40:6
  }else t+=dir*dx
 }
 const front=dir*(crossing-t)
 warning=front<240&&front> -52
 arms=clamp(arms+(warning?1:-1)*dt/4.2,0,1)
 poses=offsets.map(q=>pose(t+q))
}
function block(a,b,r){
 if((warning||arms>.08)&&Math.abs(a-(b<881?1271.6:1272.3))<3.72+r&&Math.abs(Math.abs(b-881)-8.6)<.25+r)return true
 if(a>1952&&a<1980||a>165&&a<181)return false
 return poses.some(p=>{
  const c=Math.cos(p[3]),k=Math.sin(p[3]),u=a-p[0],v=b-p[2]
  return Math.abs(c*u+k*v)<13.21+r&&Math.abs(c*v-k*u)<1.53+r
 })
}
