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
   // View from above until the oncoming shuttle has left the bend.
   await p.keyboard.press('f')
   await p.waitForFunction(()=>playStats.districtCars.some(([x,z])=>x<1262&&x>1235&&z<860&&z>849))
   await p.keyboard.press('f')
   await p.keyboard.press('t')
   console.log('Start',id)
   assert.deepEqual(errors,[])
   await p.waitForFunction(()=>playStats.drivingNow)
   const start=await stats()
   const trace=r=>console.log('Car',r.position,r.yaw,'gate',r.rail.warning,r.rail.arms,'NPC',r.districtCars.filter(([x,z])=>Math.hypot(x-1272,z-881)<40))
   trace(start)
   const run=await p.evaluate(async origin=>{
    const route=[[1270,863],[1272.433,868.613],[1273.29,873.512],[1273.479,878.502],[1272.656,883.433],[1271.86,888.369],[1270.864,893.252],[1269.1,897.931],[1267.027,902.474],[1264.635,906.845]]
    const cx=z=>{
     let j=1;while(j<route.length-1&&route[j][1]<z)j++
     const [a,b]=route[j-1],[u,v]=route[j]
     return a+(z-b)*(u-a)/(v-b)
    }
    const held=new Set()
    function press(code,on){
     if(held.has(code)===on)return
     if(on)held.add(code);else held.delete(code)
     window.dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code,bubbles:true}))
    }
    let frames=0,speed=0,offset=0
    for(;frames<620;frames++){
     await new Promise(r=>requestAnimationFrame(r))
     const {position:[x,z],yaw,speed:v,rail}=playStats
     speed=Math.max(speed,v*3.6);offset=Math.max(offset,Math.abs(cx(z)-x))
     if(z>=898||rail.warning)break
     const angle=Math.atan2(cx(z+5)-x,-5)-yaw
     const diff=Math.atan2(Math.sin(angle),Math.cos(angle))
     press('KeyW',v<5.3);press('KeyD',diff>.063);press('KeyA',diff<-.063)
    }
    for(const k of held)press(k,false)
    const [x,z]=playStats.position
    return {d:+Math.hypot(x-origin[0],z-origin[1]).toFixed(2),speed:+speed.toFixed(1),frames,offset:+offset.toFixed(2),z}
   },start.position)
   trace(await stats())
   await p.screenshot({path:'Saved/Review/qa83/V083/through.jpg',quality:92})
   await p.keyboard.down('Space')
   await p.waitForFunction(()=>playStats.speed<.1)
   await p.keyboard.up('Space')
   await p.keyboard.press('e')
   await p.waitForFunction(()=>!playStats.drivingNow)
   console.log(id,name,run)
   results.push({id,name,...run})
  }
  if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(results,null,2))
  assert.equal(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
  assert.deepEqual(errors,[])
  assert(results.every(r=>r.z>=898&&r.offset<2.1))
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
