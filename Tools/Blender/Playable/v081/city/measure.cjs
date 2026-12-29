// Run separately from the other GPU tests. Never modify system volume.
const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:1366,height:768},offline:true})
 await p.addInitScript(()=>{
  const AC=window.AudioContext
  window.AudioContext=class extends AC{constructor(){super();window.testContext=this}}
  window.draws=window.instances=0
  for(const name of ['drawArrays','drawArraysInstanced','drawElements','drawElementsInstanced']){
   const proto=WebGL2RenderingContext.prototype,apply=proto[name]
   proto[name]=function(...args){
    draws++
    if(name==='drawArraysInstanced')instances+=args[3]
    return apply.apply(this,args)
   }
  }
 })
 const errors=[]
 p.on('pageerror',e=>errors.push(String(e)))
 p.setDefaultTimeout(105000)
 await p.goto(pathToFileURL(path.resolve('Saved/Review/Strancice_V081S9.html')).href)
 await p.locator('#loader').waitFor({state:'hidden'})
 await p.uncheck('#adaptive')
 await p.click('#resume')
 await p.waitForFunction(()=>window.playStats)
 async function measure(name){
  const res=await p.evaluate(async()=>{
   const frame=()=>new Promise(r=>requestAnimationFrame(r)),scene=document.querySelector('#scene')
   for(let j=0;j<20;j++)await frame()
   const first=await frame()
   window.instances=window.draws=0
   let last=first,interval=[]
   for(let j=0;j<120;j++){
    const t=await frame();interval.push(t-last);last=t
   }
   return {hz:+(120000/(last-first)).toFixed(1),draws:Math.round(draws/120),instances:Math.round(instances/120),
    p95ms:+interval.sort((a,b)=>a-b)[113].toFixed(1),profile:playStats.profile,width:scene.width,height:scene.height,
    audio:window.testContext?.state,phase:playStats.rail.phase,gl:scene.getContext('webgl2').getError()}
  })
  console.log(name,JSON.stringify(res));assert.equal(res.gl,0);assert.equal(res.profile,1)
 }
 await p.keyboard.press('j');await p.waitForFunction(()=>playStats.id===62&&playStats.pending===0)
 await measure('nastup')
 await p.keyboard.press('e');await p.waitForFunction(()=>playStats.rail.rider)
 await measure('interier')
 await p.keyboard.press('g');await p.waitForFunction(()=>playStats.rail.speed>3)
 await measure('pohyb')
 await p.keyboard.press('n');await p.waitForFunction(()=>playStats.rail.muted)
 await p.keyboard.press('n');await p.waitForFunction(()=>!playStats.rail.muted)
 assert.deepEqual(errors,[])
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
