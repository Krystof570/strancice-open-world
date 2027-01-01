"""Exercise the shipped game through its controls and sample resource growth."""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright
from bench import HERE,browser_for,load_page,proc

@contextmanager
def serve_web(page, folder):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            name=self.path.split('?')[0].lstrip('/') or 'index.html'
            if name not in files:
                self.send_error(404)
                return
            raw=files[name]
            compressed=name.endswith('.js') and 'gzip' in self.headers.get('Accept-Encoding','')
            if compressed:
                raw=files[name+'.gz']
            self.send_response(200)
            self.send_header('Content-Type','text/javascript; charset=utf-8' if name.endswith('.js') else 'text/html; charset=utf-8')
            if compressed:
                self.send_header('Content-Encoding','gzip')
                self.send_header('Vary','Accept-Encoding')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers();self.wfile.write(raw)
        def log_message(self,*args):pass
    files={p.name:p.read_bytes() for p in folder.iterdir() if p.name=='index.html' or p.name.endswith(('.js','.js.gz'))}
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        url='http://127.0.0.1:%s/'%server.server_port
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        responses=[]
        page.on('response',lambda r:responses.append((r.url,r.status,r.headers.get('content-encoding'))))
        try:
            page.goto(url)
            yield responses
        finally:
            server.shutdown()

def set_control(page,id,value):
    page.evaluate("""([id,value])=>{
      const control=document.getElementById(id);
      if(control.type==='checkbox')control.checked=value;
      else control.value=value;
      control.dispatchEvent(new Event('change'));
    }""",[id,value])

def test(page, report, seconds, client):
    click=lambda id:page.evaluate("id=>document.getElementById(id).click()",id)
    wait=page.wait_for_function
    snapshot=lambda:page.evaluate("""()=>({state:playStats.position, profile:playStats.profile,
        heap:performance.memory?.usedJSHeapSize??null,...sceneProbe.memory(),
        land:playStats.land,tiles:playStats.tiles,pending:playStats.pending})""")
    wait('document.querySelector("#loader").style.display==="none"')
    assert page.locator('#place option').count()==79
    set_control(page,'adaptive',False)
    set_control(page,'resolution','.5')
    set_control(page,'shadow-detail','.5')
    set_control(page,'screen-reflections',False)
    set_control(page,'frame-limit','30')
    set_control(page,'view-distance','.7')
    click('resume')
    for level in [0,1,2,3,4,0]:
        set_control(page,'preset',str(level))
        wait('level=>playStats.profile===level',arg=level)
        assert page.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
        assert page.evaluate('playStats.environment.shadowSize')==[384,512,768,1024,2048][level]
        print('Profile OK',level,flush=True)
    page.set_viewport_size({'width':384,'height':650})
    wait('playStats.raster[1] > playStats.raster[0]')
    page.set_viewport_size({'width':524,'height':336})
    wait('playStats.raster[0] > playStats.raster[1]')
    click('pause')
    if page.locator('#fullscreen').is_visible():
        page.locator('#fullscreen').click()
        wait('document.fullscreenElement || document.querySelector("#feedback").textContent.includes("nepovolil")')
        if page.evaluate('!!document.fullscreenElement'):
            wait('document.querySelector("#fullscreen").textContent.includes("Ukončit")')
            page.locator('#fullscreen').click()
            wait('!document.fullscreenElement')
            report['fullscreen']='entered and exited'
        else:
            report['fullscreen']='browser denied, in-game feedback displayed'
    click('resume')
    print('Viewport and fullscreen OK',flush=True)
    def jump(i):
        set_control(page,'place',str(i))
        wait('i=>playStats.id===i',arg=i)
    jump(77)
    page.keyboard.press('e')
    page.locator('#market').wait_for()
    click('buy4')
    assert page.locator('#packCash').inner_text()=='241 Kč'
    click('packClose')
    click('pause');click('store')
    assert 'uložena' in page.locator('#feedback').inner_text()
    stored=page.evaluate("localStorage.getItem('strancice-play-v094')")
    for sample in ['{','{"version":33}','[]','null']:
        page.evaluate("s=>localStorage.setItem('strancice-play-v094',s)",sample)
        click('continue')
        assert page.locator('#start').is_visible()
    for field in ['deck','car','pocket']:
        page.evaluate("""([stored,field])=>{
         const s=JSON.parse(stored);s[field]={bad:true};localStorage.setItem('strancice-play-v094',JSON.stringify(s))
        }""",[stored,field])
        click('continue')
        assert page.locator('#start').is_visible()
    for _ in range(6):
        page.evaluate("s=>localStorage.setItem('strancice-play-v094',s)",stored)
        click('continue')
        assert not page.locator('#start').is_visible()
        click('pause')
    click('resume')
    page.keyboard.press('p')
    assert page.locator('#packCash').inner_text()=='241 Kč'
    click('eat4');click('packClose')
    print('Save, inventory and six reloads OK',flush=True)
    jump(73)
    yaw=page.evaluate('playStats.yaw')
    scene=page.locator('#scene')
    scene.click(position={'x':377,'y':205})
    page.wait_for_timeout(500)
    locked=page.evaluate('document.pointerLockElement===document.querySelector("#scene")')
    if locked:
        page.mouse.move(405,210)
        wait('old=>Math.abs(playStats.yaw-old)>.01',arg=yaw)
        page.evaluate('document.exitPointerLock()')
        wait('!playStats.mouseLocked')
    # This branch intentionally emulates an unsupported pointer lock request.
    page.evaluate('()=>{document.querySelector("#scene").requestPointerLock=()=>Promise.reject(Error("Unavailable"))}')
    yaw=page.evaluate('playStats.yaw')
    page.mouse.move(378,204);page.mouse.down();page.mouse.move(445,211);page.mouse.up()
    wait('old=>Math.abs(playStats.yaw-old)>.01',arg=yaw)
    report['pointer_lock']={'accepted':locked,'drag_fallback':True}
    print('Pointer lock',locked,'and drag fallback OK',flush=True)
    page.keyboard.press('j');wait('playStats.id===70')
    page.keyboard.press('e');wait('playStats.rail.rider!==null')
    page.keyboard.press('g');wait('playStats.rail.speed>.4')
    print('S9 boarded and departed',flush=True)

    # Restart into each scenario using the game's own controls. Record the same
    # centre after every loop, with a second series during streaming.
    click('pause');click('restart')
    report['soak']=[]
    deadline=time.monotonic()+seconds
    sequence=[73,78,70,76,15,32,73]
    lap=0
    while lap==0 or time.monotonic()<deadline:
        lap+=1
        for location in sequence:
            jump(location)
            page.wait_for_timeout(530)
            report['soak'].append(dict(location=location, sample=snapshot(), clk=time.monotonic(),
                                       processes=proc(client) if location==73 else {}))
            assert page.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
    report['laps']=lap
    report['loss_event']=page.evaluate("""()=>{
      const canvas=document.querySelector('#scene'),gl=canvas.getContext('webgl2');
      const ext=gl.getExtension('WEBGL_lose_context');
      if(!ext)return false;
      ext.loseContext();return true
    }""")
    if report['loss_event']:
        page.locator('#loader').get_by_text('Znovu načíst hru').wait_for()
        assert 'ukončil grafický kontext' in page.locator('#loader').inner_text()
    print('Soak loops',lap,'samples',len(report['soak']),'context loss',report['loss_event'],flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('report',type=Path)
    parser.add_argument('--web',type=Path)
    parser.add_argument('--seconds',type=int,default=120)
    parser.add_argument('--engine',choices=['chromium','firefox'],default='chromium')
    parser.add_argument('--browser')
    parser.add_argument('--channel')
    parser.add_argument('--software',action='store_true')
    parser.add_argument('--headed',action='store_true')
    args=parser.parse_args()
    with sync_playwright() as pw:
        browser=browser_for(pw,args)
        report={'browser':browser.version,'engine':args.engine,'errors':[]}
        client=browser.new_browser_cdp_session() if args.engine=='chromium' else None
        page=browser.new_page(viewport={'width':524,'height':336})
        page.set_default_timeout(85_000)
        page.add_init_script(path=str(HERE/'probe.js'))
        page.on('pageerror',lambda e:report['errors'].append(str(e)))
        page.on('console',lambda msg:report['errors'].append(msg.text) if msg.type=='error' and 'CONTEXT_LOST_WEBGL' not in msg.text else None)
        try:
            if args.web:
                with serve_web(page,args.web) as resources:
                    page.locator('#loader').wait_for(state='hidden')
                    assert any(status==200 and coding=='gzip' for _,status,coding in resources),resources
                    page.context.set_offline(True)
                    report['web_responses']=[(status,coding) for _,status,coding in resources]
                    test(page,report,args.seconds,client)
            else:
                load_page(page,args.game.read_bytes())
                test(page,report,args.seconds,client)
            assert not report['errors'],report['errors']
            report['status']='PASS'
        finally:
            args.report.write_text(json.dumps(report,indent=2),encoding="utf-8")
if __name__=='__main__':
    main()
