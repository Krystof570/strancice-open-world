// Desktop FPS-style look, with a touch/drag fallback.
function defaultPitch(){return camera===1?-.08:camera===2?-.68:-.27}
function look(dx,dy){
 if(!Number.isFinite(dx)||!Number.isFinite(dy))return
 const gain=.003*Number($('mouseGain').value)
 if(drivingNow){
   carLookYaw=clamp(carLookYaw+dx*gain,-Math.PI,Math.PI)
   carLookPitch=clamp(carLookPitch-dy*gain,-1.47-defaultPitch(),1.3-defaultPitch())
   sync()
 }else{
   yaw=Math.atan2(Math.sin(yaw+dx*gain),Math.cos(yaw+dx*gain))
   pitch=clamp(pitch-dy*gain,-1.47,1.3)
 }
 dirty=true
}
function releaseLook(){
 if(document.pointerLockElement===canvas)document.exitPointerLock()
}
function canLook(){return !menu.open&&!mapDialog.open&&!$('help').open}
function acquireLook(){
 if(!canvas.requestPointerLock)return
 try{
   const result=canvas.requestPointerLock()
   if(result?.catch)result.catch(()=>{})
 }catch{}
}
canvas.onpointerdown=e=>{
 if(!canLook()||e.button!==0)return
 if(e.pointerType==='mouse'&&document.pointerLockElement===canvas)return
 canvas.setPointerCapture(e.pointerId)
 touches.set(e.pointerId,{x:e.clientX,y:e.clientY})
 if(document.activeElement instanceof HTMLElement)document.activeElement.blur()
 if(e.pointerType==='mouse')acquireLook()
}
canvas.onpointermove=e=>{
 if(!canLook()||document.pointerLockElement===canvas)return
 const t=touches.get(e.pointerId);if(!t)return
 const a=e.clientX,b=e.clientY
 if(touches.size===2&&flight){
   const old=distance();t.x=a;t.y=b;flight=clamp(flight+.16*(old-distance()),8,88)
 }else{
   look(a-t.x,b-t.y);t.x=a;t.y=b
 }
 dirty=true
}
document.addEventListener('mousemove',e=>{
 if(document.pointerLockElement===canvas&&canLook())look(e.movementX,e.movementY)
})
document.addEventListener('pointerlockchange',()=>{
 touches.clear();keys.clear();dirty=true
})
document.addEventListener('pointerlockerror',()=>{
 if(canLook())message('Myš není uzamčena. Pro rozhlížení podrž levé tlačítko.')
})
