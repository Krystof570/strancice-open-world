"""Capture matched in-game views in both the baseline and the experience build."""
import argparse
import base64
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'performance'))
from bench import instrument, load_page

VIEWS = {
    'car': ('Lípa na parkovišti', [330.5, 1196.15, 326, 1199.54, -.135, 0]),
    'cockpit': ('Pohled řidiče', [326, 1199.54, 350, 1199.54, -.245, 0]),
    'bus': ('Autobus u zastávky', [385.9, 1181.6, 379.2, 1182.2, -.025, 0]),
    'people': ('Postava v obci', [328.6, 1203.42, 331.17, 1203.64, -.21, 0]),
    'train': ('CityElefant u nástupiště', [946, 874, 955, 879, -.095, 0]),
}
SETUP = """
window.evidenceStage=(name,cam)=>{
  benchCamera(cam,2,1)
  Object.assign(car,{x:326,s:1199.54,y:Math.PI/2,v:0,turn:0})
  drivingNow=name==='cockpit'
  if(drivingNow){camera=1;x=car.x;s=car.s}
  if(name==='bus'){
    const bus=feeder[7],dir=-1
    Object.assign(bus,{dir,served:343,hold:90,v:0,...onRoute({...bus,dir},343)})
    const [a,b]=busPoint(bus,-1.05,-1)
    const [u,v]=busPoint(bus,5.15,-7.3)
    x=u;s=v;yaw=Math.atan2(a-x,s-b)
  }
  window.evidencePed=name==='people'?{x:331.17,s:1203.64,y:-1.59,moving:false,fixed:true,index:1}:null
  window.benchPrewarming=true
  dirty=true
}
window.evidencePaint=()=>new Promise(resolve=>{
  const before=perfFrames
  function ready(){
    if(perfFrames===before){requestAnimationFrame(ready);return}
    window.benchPrewarming=true
    resolve()
  }
  window.benchPrewarming=false
  requestAnimationFrame(ready)
})
"""
def capture(browser, source, folder):
    text = instrument(source.read_text(encoding='utf-8'))
    marker = ' jump(0);quality(2);begin();'
    crowd = ' for(const q of train.riders93())'
    assert text.count(marker) == text.count(crowd) == 1
    text = text.replace(marker, SETUP + marker).replace(
        crowd, ' if(window.evidencePed)crowd.push(window.evidencePed)\n' + crowd)
    page = browser.new_page(viewport={'width': 960, 'height': 544}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.add_init_script(path=str(HERE.parent / 'performance' / 'probe.js'))
    load_page(page, text)
    page.locator('#loader').wait_for(state='hidden', timeout=90000)
    page.add_style_tag(content="""body>*:not(canvas):not(script):not(style){visibility:hidden!important}
     canvas#scene{display:block;position:fixed;inset:0}""")
    for key, (_, cam) in VIEWS.items():
        page.evaluate('([stage,cam])=>evidenceStage(stage,cam)', [key, cam])
        prep = page.evaluate('benchPrewarm(8000)')
        page.evaluate('evidencePaint()')
        assert not errors, errors
        assert page.evaluate('document.querySelector("#scene").getContext("webgl2").getError()') == 0
        page.screenshot(path=str(folder / (key + '.jpg')), quality=94, timeout=90000)
        print(source.name, key, prep, flush=True)
    page.close()

def gallery(folder, target):
    def uri(path):
        return 'data:image/jpeg;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')
    data = [[title, 1, *(uri(folder / side / (key + '.jpg')) for side in ('pred', 'po'))]
            for key, (title, _) in VIEWS.items()]
    template = (HERE.parent / 'v093' / 'gallery.html').read_text(encoding='utf-8')
    template = (template.replace('Proměny ulic', 'Postavy a vozidla')
                .replace('V0.9</b>', 'POSTAVY A VOZIDLA</b>')
                .replace('Stejná kamera v obou verzích · snímky přímo ze hry',
                         'Snímky přímo ze hry · kabina používá vlastní polohu kamery')
                .replace("'V0.9.'+(n-1)+' → '+n+'   ·   '+title", 'title')
                .replace("'V0.9.'+(n-1);el('new').textContent='V0.9.'+n", "'Před';el('new').textContent='Po'"))
    target.write_text(template.replace('/*DATA*/', json.dumps(data, ensure_ascii=False)), encoding='utf-8')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('before', type=Path)
    p.add_argument('after', type=Path)
    p.add_argument('folder', type=Path)
    p.add_argument('gallery', type=Path)
    opts = p.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/chromium',
                                     args=['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader'])
        for source, side in ((opts.before, 'pred'), (opts.after, 'po')):
            folder = opts.folder / side
            folder.mkdir(parents=True, exist_ok=True)
            capture(browser, source, folder)
    gallery(opts.folder, opts.gallery)
