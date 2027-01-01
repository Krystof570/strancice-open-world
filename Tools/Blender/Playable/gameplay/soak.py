"""Offline smoke and repeated room switching on the shipped, unmodified game."""
import argparse
import json
from pathlib import Path
import sys
import time
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v084'))
from local import load_page

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('game',type=Path)
p.add_argument('results',type=Path)
p.add_argument('--seconds',type=int,default=80)
args=p.parse_args()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=browser.new_page(viewport={'width':605,'height':414})
    page.set_default_timeout(85_000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    page.add_init_script(path=str(HERE.parent/'performance'/'probe.js'))
    load_page(page,args.game.read_bytes())
    page.locator('#loader').wait_for(state='hidden')
    def setting(key,value):
        page.evaluate("""([id,value])=>{const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change'))}""",[key,value])
    setting('resolution','.5')
    page.evaluate("document.getElementById('resume').click()")
    for q in (0,1,2,3,4,0):
        setting('preset',str(q))
        page.wait_for_function('q=>window.playStats?.profile===q',arg=q)
    result={'build':args.game.name,'browser':browser.version,'profiles':5,'errors':errors,'samples':[]}
    def jump(i):
        setting('place',str(i))
        page.wait_for_function('i=>playStats.id===i',arg=i)
    start=time.monotonic()
    count=0
    while count==0 or time.monotonic()-start<args.seconds:
        count+=1
        for position,room in [(78,'shop'),(79,'station')]:
            jump(position)
            page.keyboard.press('e')
            page.wait_for_function('id=>playStats.insideRoom?.id===id',arg=room)
            if count==1 and room=='station':
                page.set_viewport_size({'width':384,'height':610})
                page.keyboard.press('p')
                page.locator('#market').wait_for()
                assert page.evaluate('document.querySelector("#market").scrollWidth<=document.querySelector("#market").clientWidth')
                page.keyboard.press('Escape')
                page.set_viewport_size({'width':605,'height':414})
            page.evaluate("document.getElementById('pause').click()")
            page.evaluate("document.getElementById('store').click()")
            assert 'uložena' in page.locator('#feedback').inner_text()
            page.evaluate("document.getElementById('continue').click()")
            page.wait_for_function('id=>playStats.insideRoom?.id===id',arg=room)
            # Turn in place with a real drag when Pointer Lock is unavailable.
            page.evaluate('()=>{document.querySelector("#scene").requestPointerLock=()=>Promise.reject(Error("offline input fixture"))}')
            for _ in range(4):
                page.mouse.move(135,213)
                page.mouse.down()
                page.mouse.move(397,213)
                page.mouse.up()
            page.wait_for_function('Math.abs(Math.abs(playStats.yaw)-Math.PI)<.28')
            page.keyboard.press('e')
            page.wait_for_function('!playStats.insideRoom')
            assert page.evaluate('document.querySelector("canvas#scene").getContext("webgl2").getError()')==0
        result['samples'].append(page.evaluate('()=>({...sceneProbe.memory(),heap:performance.memory?.usedJSHeapSize??null,fps:playStats.fps})'))
        print('Round trip and save',count,flush=True)
    result['seconds']=round(time.monotonic()-start,2)
    result['cycles']=count
    assert not errors,errors
    result['status']='PASS'
    args.results.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(result['status'],result['cycles'],result['seconds'],flush=True)
