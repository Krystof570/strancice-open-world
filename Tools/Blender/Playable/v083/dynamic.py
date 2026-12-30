"""Instrumented WebGL milestones using the embedded service, with fixed simulation steps between renders."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
source=Path('Saved/Review/Strancice_V083.html').read_text('utf8')
source=source.replace('function jump(i){',"""window.control=(a,b,c,d,p,h)=>{
 x=a;s=b;deck=null;flight=h;yaw=Math.atan2(c-a,b-d);pitch=p;dirty=true
}
function jump(i){""")
source=source.replace('return {station,block,key,use,draw,step:stepTrain,',"""return window.controller={advance,station,block,key,use,draw,step:stepTrain,""")
source=source.replace('todo.slice(0,3)','todo.slice(0,999)').replace('4-pending','100-pending')
source=source.replace('stream(span);streamLand(span)','stream(span);streamLand(span);if(pending||landRevision){dirty=true;return}')
source=source.replace('if(dirty)draw();','if(dirty&&(!window.once||window.take))draw();')
source=source.replace(';showGate(ex',';window.once=true;window.take=false;window.done=true;showGate(ex')
source=source.replace('train.step(dt,a,b,rate);','train.step(0,0,0,0);')
with sync_playwright() as pp:
    browser=pp.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=browser.new_page(offline=True,viewport={'width':1050,'height':614})
    page.set_default_timeout(180000)
    errors=[]
    page.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack,flush=True)))
    page.route('http://localhost:3088/',lambda route:route.fulfill(body=source,content_type='text/html'))
    page.goto('http://localhost:3088/')
    page.locator('#loader').wait_for(state='hidden')
    page.click('#restart')
    page.wait_for_function('window.playStats')
    def snap(name):
        page.evaluate('()=>{window.done=false;window.take=true;window.dispatchEvent(new Event("resize"))}')
        page.wait_for_function('window.done')
        page.screenshot(path='Saved/Review/'+name+'.jpg',quality=94)
        print(name,page.evaluate('()=>{let {speed,arms,phase,dir,open,rider}=controller.stats();return {speed,arms,phase,dir,open,rider}}'),flush=True)
        assert page.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
    key=page.keyboard.press
    key('j')
    key('e')
    assert page.evaluate('controller.inside')
    key('g')
    page.evaluate('()=>{for(let i=0;i<800;i++)controller.step(.025,0,0,0)}')
    assert page.evaluate('controller.stats().speed>10')
    key('e')
    assert page.evaluate('controller.inside')
    snap('cesta')
    page.evaluate('()=>{for(let i=0;i<8000;i++){controller.step(.025,0,0,0);if(controller.stats().open>.99)break}}')
    key('e')
    assert not page.evaluate('controller.inside')
    print('PASS return & exit',flush=True)
    page.evaluate('()=>{controller.station();control(1271,865,1273,881,-.05,0);for(let i=0;i<4000&&controller.stats().poses[0][0]<1268;i++)controller.advance(.025)}')
    assert page.evaluate('controller.stats().arms===1')
    snap('zavory')
    page.evaluate('control(1260,899,1278,882,-.21,6)')
    snap('prujezd')
    assert not errors,errors
    browser.close()
