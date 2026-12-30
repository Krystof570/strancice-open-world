const assert=require('node:assert/strict')
const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined})
 try{
  for(const file of ['docs/v084-architecture/index.html',...process.argv.slice(2)]){
   const p=await b.newPage({offline:true})
   const errors=[]
   p.on('pageerror',err=>errors.push(err.message))
   await p.goto(pathToFileURL(path.resolve(file)).href)
   const result=await p.evaluate(async()=>{
    let checked=0
    const test=async()=>{
     const all=Array.from(document.images)
     if(all.length<2)throw Error('Missing comparison')
     for(const img of all){
      await img.decode()
      if(img.naturalWidth<300)throw Error(img.src)
      checked++
     }
    }
    const sel=document.getElementById('place')
    for(let i=0;i<sel.length;i++){
     sel.selectedIndex=i
     sel.dispatchEvent(new Event('change'))
     for(const id of ['pair','combined','local']){
      const k=document.getElementById(id)
      if(k.hidden)continue
      k.click();await test()
      for(const q of [...document.querySelectorAll('#more button')].slice(1)){
       q.click();await test()
      }
     }
    }
    return {views:sel.length,imagesChecked:checked}
   })
   assert.equal(result.views,25)
   assert.deepEqual(errors,[])
   console.log(file,result)
   await p.close()
  }
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
