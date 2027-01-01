const playerView={fov:66,bob:true}
try{
 const saved=JSON.parse(localStorage.getItem('strancice-experience-view'))
 if(Number.isFinite(saved?.fov))playerView.fov=clamp(saved.fov,50,94)
 if(typeof saved?.bob==='boolean')playerView.bob=saved.bob
}catch{}
function viewLens(w,h){return 1/Math.tan(playerView.fov*Math.PI/360)*(h>w?.79:1)}
const gait={forward:0,side:0,phase:0,weight:0,speed:0,ground:null}
function resetGait(){
 gait.forward=gait.side=gait.weight=gait.speed=0
 gait.ground=null
}
function footMotion(a,b,run,dt){
 const direction=Math.max(1,Math.hypot(a,b)),speed=run?5.15:2.55
 const fast=run?.145:.095
 const [forward,dz]=movementAxis(gait.forward,a*speed/direction,dt,Math.abs(a)>.02?fast:.060)
 const [side,dx]=movementAxis(gait.side,b*speed/direction*.84,dt,Math.abs(b)>.02?fast:.060)
 gait.forward=forward;gait.side=side
 return [Math.sin(yaw)*dz+Math.cos(yaw)*dx,-Math.cos(yaw)*dz+Math.sin(yaw)*dx]
}
function groundMove(dx,dz){
 const pieces=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.095)),a=x,b=s
 for(let j=0;j<pieces;j++){
  const u=clamp(x+dx/pieces,.6,2015.4)
  const v=clamp(s+dz/pieces,.6,2015.4)
  step(u,s);step(x,v)
 }
 return Math.hypot(x-a,s-b)
}
function stepCadence(distance,dt,running,surface){
 gait.speed=distance/Math.max(.001,dt)
 gait.phase=(gait.phase+distance/(running?1.06:.68)*Math.PI*2)%(Math.PI*2)
 gait.weight=response(gait.weight,Math.min(1,gait.speed/2.5),dt,.12)
 if(surface!==null){
  if(gait.ground===null||Math.abs(surface-gait.ground)>.8)gait.ground=surface
  else gait.ground=response(gait.ground,surface,dt,.085)
 }
}
function headBob(){
 return playerView.bob?(.015*Math.sin(gait.phase)+.009*Math.cos(gait.phase*.5))*gait.weight:0
}
function groundEye(){
 const floor=deck??height(x,s)
 return (gait.ground!==null&&Math.abs(gait.ground-floor)<.42?gait.ground:floor)+1.69+headBob()
}
function setupPlayerView(){
 for(const [id,key] of [['eye-fov','fov'],['eye-bob','bob']]){
  const el=$(id)
  if(key==='bob')el.checked=playerView.bob
  else el.value=playerView.fov
  const changed=()=>{
   playerView[key]=key==='bob'?el.checked:clamp(Number(el.value),50,94)
   try{localStorage.setItem('strancice-experience-view',JSON.stringify(playerView))}catch{}
   dirty=true
  }
  el.oninput=changed
 }
}
