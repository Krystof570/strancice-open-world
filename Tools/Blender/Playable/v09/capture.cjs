// Only the camera and weather are fixed. The game draws every screenshot.
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {pathToFileURL}=require('node:url')
const cameras=require(process.env.STRANCICE_VIEWS?path.resolve(process.env.STRANCICE_VIEWS):'./views.json')
const [source,folder,...requested]=process.argv.slice(2)
const shots=requested.length?requested:Object.keys(cameras)
const file=path.resolve(source)
const start=' jump(0);quality(2);begin();'
const page=fs.readFileSync(file,'utf8')
assert.equal(page.split(start).length,2)
const test=page.replace(start,`
 window.referenceView=(camera,hour,weather,tier)=>{
   const [a,b,c,d,tilt,H]=camera
   x=a;s=b;deck=null;flight=H;yaw=Math.atan2(c-a,b-d);pitch=tilt
   quality(tier);environment.set(hour,weather,false);train.station();dirty=true
 };
 ${start}`)
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--enable-gpu']})
 try{
  const p=await b.newPage({offline:true,viewport:{width:1140,height:694}})
  const errors=[]
  p.setDefaultTimeout(105000)
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
  p.on('console',e=>{if(e.type()==='error')errors.push(e.text())})
  await p.route(pathToFileURL(file).href,route=>route.fulfill({contentType:'text/html; charset=utf-8',body:test}))
  await p.goto(pathToFileURL(file).href)
  await p.locator('#loader').waitFor({state:'hidden',timeout:150000})
  await p.uncheck('#adaptive')
  await p.click('#resume')
  await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'})
  fs.mkdirSync(folder,{recursive:true})
  const snap=async k=>{
   const [site,time]=k.split('-')
   const atmosphere={wet:[15.6,'wet',2],night:[21.1,'clear',2],rain:[15.6,'rain',3],ultra:[15.6,'clear',4]}[time]||[15.6,'clear',2]
   await p.evaluate(([camera,settings])=>referenceView(camera,...settings),[cameras[site].camera,atmosphere])
   await p.evaluate(async()=>{
    let stable=0
    for(let i=0;i<390&&stable<9;i++){
     await new Promise(r=>requestAnimationFrame(r))
     stable=i>3&&window.playStats?.pending===0?stable+1:0
    }
    if(stable<9)throw Error('World streaming did not settle')
   })
   const check=await p.evaluate(()=>[playStats.pending,document.querySelector('#scene').getContext('webgl2').getError()])
   assert.deepEqual(check,[0,0])
   assert.deepEqual(errors,[])
   await p.screenshot({path:path.join(folder,k+'.jpg'),quality:92})
   console.log(k,'OK')
  }
  for(const k of shots)await snap(k)
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
