const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url'),path=require('node:path')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--enable-gpu']})
 try{
  for(const name of (process.argv.length>2?process.argv.slice(2):['V08','V081'])){
   const p=await b.newPage({viewport:process.env.MATCH?{width:752,height:423}:{width:1366,height:768},offline:true})
   await p.addInitScript(()=>{
    window.draws=0
    const proto=WebGL2RenderingContext.prototype
    for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced']){
     const issue=proto[k]
     proto[k]=function(...args){window.draws++;return issue.apply(this,args)}
    }
   })
   let failure
   p.on('pageerror',e=>{failure=e})
   let warnings=0
   p.on('console',e=>{if(/INVALID|GL Error|WebGL:/.test(e.text())&&warnings++<4)console.warn(e.text().slice(-180))})
   await p.goto(pathToFileURL(path.resolve('Saved/Review/Strancice_'+name+'.html')).href)
   await p.locator('#loader').waitFor({state:'hidden',timeout:120000})
   const renderer=await p.evaluate(()=>{
    const gl=document.querySelector('#scene').getContext('webgl2')
    return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||gl.RENDERER)
   })
   console.log(name,renderer)
   if(!renderer||renderer.includes('SwiftShader'))throw Error('No accelerated WebGL')
   await p.uncheck('#adaptive')
   await p.click('#resume')
   const cases=process.env.STRANCICE_PERF_PLACES?.split(',').map(Number)||[0,11,26,32,35,27]
   for(const i of cases){
    await p.selectOption('#place',String(i))
    await p.evaluate(()=>document.activeElement.blur())
    await p.evaluate(async()=>{
     let settled=0
     for(let i=0;i<220&&settled<12;i++){
      await new Promise(r=>requestAnimationFrame(r))
      settled=window.playStats?.pending===0?settled+1:0
     }
    })
    await p.mouse.click(683,384)
    await p.waitForFunction(()=>document.pointerLockElement)
    const result=await p.evaluate(async()=>{
     const frame=()=>new Promise(r=>requestAnimationFrame(r)),times=[],cpu=[],scene=document.querySelector('#scene')
     const y=playStats.yaw
     for(let j=0;j<=140;j++){
      const now=await frame()
      scene.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,movementX:j%40<20?5:-5}))
      if(j===20)window.draws=0
      if(j>=20){times.push(now);cpu.push(playStats.drawMs)}
     }
     const durations=times.slice(1).map((v,i)=>v-times[i]).sort((a,b)=>a-b)
     return {draws:Math.round(window.draws/120),profile:playStats.profile,width:scene.width,height:scene.height,
      cpuMs:+(cpu.reduce((a,b)=>a+b,0)/cpu.length).toFixed(1),
      hz:+(120000/(times.at(-1)-times[0])).toFixed(1),p95ms:+durations[113].toFixed(1),
      rotation:+Math.abs(y-playStats.yaw).toFixed(3),pending:playStats.pending,gl:scene.getContext('webgl2').getError()}
    })
    console.log(name,i,JSON.stringify(result))
    if(failure)throw failure
    if(!result.rotation||result.gl)throw Error('Camera movement or GL error')
    await p.evaluate(()=>document.exitPointerLock())
    await p.waitForTimeout(500)
   }
   await p.close()
  }
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
