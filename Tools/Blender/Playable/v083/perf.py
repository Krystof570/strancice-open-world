"""Measure the unmodified final offline release, using a local in-memory route."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import statistics
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    p=browser.new_page(offline=True,viewport={'width':960,'height':600})
    p.set_default_timeout(300000)
    errors=[]
    p.on('pageerror',lambda e: (errors.append(str(e)),print(e.stack,flush=True)))
    body=Path('Saved/Review/Strancice_V083.html').read_bytes()
    p.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=body))
    p.goto('http://localhost:3088/')
    p.locator('#loader').wait_for(state='hidden')
    p.select_option('#preset','0')
    p.click('#restart')
    p.wait_for_function('window.playStats?.profile===0')
    p.keyboard.press('j')
    p.wait_for_function('playStats.id===70 && playStats.rail.hold<36 && playStats.pending===0 && playStats.land>12')
    p.keyboard.press('F3')
    assert p.locator('#perf').is_visible()
    print('Renderer',p.evaluate('()=>{const gl=document.querySelector("#scene").getContext("webgl2");return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}'),flush=True)
    stats=p.evaluate('''()=>new Promise(done=>{
      const s=[]
      function read(){
        const {frameMs,drawMs,bytes,landBytes,instances,tiles,land,pending}=playStats
        s.push([frameMs,drawMs,(bytes+landBytes)/1048576,instances,tiles,land,pending])
        if(s.length===16)done(s);else requestAnimationFrame(read)
      }
      requestAnimationFrame(read)
    })''')
    print('frame ms / draw CPU ms / MiB / instances / chunks / tiles / pending')
    print(stats)
    ms,cpu,*_=zip(*stats[1:])
    print('FPS',1000/statistics.mean(ms),'p50 ms',statistics.median(ms),'CPU p50 ms',statistics.median(cpu),flush=True)
    p.keyboard.press('e')
    p.wait_for_function('playStats.rail.rider!==null')
    p.keyboard.press('e')
    p.wait_for_function('playStats.rail.rider===null')
    assert p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
    assert not errors,errors
    print('PASS J F3 E E in final HTML')
    browser.close()
