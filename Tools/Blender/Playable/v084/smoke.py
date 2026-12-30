"""Load the unmodified final HTML offline, change quality and take a seat on the S9."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    p=b.new_page(viewport={'width':512,'height':360})
    p.set_default_timeout(340000)
    errors=[]
    p.on('pageerror',lambda e: (errors.append(str(e)),print(e.stack,flush=True)))
    p.on('console',lambda msg:print(msg.text[:240],flush=True) if msg.type=='error' else None)
    body=Path(sys.argv[1]).read_bytes()
    from local import load_page
    load_page(p,body)
    p.locator('#loader').wait_for(state='hidden')
    print(p.title(),p.evaluate("""()=>{const g=document.querySelector('canvas#scene').getContext('webgl2');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}"""))
    wait=p.wait_for_function
    def check():
        assert not errors,errors
        assert p.evaluate("document.querySelector('#scene').getContext('webgl2').getError()")==0
    for level,w in [(0,'clear'),(1,'cloud'),(2,'fog'),(3,'wet'),(4,'rain')]:
        p.evaluate("""([level,w])=>{
          for(const [id,value] of [['preset',level],['weather',w]]){
            const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change'))
          }
          document.getElementById('resume').click()
        }""",[level,w])
        wait("a=>window.playStats?.profile===a[0]&&playStats.environment.weather===a[1]",arg=[level,w])
        if level>=3:
            n=p.evaluate('playStats.environment.blends')
            wait("n=>playStats.environment.blends>n",arg=n)
        check()
        print(level,w,p.evaluate('playStats.environment'))
        p.evaluate("document.getElementById('pause').click()")
    p.select_option('#preset','0')
    p.select_option('#weather','clear')
    p.click('#resume')
    p.keyboard.press('j')
    wait('playStats.id===70 && playStats.profile===0 && playStats.rail.hold<38')
    p.keyboard.press('F3')
    assert p.locator('#perf').is_visible()
    p.keyboard.press('e')
    wait('playStats.rail.rider!==null')
    p.keyboard.press('g')
    wait('playStats.rail.speed>.4')
    a=p.evaluate('playStats')
    wait('x=>Math.abs(playStats.position[0]-x)>1',arg=a['position'][0])
    c=p.evaluate('playStats')
    print('J E G',a['position'],c['position'],c['rail']['speed'],c['environment'])
    check()
    print('PASS offline / controls / five profiles / temporal / train')
    b.close()
