let busRide=null
const busNames={6:{12:'železniční stanice'},7:{60:'škola',343:'obchodní centrum'}}
const busActive=r=>r.served!==null&&r.hold>.15&&r.hold<7.12&&r.v<.05
function busPoint(r,long,side){
 return [r.x+Math.sin(r.y)*long+Math.cos(r.y)*side,r.s-Math.cos(r.y)*long+Math.sin(r.y)*side]
}
function busTarget(){
 if(busRide){
  const bus=busRide.r
  return {title:busActive(bus)?'Vystoupit z autobusu':'Autobus · za jízdy',
    hint:busActive(bus)?busNames[feeder.indexOf(bus)][bus.served]:'Vystoupíš na obsluhované zastávce.',
    act:()=>{
     if(!busActive(bus)){notice('Počkej na zastávku.');return}
     for(const longitudinal of [1.32,-3.77,.5])for(const side of [-2.46,-3.22,-3.92]){
      const [a,b]=busPoint(bus,longitudinal,side)
      if(!clear(a,b)||blocked(a,b)||train.block(a,b,.30))continue
      if([car,...activeCars(),...localTraffic].some(v=>v!==bus&&Math.hypot(a-v.x,b-v.s)<2.33))continue
      busRide=null;x=a;s=b;yaw=bus.y-Math.PI/2;pitch=-.11;reset();dirty=true
      changedLife()
      return
     }
     notice('Výstup blokuje překážka. Počkej na volný prostor.')
    }}
 }
 for(const i of [6,7]){
  const r=feeder[i]
  if(!busActive(r))continue
  for(const longitudinal of [1.32,-3.77]){
   const [a,b]=busPoint(r,longitudinal,-1.23)
   const side=(x-r.x)*Math.cos(r.y)+(s-r.s)*Math.sin(r.y)
   if(side>-1.21||!facing(x,s,a,b,2.38,.36)||!worldLine(a,b))continue
   return {title:'Nastoupit do autobusu',hint:busNames[i][r.served],act:()=>{
    busRide={r,angle:r.y};yaw=r.y;pitch=-.12;reset();playCue('door');dirty=true
   }}
  }
 }
 return null
}
function seatBus(){
 if(!busRide)return
 const {r,angle}=busRide
 const turn=Math.atan2(Math.sin(r.y-angle),Math.cos(r.y-angle))
 yaw+=turn;busRide.angle=r.y
 ;[x,s]=busPoint(r,2.67,-.03)
 dirty=true
}
