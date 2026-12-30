const fs=require('fs'),path=require('path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('url')
const views={
 platform:[963,875,980,879,.05],approach:[1007,874.4,987,879,.055],
 platform2:[947,858.4,922,858,.019],track:[975,871.6,935,868,-.21],
 station:[935,902,923,869,-.54,24],south:[893,886.8,913,886,-.155],
 bus:[938.3,848.5,917,850,-.11],road:[1015.93,850.27,1057,851,-.06],
 gates:[1270,863,1273,889,-.05],square:[919,968,925,957,-.156],
 alley:[915,938,905,925,-.07],west:[173,569,173,610,-.095],
 d1:[274,1766,263,1817,-.064],east:[1340,921,1273,881,-.45,25],
 fence:[1223,815.5,1180,824,-.02],school:[1396,1017,1413,1021,.06],
 park:[947.1,716,953,699,-.06],southwest:[322,1834,263,1798,-.38,29],
 bore:[1975,1246,1961,1268,.04],spur:[1039,893,1055,890,-.15],
 industry:[602,574,628,600,-.09],estate:[1014,1573,1024,1557,.04],
 north:[950,575,939,660,-.27,18],wood:[1502,1120,1467,1088,-.55,32],
 trackWest:[712,875,748,856,-.36,20],pond:[1355,805,1362,828,-.27,9],
 civic:[894,889,918,906,-.25,12],hall:[817,920,840,934,-.41,17],primary:[684,1084,726,1148,-.52,43]
}
const ver=process.argv[2]||'V083',src=path.resolve('Saved/Review/Strancice_'+ver+'.html')
const dest=process.env.QA_OUTPUT||'Saved/Review/qa83/'+ver
fs.mkdirSync(dest,{recursive:true})
const page=fs.readFileSync(src,'utf8').replace(' jump(0);quality(1);begin();',`
 window.observer=(a,b,c,d,tilt,h=0)=>{
  x=a;s=b;deck=null;flight=h;yaw=Math.atan2(c-a,b-d);pitch=tilt;dirty=true
 }
 jump(0);quality(1);begin();`)
const temp=src+'.view.html'
fs.writeFileSync(temp,page)
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-gpu']})
 try{
 const p=await b.newPage({offline:true,viewport:{width:1140,height:694}})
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
 for(const k of process.argv.length>3?process.argv.slice(3):Object.keys(views)){
  if(ver==='V083'&&['platform','approach','station','track'].includes(k))await p.keyboard.press('j')
  await p.evaluate(q=>window.observer(...q),views[k])
  await p.evaluate(async()=>{for(let i=0,n=0;i<200&&n<6;i++){await new Promise(r=>requestAnimationFrame(r));n=playStats.pending===0?n+1:0}})
  if(errors.length)throw Error(errors[0])
  if(await p.evaluate(()=>document.querySelector('#scene').getContext('webgl2').getError()||playStats.pending))throw Error(k)
  await p.screenshot({path:dest+'/'+k+'.jpg',quality:92});console.log(ver,k)
 }
 }finally{await b.close();fs.unlinkSync(temp)}
})().catch(err=>{console.error(err);process.exitCode=1})
