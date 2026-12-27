const {chromium}=require('playwright'),assert=require('node:assert/strict')
const url=require('node:url').pathToFileURL
const path=require('node:path')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']})
 try{
 for(const name of ['V0771','V076_prochazka']){
 const page=await b.newPage({viewport:{width:1080,height:680},offline:true})
 const errors=[]
 page.on('pageerror',e=>{errors.push(e.message);console.log(String(e).slice(0,200))})
 page.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(0,240))})
 await page.addInitScript(()=>{
   let bytes=0
   const gl=WebGL2RenderingContext.prototype,upload=gl.bufferData
   gl.bufferData=function(a,b,...rest){if(b.byteLength)bytes+=b.byteLength;return upload.call(this,a,b,...rest)}
   window.report=()=>({ms:Math.round(performance.now()),heap:performance.memory?.usedJSHeapSize,bytes,stats:window.playStats})
 })
 await page.goto(url(path.resolve('Saved/Review/Strancice_'+name+'.html')).href)
 await page.locator('#loader').waitFor({state:'hidden',timeout:15000})
 const report=()=>page.evaluate(()=>window.report())
 console.log(name,await report())
 if(name==='V0771'){
   await page.waitForTimeout(1800)
   await page.screenshot({path:'Saved/Review/menu77.jpg'})
   await page.click('#resume')
   await page.selectOption('#place','0')
   await page.waitForFunction(()=>window.playStats?.pending===0&&window.playStats?.revision>10)
 }
 await page.waitForTimeout(1500)
 console.log('frame sample',await page.evaluate(async()=>{
    const start=performance.now()
    for(let i=0;i<30;i++){
      window.dispatchEvent(new Event('resize'))
      await new Promise(requestAnimationFrame)
    }
    return [30000/(performance.now()-start),window.report()]
 }))
 if(name==='V0771'){
 await page.selectOption('#place','17')
 await page.waitForFunction(()=>window.playStats?.revision>=8)
 await page.waitForTimeout(1400)
 await page.screenshot({path:'Saved/Review/spawn77.jpg'})
 await page.keyboard.press('e')
 await page.waitForFunction(()=>window.playStats.drivingNow,null,{timeout:5000})
 await page.keyboard.down('w')
 await page.waitForFunction(()=>window.playStats.speed>2)
 await page.keyboard.up('w')
 await page.screenshot({path:'Saved/Review/car77.jpg'})
 await page.keyboard.press('c')
 await page.keyboard.down('Space')
 await page.waitForFunction(()=>!window.playStats.speed)
 await page.keyboard.up('Space')
 await page.keyboard.press('Escape')
 await page.click('#store')
 console.log('saved',await page.textContent('#feedback'),await report())
 await page.click('#restart')
 await page.click('#pause')
 await page.click('#continue')
 await page.waitForFunction(()=>window.playStats.drivingNow)
 await page.keyboard.press('r')
 await page.keyboard.press('e')
 await page.waitForFunction(()=>!window.playStats.drivingNow)
 await page.selectOption('#place','10')
 await page.waitForFunction(()=>document.querySelector('#speed').textContent==='Lávka')
 await page.keyboard.press('m')
 await page.click('#map-dialog button[value=resume]')
 await page.setViewportSize({width:375,height:780})
 await page.click('#pause')
 await page.selectOption('#preset','0')
 await page.click('#restart')
 await page.click('#action')
 await page.waitForFunction(()=>window.playStats.drivingNow)
 await page.screenshot({path:'Saved/Review/mobile77.jpg'})
 }
 assert.equal(await page.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
 assert.deepEqual(errors,[])
 await page.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(String(e).slice(0,500));process.exitCode=1})
