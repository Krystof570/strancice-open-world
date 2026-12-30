const fs=require('fs'),path=require('path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('url')
const views={
 lotN:[1097,844,1062,836,-.32,8],lotS:[1117,902,1067,891,-.35,12],school:[1396,1017,1411,1020,.155],garage:[1396,1021,1388,1018,.04],
 estate:[1014,1573,1024,1557,.14],row:[987,1553,1020,1554,.106],
 green:[1196,820,1210,825,.09],station:[898,878,887,886,-.14,6],
 alley:[867,899,867,884,.14],civic:[894,889,918,906,-.25,12],
 park:[947.1,716,953,699,-.06],square:[921,968,934,960,.163],south:[948,983,945,994,.48],parking:[722,1102,740,1119,-.17,3],wall:[812,991,834,999,.017],northgate:[1400,1005,1413,1010,-.045],passage:[867.34,895.24,867.43,885,.17],platform:[888.91,881.56,878.7,884,.038],steps:[883.22,880.78,882.28,884.61,.145],
 hall:[817,920,840,934,-.41,17],primary:[684,1084,726,1148,-.52,43],
 west:[173,569,173,610,-.095],birch:[1090,1248,1168,1207,-.09],
 industry:[602,574,628,600,-.09],village:[879,1024,894,1016,.04]
}
const ver=process.argv[2]||'V084A',src=path.resolve('Saved/Review/Strancice_'+ver+'.html')
const allZones=process.argv.includes('--zones')
const dest=allZones?'Saved/Review/qa84/zones':process.env.QA_OUTPUT||'Saved/Review/qa84/'+ver
const zones={}
if(allZones){
 const {region}=JSON.parse(fs.readFileSync(src,'utf8').split('const spec=')[1].split(';')[0])
 for(let i=0;i<64;i++){
  const x=i%8*252+126,z=(i>>3)*252+126
  let a=x,b=z,score=Infinity,dx=0,dz=-1
  for(const [p,q,name,k] of region.lines){
   const mx=(p[0]+q[0])/2,mz=(p[1]+q[1])/2
   if(Math.abs(x-mx)>106||Math.abs(z-mz)>106)continue
   const cost=Math.hypot(x-mx,z-mz)+(!name?16:0)+(k==='track'?24:0)
   if(cost>=score)continue
   score=cost;a=mx;b=mz
   const angle=Math.atan2(q[1]-p[1],q[0]-p[0])+.45
   dx=Math.cos(angle);dz=Math.sin(angle)
  }
  if(a-dx*51<5||a-dx*51>2011||b-dz*51<5||b-dz*51>2011){dx*=-1;dz*=-1}
  zones['ABCDEFGH'[i%8]+(1+(i>>3))]=[a-dx*51,b-dz*51,a,b,-.62,35]
 }
}
fs.mkdirSync(dest,{recursive:true})
const start=ver==='V084_combined'?' jump(0);quality(2);begin();':' jump(0);quality(1);begin();'
const page=fs.readFileSync(src,'utf8').replace(start,`
 window.observer=(a,b,c,d,tilt,h=0)=>{
  x=a;s=b;deck=null;flight=h;yaw=Math.atan2(c-a,b-d);pitch=tilt;dirty=true
 }
 ${start}`)
const temp=src+'.view.html'
fs.writeFileSync(temp,page)
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-gpu']})
 try{
 const p=await b.newPage({offline:true,viewport:allZones?{width:800,height:480}:{width:1140,height:694}})
 const errors=[]
 p.setDefaultTimeout(75000)
 p.on('pageerror',e=>{errors.push(e.message);console.log(String(e.stack).slice(0,280))})
 p.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(-300))})
 await p.goto(pathToFileURL(temp).href)
 await p.waitForTimeout(3600)
 console.log(await p.locator('#loader').textContent())
 await p.locator('#loader').waitFor({state:'hidden'})
 await p.click('#resume')
 await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'})
 for(const k of allZones?Object.keys(zones):process.argv.length>3?process.argv.slice(3):Object.keys(views)){

  await p.evaluate(q=>window.observer(...q),allZones?zones[k]:views[k])
  await p.evaluate(async()=>{for(let i=0,n=0;i<200&&n<6;i++){await new Promise(r=>requestAnimationFrame(r));n=playStats.pending===0?n+1:0}})
  if(errors.length)throw Error(errors[0])
  if(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()||playStats.pending))throw Error(k)
  await p.screenshot({path:dest+'/'+k+'.jpg',quality:allZones?83:92});console.log(ver,k)
 }
 }finally{await b.close();fs.unlinkSync(temp)}
})().catch(err=>{console.error(err);process.exitCode=1})
