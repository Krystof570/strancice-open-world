const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')

const review = 'Saved/Review'
const evidence = review+'/qa096'
const source = fs.readFileSync(review+'/Strancice_V095.html','utf8')
const game = fs.readFileSync(review+'/Strancice_V096.html','utf8')
const spec = page => page.split('const spec=',2)[1].split('\n',1)[0]
assert.equal(spec(game),spec(source),'The exported world data changed')
const mark = ' jump(0);quality(2);begin();'
assert.ok(game.includes(mark))
const page = game.replace(mark,`
 window.roadSignalTest=()=>{
  const q=signals.get(car)??noSignals
  const parts=[]
  lampBoxes(q,sim,false,(...args)=>parts.push(args))
  return {brake:q.brake,reverse:q.reverse,direction:q.direction,speed:car.v,parts}
 }
`+mark)

;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--enable-gpu']})
 try {
  const p=await browser.newPage({offline:true,viewport:{width:1024,height:690}})
  p.setDefaultTimeout(105000)
  let errors=[]
  p.on('pageerror',err=>errors.push(err.message))
  const uri='http://strancice.test/signals'
  await p.route(uri,r=>r.fulfill({body:page,contentType:'text/html; charset=utf-8'}))
  await p.goto(uri)
  await p.locator('#loader').waitFor({state:'hidden',timeout:145000})
  await p.uncheck('#adaptive')
  await p.selectOption('#preset','1')
  await p.click('#resume')
  await p.evaluate(()=>{
   const el=document.querySelector('#place')
   el.value='27'
   el.dispatchEvent(new Event('change'))
  })
  await p.waitForFunction(()=>playStats.id===27&&!playStats.pending)
  await p.keyboard.press('t')
  await p.waitForFunction(()=>playStats.drivingNow)
  await p.keyboard.press('u')
  await p.waitForFunction(()=>roadSignalTest().direction===-1)
  await p.waitForFunction(()=>roadSignalTest().parts.filter(a=>a[7]===63&&a[1]<0).length===2)
  await p.waitForFunction(()=>roadSignalTest().parts.every(a=>a[7]!==63))
  await p.keyboard.press('i')
  await p.waitForFunction(()=>roadSignalTest().direction===1)
  await p.waitForFunction(()=>roadSignalTest().parts.filter(a=>a[7]===63&&a[1]>0).length===2)
  await p.keyboard.press('b')
  await p.keyboard.down('Space')
  await p.waitForFunction(()=>{
   const parts=roadSignalTest().parts
   return parts.filter(a=>a[7]===62).length===2&&parts.filter(a=>a[7]===63).length===4
  })
  fs.mkdirSync(evidence,{recursive:true})
  await p.screenshot({path:evidence+'/auto-svetla.jpg',quality:92})
  await p.keyboard.up('Space')
  await p.keyboard.press('b')
  await p.waitForFunction(()=>!roadSignalTest().brake&&roadSignalTest().direction===0)
  await p.keyboard.down('w')
  await p.waitForFunction(()=>roadSignalTest().speed>2)
  await p.keyboard.up('w')
  await p.keyboard.down('Space')
  await p.waitForFunction(()=>roadSignalTest().brake&&Math.abs(roadSignalTest().speed)<.1)
  await p.keyboard.up('Space')
  await p.keyboard.down('s')
  await p.waitForFunction(()=>roadSignalTest().parts.filter(a=>a[7]===64).length===2)
  await p.keyboard.up('s')
  await p.keyboard.down('Space')
  await p.waitForFunction(()=>Math.abs(roadSignalTest().speed)<.1)
  await p.keyboard.up('Space')
  await p.keyboard.press('e')
  await p.waitForFunction(()=>!playStats.drivingNow)
  assert.equal(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
  assert.deepEqual(errors,[])
  console.log('PASS unchanged world data, live left and right indicators, hazard timing, brake, reverse lamps and vehicle exit')
 }finally{await browser.close()}
})().catch(err=>{console.error(err.message);process.exitCode=1})
