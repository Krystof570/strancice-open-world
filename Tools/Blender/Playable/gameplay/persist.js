let lifeDirty=true, autoTimer=0, savedXY=null
let useAutosave=true
try{useAutosave=localStorage.getItem('strancice-gameplay-autosave')!=='0'}catch{}
$('autoLife').checked=useAutosave
$('autoLife').onchange=e=>{
 useAutosave=e.target.checked
 try{localStorage.setItem('strancice-gameplay-autosave',useAutosave?'1':'0')}catch{}
}
$('loadAuto').onclick=()=>{
 loadWalk(true)
 $('feedback').textContent=$('save-status').textContent
 if($('feedback').textContent.includes('načtena'))menu.close()
}
function changedLife(){lifeDirty=true;dirty=true}
function autoSaveStep(dt){
 autoTimer+=dt
 if(!useAutosave||autoTimer<30||train.inside||ride||flight||busRide||doorMotion||drivingNow&&Math.abs(car.v)>.4)return
 autoTimer=0
 if(lifeDirty||!savedXY||Math.hypot(x-savedXY[0],s-savedXY[1])>1||insideRoom||Math.abs(environment.state().hour-savedXY[2])>.25){
  saveWalk(true)
 }
}
