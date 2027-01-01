const volumeDefaults={ambient:.58,vehicles:.72,effects:.8,train:1}
const volumes={...volumeDefaults}
try{
 const saved=JSON.parse(localStorage.getItem('strancice-gameplay-volume'))
 for(const key of Object.keys(volumes))if(Number.isFinite(saved?.[key]))volumes[key]=clamp(saved[key],0,1)
}catch{}
const categoryGains={}
let audioContext=null,soundNoise,weatherLoop,engineLoop,awayLoop
let lastFoot=null,footDistance=0,soundElapsed=0,birdElapsed=4,birdSeed=4701,lifeQuiet=true
function randomSound(){
 birdSeed=(Math.imul(birdSeed,1664525)+1013904223)>>>0
 return birdSeed/4294967296
}
function volumeControls(){
 for(const key of Object.keys(volumes)){
  const input=$('volume-'+key)
  input.value=volumes[key]
  input.oninput=()=>{
   volumes[key]=clamp(Number(input.value),0,1)
   if(audioContext&&categoryGains[key])categoryGains[key].gain.setTargetAtTime(volumes[key],audioContext.currentTime,.07)
   try{localStorage.setItem('strancice-gameplay-volume',JSON.stringify(volumes))}catch{}
  }
 }
}
function awakenSound(){
 if(!window.AudioContext)return
 if(audioContext){
  if(audioContext.state==='suspended')audioContext.resume().catch(()=>{})
  return
 }
 audioContext=new AudioContext()
 const context=audioContext
 context.resume().catch(()=>{})
 soundNoise=context.createBuffer(1,context.sampleRate*2,context.sampleRate)
 const samples=soundNoise.getChannelData(0)
 for(let i=0;i<samples.length;i++)samples[i]=randomSound()*2-1
 for(const key of ['ambient','vehicles','effects']){
  const node=context.createGain()
  node.gain.value=volumes[key]
  node.connect(context.destination)
  categoryGains[key]=node
 }
 weatherLoop=loopSound('ambient','noise')
 engineLoop=loopSound('vehicles','triangle')
 awayLoop=loopSound('vehicles','triangle')
}
function loopSound(category,type){
 const c=audioContext,noise=type==='noise'
 const source=noise?c.createBufferSource():c.createOscillator(), gain=c.createGain(),pan=c.createStereoPanner(),filter=c.createBiquadFilter()
 if(noise){source.buffer=soundNoise;source.loop=true;filter.type='lowpass'}
 else{source.type=type;source.frequency.value=45;filter.type='lowpass'}
 gain.gain.value=0;filter.frequency.value=420
 source.connect(filter);filter.connect(gain);gain.connect(pan);pan.connect(categoryGains[category])
 source.start()
 return {source,gain:gain.gain,pan:pan.pan,filter:filter.frequency}
}
function setTone(loop,level,freq,pan=0,hz=null){
 const now=audioContext.currentTime
 loop.gain.setTargetAtTime(level,now,.095)
 loop.filter.setTargetAtTime(freq,now,.10)
 loop.pan.setTargetAtTime(pan,now,.13)
 if(hz!==null)loop.source.frequency.setTargetAtTime(hz,now,.09)
}
function burst({type='triangle',category='effects',f0=160,f1=90,duration=.16,gain=.08,pan=0,delay=0}){
 if(!audioContext||audioContext.state!=='running')return
 const c=audioContext,t=c.currentTime+delay+.01
 const noise=type==='noise',source=noise?c.createBufferSource():c.createOscillator()
 const gate=c.createGain(), stereo=c.createStereoPanner()
 const pitch=noise?c.createBiquadFilter():null
 if(noise){
  source.buffer=soundNoise
  pitch.type='bandpass';pitch.Q.value=1.2
  pitch.frequency.setValueAtTime(f0,t);pitch.frequency.exponentialRampToValueAtTime(f1,t+duration)
  source.connect(pitch);pitch.connect(gate)
 }else{
  source.type=type;source.frequency.setValueAtTime(f0,t);source.frequency.exponentialRampToValueAtTime(f1,t+duration)
  source.connect(gate)
 }
 gate.gain.setValueAtTime(.0001,t);gate.gain.exponentialRampToValueAtTime(gain,t+.018)
 gate.gain.exponentialRampToValueAtTime(.0001,t+duration)
 stereo.pan.value=pan
 gate.connect(stereo);stereo.connect(categoryGains[category])
 if(noise)source.start(t,randomSound()*1.5)
 else source.start(t)
 source.stop(t+duration+.018)
}
function playCue(name){
 if(name==='door')burst({type:'noise',f0:620,f1:185,duration:.32,gain:.115})
 else if(name==='receipt')burst({type:'noise',f0:2920,f1:860,duration:.18,gain:.085})
 else if(name==='eat')burst({type:'noise',f0:420,f1:195,duration:.24,gain:.074})
 else if(name==='switch')burst({f0:210,f1:141,duration:.08,gain:.034})
 else burst({type:'noise',f0:1240,f1:350,duration:.13,gain:.064})
}
function quietLife(){
 if(!audioContext||lifeQuiet)return
 lifeQuiet=true
 for(const loop of [weatherLoop,engineLoop,awayLoop])loop.gain.setTargetAtTime(0,audioContext.currentTime,.09)
}
function spatial(a,b,max=40){
 const dx=a-x,dz=b-s,d=Math.hypot(dx,dz)
 return [clamp(dx*Math.cos(yaw)+dz*Math.sin(yaw),-d,d)/Math.max(1,d),Math.max(0,1-d/max)**2]
}
function updateSound(dt,a,b){
 if(!audioContext||audioContext.state!=='running')return
 lifeQuiet=false
 soundElapsed+=dt
 birdElapsed-=dt
 const foot=insideRoom?[insideRoom.id,insideRoom.x,insideRoom.z]:['out',x,s]
 const travelled=lastFoot?.[0]===foot[0]?Math.hypot(foot[1]-lastFoot[1],foot[2]-lastFoot[2]):0
 lastFoot=foot
 if(!drivingNow&&!ride&&!busRide&&!flight&&!train.inside&&!chair&&!doorMotion&&travelled>0&&travelled<1.6){
  footDistance+=travelled
  if(footDistance>(keys.has('ShiftLeft')||keys.has('ShiftRight')?1.09:.86)){
   footDistance=0
   const c=insideRoom?7:roadType(x,s), ballast=!insideRoom&&railAt(x,s)[0]<3
   const f0=ballast?1950:c===7?1050:c>=0?540:305
   burst({type:'noise',f0,f1:f0*.49,duration:ballast?.15:.12,gain:insideRoom?.12:.082,pan:(Math.floor(sim*2.7)%2-.5)*.24})
  }
 }else footDistance=0
 if(soundElapsed<.075)return
 soundElapsed=0
 const {weather,hour}=environment.state(),indoors=Boolean(insideRoom||train.inside)
 const rain=weather==='rain', gust=.78+.21*Math.sin(sim*.79)+.14*Math.sin(sim*2.47)
 setTone(weatherLoop,indoors?.033:rain?.141*gust:.08*gust,indoors?305:rain?2600:430)
 const vehicle=busRide?.r??car, local=drivingNow||Boolean(busRide)
 setTone(engineLoop,local?.067+(vehicle.v?Math.min(.045,Math.abs(vehicle.v)*.004):0):0,
  local?240+Math.min(700,Math.abs(vehicle.v)*24+Math.max(a,0)*90):280,
  0,32+Math.abs(vehicle.v)*3.9+Math.max(a,0)*5)
 if(indoors)setTone(awayLoop,0,180)
 else{
  const other=[...activeCars(),...localTraffic].filter(r=>r!==vehicle)
   .reduce((near,r)=>!near||Math.hypot(r.x-x,r.s-s)<Math.hypot(near.x-x,near.s-s)?r:near,null)
  if(other){
   const [pan,level]=spatial(other.x,other.s,48)
   setTone(awayLoop,.052*level,245+Math.abs(other.v)*22,pan,34+Math.abs(other.v)*4.3)
  }else setTone(awayLoop,0,150)
 }
 if(hardBrake&&drivingNow&&Math.abs(vehicle.v)>2.1&&randomSound()>.78){
  burst({type:'noise',category:'vehicles',f0:320,f1:150,duration:.15,gain:.033})
 }
 if(birdElapsed<=0){
  birdElapsed=3.1+randomSound()*6.4
  if(!indoors&&!rain&&hour>6&&hour<20){
   const sign=randomSound()-.5,[pan,level]=spatial(x+24*sign,s-15,45)
   for(let j=0;j<2;j++)burst({type:'sine',category:'ambient',f0:1900+270*j,f1:2880-300*j,
    duration:.14,gain:.052*level,pan,delay:j*.17})
  }
 }
}
volumeControls()
for(const event of ['pointerdown','keydown'])window.addEventListener(event,awakenSound,{passive:true})
