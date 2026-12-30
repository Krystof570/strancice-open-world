const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs')
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
;(async()=>{
 fs.mkdirSync('Saved/Review/qa83/V083',{recursive:true})
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--enable-gpu']})
 try{
  const p=await b.newPage({viewport:{width:1080,height:680},offline:true})
  const errors=[]
  p.on('pageerror',e=>{if(errors.length<2){errors.push(e.message);console.error(e.message)}})
  p.setDefaultTimeout(45000)
  const stats=()=>p.evaluate(()=>window.playStats)
  await p.goto(pathToFileURL(path.resolve(process.argv[2]||'Saved/Review/Strancice_V083.html')).href)
  await p.locator('#loader').waitFor({state:'hidden'})
  await p.click('#resume')
  const results=[]
  for(const id of [32]){
   await p.selectOption('#place',String(id))
   await p.evaluate(()=>document.activeElement.blur())
   await p.waitForFunction(k=>playStats.id===k&&playStats.pending===0,id)
   const name=await p.locator('#place option:checked').innerText()
   await p.keyboard.press('t')
   console.log('Start',id)
   assert.deepEqual(errors,[])
   await p.waitForFunction(()=>playStats.drivingNow)
   const start=await stats()
   const trace=r=>console.log('Car',r.position,r.yaw,'gate',r.rail.warning,r.rail.arms,'NPC',r.districtCars.filter(([x,z])=>Math.hypot(x-1272,z-881)<40))
   trace(start)
   await p.keyboard.down('w')
   const run=await p.evaluate(async origin=>{
    let d=0,v=0,i=0
    const dist=()=>Math.hypot(playStats.position[0]-origin[0],playStats.position[1]-origin[1])
    for(;i<360;i++){
     await new Promise(r=>requestAnimationFrame(r))
     d=dist();v=Math.max(v,playStats.speed)
     if(d>13||v>1&&playStats.speed===0)break
    }
    return {d:+d.toFixed(2),speed:+(v*3.6).toFixed(1),frames:i}
   },start.position)
   await p.keyboard.up('w')
   trace(await stats())
   await p.screenshot({path:'Saved/Review/qa83/V083/car32.jpg',quality:92})
   await p.keyboard.down('Space')
   await p.waitForFunction(()=>playStats.speed<.1)
   await p.keyboard.up('Space')
   await p.keyboard.press('e')
   await p.waitForFunction(()=>!playStats.drivingNow)
   console.log(id,name,run.d,run.speed)
   results.push({id,name,...run})
  }
  if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(results,null,2))
  assert.equal(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
  assert.deepEqual(errors,[])
  assert(results.every(r=>r.d>=13))
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
