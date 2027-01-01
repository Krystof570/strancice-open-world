"""Protect frame scheduling, graphics recovery and compatible save loading."""
def apply(p):
    p.replace(" const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));", """ const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(data):Uint8Array.from(atob(data),c=>c.charCodeAt(0));""")
    p.replace("function loadWalk(){if(ride)return;train.station();", "function loadWalk(){if(ride)return;")
    p.replace("if(saved.version!==1||!saved.car||!road.fit(saved.car)||", """if(saved.version!==1||!saved.car||
      ![saved.car.x,saved.car.s,saved.car.y].every(Number.isFinite)||!road.fit(saved.car)||
      !(saved.deck==null||Number.isFinite(saved.deck))||
      (saved.drivingNow&&saved.deck!=null)||
      (saved.drivingNow&&Math.hypot(saved.x-saved.car.x,saved.s-saved.car.s)>.02)||
      (saved.sky84!=null&&(typeof saved.sky84!=='object'||!Number.isFinite(saved.sky84.hour)))||""")
    p.replace("   market.restore(saved.pocket);drivingNow=false;", "   train.station();market.restore(saved.pocket);drivingNow=false;")
    p.replace("auto=$('adaptive').checked=saved.auto", "auto=$('adaptive').checked=saved.auto===true")
    p.replace(" touches.clear();keys.clear();dirty=true", """ if(document.pointerLockElement===canvas)touches.clear()
 keys.clear();dirty=true""")
    p.replace("    if(menu.open)return;", "    if(menu.open||graphicsFailed)return;")
    p.replace("function canLook(){return !pack.open", "function canLook(){return !graphicsFailed&&!pack.open")
    p.replace(" function frame(now){", """ let graphicsFailed=false,frameRequest=0
 function stopGraphics(text,error){
   if(graphicsFailed)return
   graphicsFailed=true
   cancelAnimationFrame(frameRequest)
   releaseLook();reset();braking=false
   for(const dialog of [pack,menu,mapDialog,$('help')])if(dialog.open)dialog.close()
   showGraphicsError(text,error)
 }
 function frame(now){
   if(graphicsFailed)return
   try{stepFrame(now)}catch(error){
     stopGraphics('Vykreslování bylo přerušeno.',error)
     return
   }
   if(!graphicsFailed)frameRequest=requestAnimationFrame(frame)
 }
 function stepFrame(now){""")
    p.replace("   requestAnimationFrame(frame);\n", "")
    p.replace(" if(gl.getError()!==gl.NO_ERROR)throw Error('Grafický ovladač nepřijal model.');", """ if(gl.getError()!==gl.NO_ERROR)throw Error('Grafický ovladač nepřijal model. Zkus obnovit hru s nižším profilem.');""")
    p.cut(" canvas.addEventListener('webglcontextlost'", '\n</script></body></html>', """ canvas.addEventListener('webglcontextlost',event=>{
  event.preventDefault()
  stopGraphics('Prohlížeč ukončil grafický kontext. Hru můžeš znovu načíst z poslední uložené pozice.')
 })
 $('loader').style.display='none'
 frameRequest=requestAnimationFrame(frame)
}
function showGraphicsError(text,error){
 if(error)console.error(error)
 const loader=$('loader'),description=document.createElement('p'),reload=document.createElement('button')
 description.textContent=text
 reload.textContent='Znovu načíst hru'
 reload.onclick=()=>location.reload()
 loader.replaceChildren(description,reload);loader.style.display='grid'
 reload.focus()
}
start().catch(e=>showGraphicsError(e.message||String(e),e));
""")
