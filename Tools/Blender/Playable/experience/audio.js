let tyreLoop
function placeTrafficSound(vehicle){
 if(!vehicle)return
 const now=audioContext.currentTime,dx=vehicle.x-x,dz=vehicle.s-s
 const right=dx*Math.cos(yaw)+dz*Math.sin(yaw)
 const forward=dx*Math.sin(yaw)-dz*Math.cos(yaw)
 const listener=insideRoom?1.64:deck??height(x,s)
 const elevation=height(vehicle.x,vehicle.s)+.65-listener-1.6
 const node=awayLoop.position
 node.positionX.setTargetAtTime(right,now,.095)
 node.positionY.setTargetAtTime(elevation,now,.095)
 node.positionZ.setTargetAtTime(-forward,now,.095)
}
function updateTyres(speed,roadClass,rain,active){
 const grip=drivingNow?playerDrive.pose.slip:0
 const paved=roadClass>=0
 const gain=active?Math.min(.077,Math.abs(speed)*.0031+grip*.037)*(rain?1.14:1):0
 setTone(tyreLoop,gain,paved?rain?1450:820:1680)
}
