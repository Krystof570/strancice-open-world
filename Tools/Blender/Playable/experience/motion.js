/* Player and car controllers. No dependency on route or asset coordinates. */
function response(value, target, dt, seconds) {
  return target + (value-target)*Math.exp(-dt/seconds)
}
function movementAxis(value, target, dt, seconds) {
  const lag=Math.exp(-dt/seconds)
  return [target+(value-target)*lag, target*dt+(value-target)*seconds*(1-lag)]
}
function makeDrive(fit, occupied, gradient, surface, weather) {
  const step=1/120, mass=1280, wheelbase=2.68
  let seconds=0, motor=0, steering=0, reverseTimer=0, wheel=0, pitch=0, roll=0
  let collision=0, slip=0, rpm=830, shift=1, brakeLamp=false
  const multipliers=[3.78,2.18,1.43,1.08,.88]
  function reset() {
    seconds=motor=steering=reverseTimer=pitch=roll=slip=collision=0
    rpm=830;shift=1;brakeLamp=false
  }
  function update(car,gas,steer,hand,dt) {
    seconds=Math.min(.14,seconds+dt)
    collision=Math.max(0,collision-dt*1.7)
    while(seconds+1e-10>=step){
      seconds-=step
      let {x,s,y,v}=car
      const grip=surface(x,s)*(weather()?.79:1)
      const hill=gradient(car)
      const reverse=gas<-.15&&v<.23
      reverseTimer=reverse?reverseTimer+step:0
      const service=gas<-.05&&(v>.26||reverseTimer<.16)||gas>.08&&v<-.32
      const demand=hand||service?0:Math.max(-1,Math.min(1,gas))
      brakeLamp=hand||service
      motor=response(motor,demand,step,Math.abs(demand)>Math.abs(motor)?.18:.09)
      steering=response(steering,steer,step,Math.abs(steer)<.04?.11:.14)
      const angle=Math.atan(Math.min(.64,Math.max(.15,grip*.82*9.81*wheelbase/Math.max(4,v*v))))*steering
      const brake=hand?Math.min(.57,grip*.71)*9.81:service?Math.min(.78,grip*.85)*9.81*Math.abs(gas):0
      const drive=mass*motor*(motor<0?2.45:(4.60-.125*Math.abs(v)))
      const drag=(.43+.022*v*v)*Math.sign(v)
      const hold=Math.abs(v)<.055&&Math.abs(demand)<.08
      const dv=(drive/mass-drag-9.81*hill)*step
      const nextV=hold||hand&&Math.abs(v)<.065?0:
         Math.min(20,Math.max(-4.4,Math.sign(v||dv)*Math.max(0,Math.abs(v)-brake*step)+dv))
      const limited=brake>0&&Math.sign(nextV)!==Math.sign(v)?0:nextV
      const turnRate=(v+limited)*.5*Math.tan(angle)/wheelbase
      const heading=y+turnRate*step
      const travel=(v+limited)*.5*step
      const next={x:x+Math.sin((y+heading)*.5)*travel,s:s-Math.cos((y+heading)*.5)*travel,y:heading,v:limited,turn:steering}
      if((travel||turnRate)&&(!fit(next)||occupied(next))){
        collision=Math.max(collision,Math.min(1,Math.abs(v)*.21))
        car.v=0;motor=0
      }else Object.assign(car,next)
      wheel=(wheel+travel/.329)%(Math.PI*2)
      const a=(car.v-v)/step
      pitch=response(pitch,Math.max(-.038,Math.min(.030,a*.0055)),step,.15)
      roll=response(roll,Math.max(-.047,Math.min(.047,turnRate*v*.007)),step,.21)
      slip=response(slip,Math.min(1,Math.abs(turnRate*v)*.096+(hand&&Math.abs(v)>1?.42:0)),step,.20)
      const km=Math.abs(car.v)*3.6
      const gear=car.v<-.2?-1:km>[0,23,39,55,69][Math.max(1,shift)]&&shift<5?shift+1:
        km<([0,0,17,31,45,58][Math.max(1,shift)]||0)&&shift>1?shift-1:Math.max(1,shift)
      shift=gear
      const wheelRPM=Math.abs(car.v)*60/(Math.PI*2*.329)
      const engine=Math.max(810,Math.min(6500,wheelRPM*multipliers[Math.max(0,gear-1)]*3.77+160*Math.abs(motor)))
      rpm=response(rpm,engine,step,.16)
    }
  }
  return {update,reset,get pose(){return {wheel,pitch,roll,collision,slip,rpm,gear:shift,brakeLamp,motor}}}
}
