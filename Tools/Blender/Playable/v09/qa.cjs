// Browser checks on the distributable HTML, with hardware acceleration by default.
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const source=path.resolve(process.argv[2]||'Saved/Review/Strancice_V09_RC.html')

;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--enable-gpu']})
 try{
  const p=await b.newPage({offline:true,viewport:{width:960,height:600}})
  p.setDefaultTimeout(75000)
  const errors=[]
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
  await p.goto(pathToFileURL(source).href)
  await p.locator('#loader').waitFor({state:'hidden',timeout:150000})
  const stats=()=>p.evaluate(()=>playStats)
  const check=async()=>{
   assert.deepEqual(errors,[])
   assert.equal(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
  }
  await p.uncheck('#adaptive')
  for(const [level,weather,hour] of [[0,'clear',14],[1,'cloud',16],[2,'fog',8],[3,'wet',21],[4,'rain',18]]){
   await p.selectOption('#preset',String(level))
   await p.selectOption('#weather',weather)
   await p.uncheck('#cycle')
   await p.locator('#hour').evaluate((e,h)=>{e.value=h;e.dispatchEvent(new Event('input'))},hour)
   await p.click('#resume')
   await p.waitForFunction(([q,w])=>playStats.profile===q&&playStats.environment.weather===w&&!playStats.pending,[level,weather])
   if(level>=3){
    const {environment:{blends}}=await stats()
    await p.waitForFunction(n=>playStats.environment.blends>n,blends)
   }
   await check()
   const s=await stats()
   const gl=await p.evaluate(()=>{const c=document.querySelector('#scene'),g=c.getContext('webgl2');return {renderer:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),canvas:[c.width,c.height]}})
   console.log(JSON.stringify({profile:level,weather,...gl,environment:s.environment}))
   await p.keyboard.press('Escape')
   await p.locator('#resume').waitFor({state:'visible'})
  }
  await p.selectOption('#preset','0')
  await p.selectOption('#weather','wet')
  await p.click('#store')
  await p.selectOption('#weather','clear')
  await p.click('#continue')
  await p.waitForFunction(()=>playStats.profile===0&&playStats.environment.weather==='wet')
  const go=async i=>{
   await p.selectOption('#place',String(i))
   await p.evaluate(()=>document.activeElement.blur())
   await p.waitForFunction(i=>playStats.id===i&&!playStats.pending,i)
  }
  await go(26)
  const before=await stats()
  await p.keyboard.down('w')
  try{await p.waitForFunction(q=>Math.hypot(playStats.position[0]-q[0],playStats.position[1]-q[1])>2,before.position)}
  finally{await p.keyboard.up('w')}
  const scene=p.locator('#scene')
  await scene.click({position:{x:400,y:310}})
  await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('#scene'))
  await scene.evaluate(e=>e.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,movementX:83,movementY:-22})))
  await p.waitForFunction(y=>Math.abs(playStats.yaw-y)>.1,before.yaw)
  await p.evaluate(()=>document.exitPointerLock())
  await p.keyboard.press('m')
  const map=p.locator('#map-view')
  await map.waitFor()
  assert.deepEqual(await map.evaluate(e=>[e.width,e.height]),[1008,1008])
  const bounds=await map.boundingBox()
  await map.click({position:{x:bounds.width*601/2016,y:bounds.height*573/2016}})
  assert.equal(await p.inputValue('#destination'),'27')
  await p.keyboard.press('Escape')
  const npc=await stats()
  console.log('PASS weather and profile persistence, walking, mouse, map',npc.position)
  await check()
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
