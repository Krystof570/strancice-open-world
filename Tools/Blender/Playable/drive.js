function driving(track,clear,height){
 const n=track.length,{sin,cos,hypot,atan2,abs,min,max}=Math
 const clamp=(v,l,h)=>min(h,max(l,v))
 const at=i=>track[(i+n)%n]
 const heading=(a,b)=>atan2(b[0]-a[0],a[1]-b[1])
 function spawn(i=0){
   const [x,s]=at(i)
   return {x,s,y:heading(at(i-1),at(i+1)),v:0,turn:0,i}
 }
 function fit({x,s,y}){
   if(![x,s,y].every(Number.isFinite))return false
   const c=cos(y),f=sin(y)
   for(let i=-10;i<=10;i++)for(let j=-5;j<=5;j++)
     if(!clear(x+i*.223*f+j*.208*c,s-i*.223*c+j*.208*f))return false
   return true
 }
 function near(x,s){
   let best=Infinity,index=0
   for(let i=0;i<n;i++){
     let d=(track[i][0]-x)**2+(track[i][1]-s)**2
     if(d<best){best=d;index=i}
   }
   return [index,Math.sqrt(best)]
 }
 function slope({x,s,y}){
   const a=sin(y)*1.37,b=-cos(y)*1.37
   return clamp((height(x+a,s+b)-height(x-a,s-b))/2.74,-.25,.25)
 }
 function advance(car,gas,steer,brake,dt,occupied=()=>false){
   const steps=Math.ceil(dt*120)
   for(let j=0;j<steps;j++){
     let h=dt/steps,{x,s,v,y,turn}=car
     turn+=clamp(steer-turn,-4*h,4*h)
     let stop=brake||gas*v<0
     let drag=stop?(brake?10:7):.65+.014*v*v
     if(!stop&&(gas||abs(v)>.2))v+=h*(gas*(gas>0?4.8:3.2)-9.81*slope(car))
     v=clamp(Math.sign(v)*max(0,abs(v)-drag*h),-5,19)
     let angle=turn*.61/(1+.007*v*v)
     let dy=v*Math.tan(angle)*h/2.68
     const next={x:x+sin(y+dy/2)*v*h,s:s-cos(y+dy/2)*v*h,y:y+dy,v,turn}
     if(v&&(!fit(next)||occupied(next))){car.v=0;return false}
     Object.assign(car,next)
   }
   car.i=near(car.x,car.s)[0]
   return true
 }
 function follow(car,target,dt,occupied){
   const goal=at(car.i+4),dx=goal[0]-car.x,ds=goal[1]-car.s
   const steer=Math.atan(5.36*(dx*cos(car.y)+ds*sin(car.y))/max(.1,dx*dx+ds*ds))*(1+.007*car.v**2)/.61
   return advance(car,clamp((target-car.v)*2,-1,1),clamp(steer,-1,1),target===0,dt,occupied)
 }
 return {fit,near,spawn,advance,follow,slope}
}
if(typeof module!=='undefined')module.exports=driving
