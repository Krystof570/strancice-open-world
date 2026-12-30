// The unmodified offline page. Real time lift cycles and repeated land streaming.
const {chromium}=require('playwright-core')
const {pathToFileURL}=require('url'),path=require('path'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-gpu']})
 try{
  const p=await b.newPage({offline:true,viewport:{width:960,height:600}})
  const start=Date.now(),errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.setDefaultTimeout(75000)
  await p.goto(pathToFileURL(path.resolve('Saved/Review/Strancice_V083.html')).href)
  await p.locator('#loader').waitFor({state:'hidden'})
  await p.click('#resume')
  const go=async i=>{
   await p.selectOption('#place',String(i))
   await p.evaluate(()=>document.activeElement.blur())
   await p.waitForFunction(i=>playStats.id===i&&!playStats.pending,i)
  }
  for(let i=0;i<4;i++){
   await go(18+2*i)
   for(const top of [true,false]){
    await p.keyboard.press('v')
    await p.waitForFunction(i=>playStats.lift===i,i)
    await p.waitForFunction(t=>playStats.lift===null&&playStats.deck===(t?-7.55:null),top)
   }
   console.log('Lift',i+1,'up/down OK')
  }
  for(const [id,d] of [[10,10],[27,3],[31,3],[26,3]]){
   await go(id)
   const pos=await p.evaluate(()=>playStats.position)
   await p.keyboard.down('w')
   try{await p.waitForFunction(([a,b,d])=>Math.hypot(playStats.position[0]-a,playStats.position[1]-b)>d,[...pos,d],{timeout:10000})}
   finally{await p.keyboard.up('w')}
   if(id===10)assert.equal(await p.evaluate(()=>playStats.deck),-7.55)
   console.log('Walk',id,d,'m OK')
  }
  const places=await p.locator('#place option').count()
  const mb=[]
  for(let j=0;j<2;j++){
   for(let i=0;i<places;i++)await go(i)
   const result=await p.evaluate(()=>[playStats.landBytes+playStats.bytes,document.querySelector('#scene').getContext('webgl2').getError()])
   mb.push(+(result[0]/1048576).toFixed(2))
   assert.equal(result[1],0)
   console.log('Round',j+1,places,'loaded',mb.at(-1),'MiB tracked')
  }
  assert.deepEqual(errors,[])
  console.log('PASS',Math.round((Date.now()-start)/1000),'seconds')
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
