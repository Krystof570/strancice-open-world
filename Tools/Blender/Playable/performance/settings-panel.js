const graphicsKey='strancice-graphics-v1'
const graphicsControls={
 'resolution':'scale','frame-limit':'limit','view-distance':'distance','shadow-detail':'shadow','screen-reflections':'reflections'
}
function refreshGraphics(){
 for(const [id,key] of Object.entries(graphicsControls)){
  const control=$(id)
  if(control.type==='checkbox')control.checked=graphics[key]
  else control.value=[...control.options].find(option=>Number(option.value)===graphics[key]).value
 }
}
try{
 const saved=JSON.parse(localStorage.getItem(graphicsKey))
 for(const [id,key] of Object.entries(graphicsControls)){
  if($(id).type==='checkbox'){
   if(typeof saved?.[key]==='boolean')graphics[key]=saved[key]
  }else if([...$(id).options].some(o=>+o.value===saved?.[key]))graphics[key]=saved[key]
 }
}catch{}
if(graphics.shadow!==1){resizeShadow();anchor=[-1,0,-1]}
refreshGraphics()
for(const [id,key] of Object.entries(graphicsControls))$(id).onchange=e=>{
 const control=e.target,previous=graphics[key]
 if(control.type!=='checkbox'&&control.selectedIndex<0){refreshGraphics();return}
 graphics[key]=control.type==='checkbox'?control.checked:Number(control.value)
 if(previous===graphics[key])return
 if(key==='shadow'){
  try{resizeShadow();anchor=[-1,0,-1]}
  catch(error){
   graphics[key]=previous
   try{resizeShadow();anchor=[-1,0,-1];refreshGraphics();message('Tuto velikost stínové mapy zařízení nepodporuje.')}
   catch(restoreError){stopGraphics('Stínovou mapu se nepodařilo obnovit.',restoreError)}
  }
 }
 if(key==='scale'||key==='limit')resetResolution()
 try{localStorage.setItem(graphicsKey,JSON.stringify(graphics))}catch{}
 dirty=true
}
const rendererInfo=gl.getExtension('WEBGL_debug_renderer_info')
const rendererName=rendererInfo?gl.getParameter(rendererInfo.UNMASKED_RENDERER_WEBGL):''
$('profile-tip').textContent=/swiftshader|llvmpipe|software|basic render/i.test(rendererName)?
 'Prohlížeč vykresluje softwarem. Začni s Ultra Low a ověř hardwarovou akceleraci.':
 'Začni s Medium. Sleduj F3 při jízdě a uprav profil nebo rozlišení podle naměřeného výkonu.'
const fullscreen=$('fullscreen')
fullscreen.hidden=!document.fullscreenEnabled
fullscreen.onclick=async()=>{
 releaseLook();reset()
 try{
  if(document.fullscreenElement)await document.exitFullscreen()
  else await document.documentElement.requestFullscreen()
 }catch{ $('feedback').textContent='Prohlížeč nepovolil celou obrazovku.' }
}
document.addEventListener('fullscreenchange',()=>{
 fullscreen.textContent=document.fullscreenElement?'Ukončit celou obrazovku':'Celá obrazovka'
 dirty=true
})
document.addEventListener('visibilitychange',()=>{
 reset();braking=false;resetResolution()
})
