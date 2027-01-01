// Signal state follows the simulation clock and stays outside saved vehicle data.
const signals = new WeakMap()
const noSignals = Object.freeze({ direction: 0, brake: false, reverse: false, since: 0 })
let playerSignal = 0, playerTurned = false

function showSignal(direction) {
 playerSignal = playerSignal === direction ? 0 : direction
 playerTurned = false
 dirty = true
}

function turnDelta(from, to) {
 return Math.atan2(Math.sin(to-from), Math.cos(to-from))
}

function routeSignal(vehicle) {
 if (vehicle.parking) return vehicle.dir < 0 && !vehicle.parked ? 2 : 0
 if (vehicle.hold > 0) return 0
 let heading
 if (vehicle.path) {
  const end = vehicle.path.length-1
  const ahead = vehicle.d+vehicle.dir*(6+vehicle.v)
  if (ahead <= 0 || ahead >= end) return 0
  heading = onRoute(vehicle,ahead).y
 } else {
  const track = spec.route, n = track.length
  const i = (vehicle.i+Math.round(6+vehicle.v))%n
  const a = track[(i+n-2)%n], b = track[(i+2)%n]
  heading = Math.atan2(b[0]-a[0],a[1]-b[1])
 }
 const delta = turnDelta(vehicle.y,heading)
 return Math.abs(delta) > .36 ? Math.sign(delta) : 0
}

function updateRoadSignals(dt, pedal) {
 if (Math.abs(playerSignal) === 1 && drivingNow && Math.abs(car.v) > .45) {
  if (playerSignal*car.turn > .23) playerTurned = true
  else if (playerTurned && Math.abs(car.turn) < .1) showSignal(playerSignal)
 }
 for (const v of [car,...activeCars(),...localTraffic]) {
  const previous = signals.get(v)
  const speed = Math.abs(v.v)
  const slowing = previous && previous.speed-speed > dt*1.25
  const player = v === car
  const holding = player ? drivingNow && (braking || keys.has('Space') || pedal*v.v < 0)
    : !!(v.stations && v.hold > 0 && v.served !== null)
  const brakingNow = holding || (!player && slowing)
  const direction = player ? playerSignal : routeSignal(v)
  const since = direction === previous?.direction ? previous.since : sim
  const brake = !!brakingNow || !!(previous?.brake && sim-previous.brakeAt < .16)
  const brakeAt = brakingNow ? sim : previous?.brakeAt ?? -1
  const reverse = player ? v.v < -.14 : !!(v.parking && v.dir < 0 && speed > .14)
  signals.set(v,{direction,brake,reverse,since,speed,brakeAt})
 }
 if (playerSignal) dirty = true
}

function signalVisible(v, side, time) {
 return (v.direction === side || v.direction === 2) && (time-v.since)%(.80) < .40
}

function lampBoxes(v, time, bus, part) {
 const side = bus ? 1.03 : .76
 const red = bus ? -4.558 : -2.222
 const amberRear = bus ? -4.558 : -2.211
 const amberFront = bus ? 4.545 : 2.184
 const lampHeight = bus ? .83 : .55
 for (const s of [-1,1]) {
  if (v.brake) part(red,s*(side-.115),lampHeight,.034,.115,.20,0xfa2920,62)
  if (v.reverse) part(red,s*(side-.30),lampHeight,.034,.078,.131,0xf3f6f1,64)
  if (signalVisible(v,s,time)) {
   part(amberRear,s*side,lampHeight,.040,.093,.132,0xffa020,63)
   part(amberFront,s*side,lampHeight,.040,.093,.132,0xffa020,63)
  }
 }
}

let lampMesh
function drawCarSignals(vehicles) {
 const m = builder()
 let drawn = false
 for (const [v] of vehicles) {
  const lamp = signals.get(v) ?? noSignals
  if (!lamp.brake && !lamp.direction && !lamp.reverse) continue
  const yaw = v.y-Math.PI/2, y = bodyHeight(v.x,v.s,v.y)+.03, grade = road.slope(v)
  const {at} = frontage(m,v.x,v.s,yaw)
  const part = (u,f,h,w,H,d,c,k) => {
   const [a,b] = at(u,f)
   m.box(a,y+h+u*grade,b,w,H,d,c,yaw,k,grade)
   drawn = true
  }
  lampBoxes(lamp,sim,false,part)
 }
 if (drawn) {
  lampMesh = m.upload(lampMesh)
  display(lampMesh)
 }
}
