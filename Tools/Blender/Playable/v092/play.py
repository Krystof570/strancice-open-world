"""Offline DOM controls. Sample paints under SwiftShader; preserve game simulation."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v084'))
from local import load_page
ver=sys.argv[1]
folder=Path('docs/v'+ver+'/obrazy')
folder.mkdir(exist_ok=True,parents=True)
s=Path('Saved/Review/Strancice_V'+ver+'.html').read_text()
s=s.replace('todo.slice(0,3)','todo.slice(0,120)').replace('4-pending','130-pending')
s=s.replace('   if(dirty)draw();','   if(dirty&&(pending||landRevision||window.captureNow)){draw();window.captureNow=false}')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    p=browser.new_page(viewport={'width':720,'height':465})
    p.set_default_timeout(160000)
    errors=[]
    p.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack)))
    p.on('console',lambda msg: print(msg.text[:600]) if msg.type=='error' else None)
    load_page(p,s)
    p.locator('#loader').wait_for(state='hidden')
    print(p.title())
    assert p.locator('#place option').count()==77
    p.evaluate("""()=>{const choose=(id,value)=>{let e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'))}
        window.choose=choose;choose('preset',0);document.getElementById('resume').click()
        for(let i=0;i<77;i++)choose('place',i)
        choose('place',73)}""")
    wait=p.wait_for_function
    wait('window.playStats?.id===73 && !playStats.pending')
    def snap(name):
        p.evaluate('window.captureNow=true')
        p.wait_for_function('!window.captureNow')
        p.screenshot(path=str(folder/(name+'.jpg')),quality=93)
        assert not errors,errors
        assert p.evaluate("document.getElementById('scene').getContext('webgl2').getError()")==0
    snap('partyzanska')
    p.keyboard.press('m')
    p.locator('#map-view').wait_for()
    p.screenshot(path=str(folder/'mapa.jpg'),quality=92)
    p.keyboard.press('Escape')
    p.evaluate("choose('place',75)")
    wait('playStats.id===75&&!playStats.pending')
    snap('ke-skale')
    print('PASS 77 locations, Partyzánská, map, Ke Skále')
    p.keyboard.press('j')
    wait('playStats.id===70&&!playStats.pending')
    p.keyboard.press('e')
    wait('playStats.rail.rider!==null')
    snap('interier')
    p.keyboard.press('g')
    wait('playStats.rail.speed>.9')
    print('PASS boarded S9 and started',p.evaluate('playStats.rail.speed'))
    assert not errors,errors
    browser.close()
