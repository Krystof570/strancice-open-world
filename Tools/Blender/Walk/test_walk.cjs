// Run from the project root using Node and Playwright's Chromium.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
// Managed Chromium may block file URLs. Fulfill both standalone HTML files
// in the test itself so the browser remains offline in either mode.
const testOrigin='http://127.0.0.1:8765'
const photo=!!process.env.PHOTO
const shots=photo?9:14, stops=photo?17:10
const slides=photo?'Strancice_V076_porovnani.html':'Strancice_14_pohledu.html'
const game=photo?'Strancice_V076_prochazka.html':'Strancice_3D_prochazka.html'
const reviewPath=name=>path.resolve('Saved/Review',name)
const local=name=>process.env.WALK_TEST_HTTP
  ?testOrigin+'/'+encodeURIComponent(name)
  :pathToFileURL(reviewPath(name)).href
const frames = page => page.evaluate(() => new Promise(resolve =>
  requestAnimationFrame(() => requestAnimationFrame(() => resolve(true)))))

async function gallery(page) {
  await page.goto(local(slides))
  assert.equal(await page.locator('#shot option').count(),shots)
  await page.evaluate(v=>window.photo=v,photo)
  const seen = new Set()
  for (let i=0;i<shots;i++) {
    seen.add(await page.locator('#title').textContent())
    assert(await page.evaluate(async () => {
      await Promise.all([...document.images].map(img => img.decode()))
      return [...document.images].every(img => img.naturalWidth===(window.photo?1024:1280) && img.naturalHeight===(window.photo?576:720))
    }))
    await page.locator('#next').click()
  }
  assert.equal(seen.size,shots)
  assert.equal(await page.locator('#shot').inputValue(),'0')
  for (let x of [0,100,50]) {
    await page.locator('[data-pos="'+x+'"]').click()
    assert.equal(await page.locator('#divider').inputValue(),String(x))
  }
}

async function walk(page, mobile) {
  // Read the actual world-space camera passed to WebGL without a debug API in the HTML.
  await page.addInitScript(()=>{
    const gl=WebGL2RenderingContext.prototype, eyes=new WeakSet()
    const locate=gl.getUniformLocation, write=gl.uniform3fv
    gl.getUniformLocation=function(p,name) {
      const location=locate.call(this,p,name)
      if(name==='eye'&&location)eyes.add(location)
      return location
    }
    gl.uniform3fv=function(location,vector,...args) {
      if(eyes.has(location)) window.testEye=Array.from(vector)
      return write.call(this,location,vector,...args)
    }
  })
  await page.goto(local(game))
  await page.locator('#loader').waitFor({state:'hidden',timeout:45000})
  const shot = () => page.screenshot({clip:{x:125,y:150,width:125,height:270}})
  await frames(page)
  const before = await shot()
  const resolution=()=>page.locator('#scene').evaluate(c=>[c.width,c.height])
  const full=await resolution()
  const quality=page.locator('#quality')
  if(mobile)await quality.tap()
  else await quality.click()
  await frames(page)
  assert.equal(await quality.getAttribute('aria-pressed'),'true')
  assert((await resolution()).every((v,i)=>v<full[i]))
  if(mobile)await quality.tap()
  else await quality.click()
  await frames(page)
  assert.equal(await quality.getAttribute('aria-pressed'),'false')
  assert.deepEqual(await resolution(),full)
  if (mobile) {
    const session = await page.context().newCDPSession(page)
    const touch = (type,points) => session.send('Input.dispatchTouchEvent',{
      type, touchPoints:points.map(([x,y],id)=>({x,y,id}))
    })
    await touch('touchStart',[[75,630]])
    await touch('touchMove',[[75,595]])
    await frames(page)
    await frames(page)
    await touch('touchEnd',[])
    await frames(page)
    const after = await shot()
    assert(!before.equals(after))
    await touch('touchStart',[[200,375]])
    await touch('touchMove',[[115,370]])
    await touch('touchEnd',[])
    await frames(page)
    assert(!after.equals(await shot()))
    await page.locator('#mode').tap()
    await frames(page)
    assert.equal(await page.locator('#mode').textContent(),'Na zem')
    const old = await page.locator('#status').textContent()
    await touch('touchStart',[[140,270],[260,270]])
    await touch('touchMove',[[90,270],[320,270]])
    await touch('touchEnd',[])
    await frames(page)
    assert.notEqual(await page.locator('#status').textContent(),old)
    await page.locator('#home').tap()
    await frames(page)
    assert.equal(await page.locator('#mode').textContent(),'Nadhled')
    await page.locator('#map-open').tap()
    await page.locator('#destination').selectOption('2')
    assert.match(await page.locator('#trip').textContent(),/Nádraží/)
    await page.locator('#map-dialog').getByRole('button',{name:'Pokračovat'}).tap()
    assert.equal(await page.locator('#map-dialog').isVisible(),false)
  } else {
    await page.keyboard.down('w')
    await frames(page)
    await page.keyboard.up('w')
    await frames(page)
    assert(!before.equals(await shot()))
    await page.mouse.move(280,330)
    await page.mouse.down()
    await page.mouse.move(380,310)
    await page.mouse.up()
    await page.locator('#home').click()
    for (let i=1;i<=stops;i++) {
      await page.locator('#next').click()
      await frames(page)
      assert.equal(await page.locator('#place').inputValue(),String(i%stops))
    }
    await page.locator('#mode').click()
    await frames(page)
    assert.equal(await page.locator('#mode').textContent(),'Na zem')
    await page.locator('#mode').click()
    await frames(page)
    assert.equal(await page.locator('#mode').textContent(),'Nadhled')
    await page.locator('#info').click()
    await page.locator('#help button').click()
    await page.locator('#place').selectOption('1')
    await page.locator('#quality').click()
    await frames(page)
    await page.keyboard.press('m')
    const map=page.locator('#map-dialog')
    await map.waitFor()
    const savedEye=await page.evaluate(()=>window.testEye)
    await page.keyboard.down('w')
    await frames(page)
    await page.keyboard.up('w')
    assert.deepEqual(await page.evaluate(()=>window.testEye),savedEye)
    const mapView=page.locator('#map-view')
    const bounds=await mapView.boundingBox()
    await mapView.click({position:{x:(688.16-630)/426*bounds.width,y:(1108.85-(photo?732:804))/(photo?484:412)*bounds.height}})
    assert.equal(await page.locator('#destination').inputValue(),'4')
    assert.match(await page.locator('#trip').textContent(),/Škola od Revoluční.*vzdušnou čarou/)
    await page.locator('#save').click()
    assert.match(await page.locator('#save-status').textContent(),/uložena/)
    await page.screenshot({path:'Saved/Review/Strancice_mapa.png'})
    await page.keyboard.press('Escape')
    await page.locator('#place').selectOption('2')
    await frames(page)
    assert.notDeepEqual(await page.evaluate(()=>window.testEye),savedEye)
    await page.reload()
    await page.locator('#loader').waitFor({state:'hidden',timeout:45000})
    await page.locator('#map-open').click()
    await page.locator('#load').click()
    assert.match(await page.locator('#save-status').textContent(),/načtena/)
    assert.equal(await page.locator('#destination').inputValue(),'4')
    assert.equal(await page.locator('#quality').getAttribute('aria-pressed'),'true')
    assert.equal(await page.locator('#place').inputValue(),'1')
    await map.getByRole('button',{name:'Pokračovat'}).click()
    await frames(page)
    assert.deepEqual(await page.evaluate(()=>window.testEye),savedEye)
    await page.evaluate(()=>{
      const key=document.querySelectorAll('#place option').length===17?'strancice-walk-v076-save':'strancice-walk-v075-save'
      localStorage.setItem(key,JSON.stringify({...JSON.parse(localStorage.getItem(key)),x:0}))
    })
    await page.locator('#map-open').click()
    await page.locator('#load').click()
    assert.match(await page.locator('#save-status').textContent(),/není pro tuto mapu platná/)
    await map.getByRole('button',{name:'Pokračovat'}).click()
    await frames(page)
    assert.deepEqual(await page.evaluate(()=>window.testEye),savedEye)
    await page.screenshot({path:'Saved/Review/Strancice_hra.png'})
    await page.locator('#place').selectOption('4')
    await frames(page)
    const eye=await page.evaluate(()=>window.testEye)
    assert(Math.abs(eye[0]-688.16)<.001 && Math.abs(eye[2]-1108.85)<.001)
    await page.keyboard.down('Shift')
    await page.keyboard.down('w')
    try {
      await page.waitForFunction(()=>window.testEye[2]>1118,null,{timeout:45000})
    } finally {
      await page.keyboard.up('w')
      await page.keyboard.up('Shift')
    }
    // At 9 m south of the initial point the camera must be inside the open school lane.
    const [ex,,s]=await page.evaluate(()=>window.testEye)
    assert(Math.abs((ex-695.38406)*.897718-(s-1115.80785)*.440571+2.83)<.65)
    await page.keyboard.press('r')
    await frames(page)
    assert.deepEqual(await page.evaluate(()=>window.testEye),eye)
    if(photo){
      await page.selectOption('#place','10')
      await frames(page)
      const upper=await page.evaluate(()=>window.testEye)
      assert(Math.abs(upper[1]-(-7.55+1.72))<.001)
      await page.locator('#map-open').click()
      await page.locator('#save').click()
      await map.getByRole('button',{name:'Pokračovat'}).click()
      await page.selectOption('#place','16')
      await frames(page)
      assert.equal(await page.locator('#mode').textContent(),'Na zem')
      await page.locator('#map-open').click()
      await page.locator('#load').click()
      await map.getByRole('button',{name:'Pokračovat'}).click()
      await frames(page)
      assert.deepEqual(await page.evaluate(()=>window.testEye),upper)
    }
  }
  assert.equal(await page.locator('#scene').evaluate(c=>c.getContext('webgl2').getError()),0)
}
async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH,
    args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']})
  try {
    for (const width of [1120,375]) {
      const mobile = width<400
      const page = await browser.newPage({offline:true,viewport:{width,height:mobile?800:660},hasTouch:mobile})
      if(process.env.WALK_TEST_HTTP){
        for(const name of [slides,game]){
          await page.route(local(name),route=>route.fulfill({
            path:reviewPath(name),contentType:'text/html; charset=utf-8'
          }))
        }
      }
      const errors = []
      page.on('pageerror',err=>errors.push(err.message))
      for (const test of [gallery,walk]) {
        await test(page,mobile)
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
        assert.deepEqual(errors,[])
        console.log('PASS',test.name,width)
      }
      await page.close()
    }
  } finally {await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})

