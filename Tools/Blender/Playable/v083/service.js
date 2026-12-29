// Each return stops at the boarding mark before continuing to the other end.
const west=along(62)
function advance(dt){
 elapsed+=dt
 if(phase==='station'){
  hold-=dt
  open=ease(clamp(hold/2.1,0,1))*ease(clamp((40-hold)/1.8,0,1))
  if(hold<=0){phase='out';open=0}
 }else if(phase==='turn'){
  if((hold-=dt)<=0){phase='in';dir=-dir}
 }else{
  const target=phase==='in'?start:dir>0?end:west
  const left=Math.abs(target-t)
  const next=Math.min(21,speed+.78*dt,Math.max(0,Math.sqrt(Math.max(0,1.76*left))-.88*dt))
  const dx=(speed+next)*dt*.5
  speed=next
  if(dx>=left||left<.006){
   speed=0;t=target
   phase=target===start?'station':'turn';hold=phase==='turn'?6:40
  }else t+=dir*dx
 }
 const front=dir*(crossing-t)
 warning=front>-48&&front<264
 arms=clamp(arms+(warning?1:-1)*dt/4.2,0,1)
 poses=offsets.map(q=>pose(t+q))
}
