"""Load the distribution exactly as saved, with network disabled after delivery."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from bench import browser_for,load_page

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('game',type=Path)
p.add_argument('--browser')
p.add_argument('--channel')
p.add_argument('--engine',choices=['chromium','firefox'],default='chromium')
p.add_argument('--software',action='store_true')
p.add_argument('--headed',action='store_true')
args=p.parse_args()
with sync_playwright() as pw:
    browser=browser_for(pw,args)
    page=browser.new_page(viewport={'width':480,'height':320})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script('''(()=>{
      try{localStorage.setItem('strancice-graphics-v1',JSON.stringify({scale:.5,distance:.7,shadow:.5}))}catch{}
    })()''')
    mode='local file URL'
    try:
        page.context.set_offline(True)
        page.goto(args.game.resolve().as_uri())
    except Exception as error:
        if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(error):
            raise
        print('File navigation denied by this browser policy. Testing the exact HTML over loopback, then offline.')
        page.context.set_offline(False)
        mode='offline after loopback'
        load_page(page,args.game.read_bytes())
    page.locator('#loader').wait_for(state='hidden',timeout=50_000)
    assert page.locator('#resolution').input_value()=='.5'
    assert page.locator('#view-distance').input_value()=='.7'
    assert page.locator('#shadow-detail').input_value()=='.5'
    page.evaluate("""()=>{
     const q=document.querySelector('#preset');q.value='0';q.dispatchEvent(new Event('change'));
     document.querySelector('#resume').click();
    }""")
    page.wait_for_function('window.playStats?.profile===0 && playStats.raster[0]===240&&playStats.raster[1]===160')
    page.keyboard.press('p')
    page.locator('#market').wait_for()
    assert page.locator('#packCash').inner_text()=='300 Kč'
    assert page.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
    assert not errors,errors
    print('PASS',mode,page.title(),browser.version)
