// Positions follow the shaft placement in Photo/north.py. The door normal
// points from the shaft toward the existing bridge navigation segment.
const lifts=spec.lifts.map(([a,b,u,v,topX,topS,lowX,lowS],i)=>({
 a,b,u,v,i,topX,topS,lowX,lowS,h:height(lowX,lowS),floor:0,open:0
}))
let ride=null,liftMesh=null,liftChanged=true
function approach(){
 if(drivingNow||flight)return
 const top=deck!==null
 return lifts.find(l=>Math.hypot(x-(top?l.topX:l.lowX),s-(top?l.topS:l.lowS))<2.1 &&
   (!top||Math.abs(deck+7.55)<.25))
}
function requestLift(){
 if(ride)return
 const l=approach()
 if(!l)return
 const up=deck===null
 ride={l,up,t:0,from:[x,s,deck??height(x,s)],call:l.floor!==Number(!up),yaw0:yaw}
 reset()
 dirty=true
}
function animateLift(dt){
 if(!ride)return
 const {l,up,call,from,yaw0}=ride
 ride.t+=dt
 const t=ride.t-(call?3.5:0),origin=up?0:1,goal=1-origin
 const ease=(a,b)=>{let r=clamp((t-a)/(b-a),0,1);return r*r*(3-2*r)}
 l.floor=origin+(goal-origin)*(1-ease(-3.5,0)+ease(2.4,6))
 l.open=ease(0,.65)-ease(1.7,2.38)+ease(6,6.65)-ease(7.85,8.5)
 const target=up?[l.topX,l.topS,-7.55]:[l.lowX,l.lowS,l.h]
 const inCab=ease(.67,1.66),outside=ease(6.7,7.8)
 const pos=(i,a)=>from[i]*(1-inCab)+a*(inCab-outside)+target[i]*outside
 x=pos(0,l.a);s=pos(1,l.b)
 if(inCab>0)deck=pos(2,l.h+(-7.55-l.h)*l.floor)
 const turn=Math.atan2(l.u,-l.v)-yaw0
 yaw=yaw0+Math.atan2(Math.sin(turn),Math.cos(turn))*ease(1.4,2.4)
 pitch=-.07
 if(t>=8.5){
   deck=up?-7.55:null;ride=null;reset()
   message(up?'Lávka • vystupuješ':'Dolní stanice • vystupuješ')
 }
 liftChanged=dirty=true
}
function renderLifts(){
 if(Math.hypot(x-917,s-867)>130)return
 if(liftChanged){
  const m=builder()
  for(const l of lifts){
   const {a,b,u,v,h}=l,ang=Math.atan2(v,u)
   const part=(f,r,y,w,d,t,c,k=0)=>m.box(a+f*u-r*v,y,b+f*v+r*u,d,t,w,c,ang,k)
   const cy=h+(-7.55-h)*l.floor
   part(0,0,cy-.025,1.87,1.92,.1,0x596062)
   part(0,0,cy+2.28,1.88,1.91,.08,0xb7c2c6)
   part(-.54,0,cy+1.12,1.88,.08,2.24,0x778389)
   part(.18,0,cy+2.22,1.14,.36,.03,0xfff8d7)
   for(const side of [-1,1]){
    part(.21,.89*side,cy+1.02,.054,1.45,.055,0xc3cecc)
    part(.53,.87*side,cy+1.32,.08,.23,.39,0x303d43)
    part(.53,.82*side,cy+1.32,.025,.08,.08,0xfece68)
   }
   for(const [floor,y] of [h,-7.55].entries()){
    const open=(Math.abs(l.floor-floor)<.01?l.open:0)
    for(const side of [-1,1]){
     part(1.09,side*(.4+open*.75),y+1.055,.79,.07,2.1,0x899496,21)
     part(1.13,side*(.02+open*.75),y+1.06,.023,.013,2.09,0x41494b)
    }
    part(1.18,.88,y+1.2,.19,.085,.38,0x192f3e)
    part(1.23,.88,y+1.2,.098,.03,.095,ride?.l===l?0xf9b637:0x9fe5bc)
    part(1.23,0,y+.024,1.68,.22,.035,0xf5c550)
   }
  }
  liftMesh=m.upload(liftMesh);liftChanged=false
 }
 display(liftMesh)
}
function liftHud(){
 const btn=$('lift'),l=ride?.l||approach()
 btn.hidden=!l
 if(l){
  const t=ride?ride.t-(ride.call?3.5:0):0
  btn.textContent=ride?(t<0?'Přivolávám kabinu':t<2.4?'Nástup':t<6?(ride.up?'↑ Na lávku':'↓ Dolů'):'Výstup'):'V • Výtah '+(l.i+1)+(deck===null?' na lávku':' dolů')
 }
}
$('lift').onclick=requestLift
