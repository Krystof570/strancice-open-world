// Original procedural effects. Initialise only after a player gesture.
let ctx,master,motor,rolling,brake,hum,muted=false
function enableAudio(){
 if(!window.AudioContext||muted)return
 if(ctx){if(ctx.state==='suspended')ctx.resume();return}
 ctx=new AudioContext()
 master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination)
 const noise=ctx.createBuffer(1,ctx.sampleRate*2,ctx.sampleRate)
 let a=1213
 const raw=noise.getChannelData(0)
 for(let i=0;i<raw.length;i++){a=(a*16807)%2147483647;raw[i]=a/1073741824-1}
 function node(type,freq){
  const n=type?ctx.createOscillator():ctx.createBufferSource(),g=ctx.createGain()
  g.gain.value=0
  if(type){n.type=type;n.frequency.value=freq;n.connect(g)}
  else{
   n.buffer=noise;n.loop=true
   const filter=ctx.createBiquadFilter();filter.type='bandpass';filter.frequency.value=freq
   n.connect(filter);filter.connect(g)
  }
  g.connect(master);n.start()
  return [n,g.gain]
 }
 motor=node('triangle',65);hum=node(null,145);rolling=node(null,550);brake=node(null,2400)
}
document.addEventListener('keydown',enableAudio,{once:true})
canvas.addEventListener('pointerdown',enableAudio,{once:true})
function hush(){if(master)master.gain.setTargetAtTime(0,ctx.currentTime,.015)}
window.addEventListener('blur',hush)
for(const dialog of [menu,mapDialog,$('help')])new MutationObserver(()=>{if(dialog.open)hush()}).observe(dialog,{attributes:true,attributeFilter:['open']})
function chime(freq,duration,vol){
 if(!ctx||muted)return
 const n=ctx.createOscillator(),g=ctx.createGain(),now=ctx.currentTime
 n.frequency.value=freq;g.gain.value=0;g.gain.linearRampToValueAtTime(vol,now+.03)
 g.gain.setTargetAtTime(0,now+duration,.035);n.connect(g);g.connect(master);n.start();n.stop(now+duration+.25)
}
let lastBell=-1
let wasWarn=false,lastBeep=-1,railJoint=0,wasOpen=1
function sounds(){
 if(!ctx)return
 const d=Math.min(...poses.map(p=>Math.hypot(p[0]-x,p[2]-s)))
 const now=ctx.currentTime,level=(k,v)=>k.setTargetAtTime(v,now,.057)
 const bell=warning?clamp(1-Math.hypot(x-1272,s-881)/62,0,1):0
 level(master.gain,muted?0:rider?.5:Math.max(bell,clamp((92-d)/68,0,1))*.52)
 if(bell>0&&lastBell!==Math.floor(elapsed*1.65)){
  lastBell=Math.floor(elapsed*1.65);chime(825,.108,.13*bell);chime(1642,.075,.037*bell)
 }
 level(rolling[1],speed*.013);level(hum[1],rider?.125:.056)
 level(motor[0].frequency,72+speed*23)
 level(motor[1],speed>.01?.068:0)
 const slowing=speed>1&&(phase==='in'?Math.abs(t-start):dir>0?end-t:t-west)<speed*speed/1.76+2
 level(brake[1],slowing?.053:open>0&&open<1?.112:0)
 if(warning&&!wasWarn){chime(370,.55,.13);chime(470,.55,.09)}
 if(phase==='station'&&hold<4&&lastBeep!==Math.floor(hold*2)){
  lastBeep=Math.floor(hold*2);chime(1190,.15,.09)
 }
 if(!open&&wasOpen)chime(89,.09,.16)
 if(Math.floor(t/18)!==railJoint&&speed>3)chime(71,.052,.11)
 railJoint=Math.floor(t/18);wasWarn=warning;wasOpen=open
}
