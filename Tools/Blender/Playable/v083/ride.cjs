// Accelerate timetable only, preserving every physics substep and real controls.
const {chromium}=require('playwright-core')
const {pathToFileURL}=require('url'),path=require('path'),fs=require('fs'),assert=require('node:assert/strict')
const temp=path.resolve('Saved/Review/test083.html'),dest='Saved/Review/qa83/V083/'
const html=fs.readFileSync('Saved/Review/Strancice_V083.html','utf8')
 .replace(/\n advance\(dt\)\r?\n if\(rider\)/, '\n for(let j=0;j<(window.mult||1);j++)advance(dt)\n if(rider)')
 .replace('function nearestDoor()',`window.atDoor=(i,j)=>{
    const [a,,b]=local(poses[i],unit.doors[i][j],-3.16)
    if(!onPlatform(a,b)||!clear(a,b)||blocked(a,b))throw Error('platform '+i+' '+j)
    x=a;s=b;dirty=true
  }
  function nearestDoor()`)
assert(html.includes('window.mult'))
fs.writeFileSync(temp,html)
fs.mkdirSync(dest,{recursive:true})
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:1080,height:656},offline:true}),errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.log(String(e.stack).slice(0,200))})
 p.setDefaultTimeout(90000)
 const key=k=>p.keyboard.press(k),wait=ms=>p.waitForTimeout(ms)
 const state=()=>p.evaluate(()=>playStats.rail)
 const show=async name=>{
  await wait(340)
  const r=await state()
  console.log(name,r.phase,r.dir,r.rider?.i,r.poses[1][0].toFixed(2),r.open,r.arms)
  assert.equal(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()),0)
  assert.deepEqual(errors,[])
  await p.screenshot({path:dest+name+'.jpg',quality:92})
 }
 await p.goto(pathToFileURL(temp).href)
 await p.locator('#loader').waitFor({state:'hidden'})
 await p.click('#resume')
 await p.waitForFunction(()=>window.playStats)
 await key('j');await wait(850)
 for(let i=0;i<3;i++)for(let j=0;j<2;j++){
  await p.evaluate(([i,j])=>atDoor(i,j),[i,j]);await wait(150)
  await key('e');await wait(250)
  const rider=(await state()).rider
  console.log('door',i,j,rider?.i,rider?.u);assert.equal(rider?.i,i)
  await key('e');await wait(220);assert(!(await state()).rider)
 }
 await key('j');await wait(400);await key('e');await show('dolni')
 const walk=async(k,fn)=>{
  await p.keyboard.down(k);await p.waitForFunction(fn,null,{timeout:16000});await p.keyboard.up(k)
 }
 await walk('w',()=>playStats.rail.rider.u> -2.65)
 await key('c');await show('sedadlo');assert((await state()).rider.seat)
 await key('c');await walk('w',()=>playStats.rail.rider.u>7.93)
 await show('schody')
 await key('q');await p.waitForFunction(()=>playStats.rail.rider.level===1)
 await show('patro')
 await key('q');await p.waitForFunction(()=>playStats.rail.rider.level===0)
 await key('g')
 await walk('w',()=>playStats.rail.rider.i===0&&playStats.rail.rider.u> -5.3)
 await show('motorovy')
 await walk('w',()=>playStats.rail.rider.u>9.2)
 await show('kabina')
 await key('e');await wait(120);assert((await state()).rider)
 await p.keyboard.down('Shift')
 await walk('s',()=>playStats.rail.rider.i===2&&playStats.rail.rider.u<6.9)
 await p.keyboard.up('Shift')
 await show('ridici')
 const fast=n=>p.evaluate(n=>window.mult=n,n)
 for(const dir of [1,-1]){
  const side=dir>0?'vychod':'zapad'
  if(dir<0){await key('k');await wait(400);await key('e');await wait(350);await key('g')}
  await fast(8)
  await p.waitForFunction(()=>playStats.rail.speed>2)
  assert.equal((await state()).dir,dir);assert.equal((await state()).open,0)
  if(dir>0){
   await p.waitForFunction(()=>playStats.rail.arms>.99)
   await show('jizda')
   await p.waitForFunction(()=>playStats.rail.arms===0)
  }
  await p.waitForFunction(()=>playStats.rail.phase==='turn')
  await show(side)
  await p.waitForFunction(()=>playStats.rail.phase==='in')
  assert.equal((await state()).dir,-dir)
  await p.waitForFunction(()=>playStats.rail.phase==='station'&&playStats.rail.open>.99)
  await fast(1)
  await key('e');await show('navrat-'+side);assert(!(await state()).rider)
 }
 await key('j');await wait(300);await key('e');await wait(280);await key('g');await wait(220);await key('e');await wait(250)
 await p.selectOption('#place','32');await p.evaluate(()=>document.activeElement.blur())
 await fast(5)
 await p.waitForFunction(()=>playStats.rail.poses[0][0]>1269)
 await fast(1);await show('prejezd');assert((await state()).arms>.95)
 console.log('PASS',errors)
 }finally{await b.close();fs.unlinkSync(temp)}
})().catch(err=>{console.error(err);process.exitCode=1})
