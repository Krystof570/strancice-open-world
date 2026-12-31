"""Open the exported atlas and check its actual offline controls."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).parent.parent/'v084'))
from local import load_page

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    p=browser.new_page(viewport={'width':1366,'height':860})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    load_page(p,Path(sys.argv[1]).read_bytes())
    summary=p.evaluate('''async()=>{
      for(const row of shots){
        showShot(row.id)
        await document.getElementById('old').decode()
        await document.getElementById('new').decode()
      }
      for(const view of Object.values(data.coverage.views)){
        const img=new Image()
        img.src=view.src
        await img.decode()
      }
      return [shots.length,all.length,data.sectors.length,Object.keys(data.coverage.views).length]
    }''')
    assert summary[0]>=14 and summary[2]==441 and summary[3]>=80,summary
    p.locator('#query').fill('parkování')
    assert p.locator('#result button').count()>0
    p.locator('#query').fill('')
    p.select_option('#state','opraveno')
    assert p.locator('#result button').count()>=10
    p.locator('#plus').click()
    p.locator('#reset').click()
    p.select_option('#layer','scan')
    p.locator('#map').click(position={'x':170,'y':210})
    assert 'Sektor' in p.locator('#cover').inner_text()
    p.locator('[data-pct="0"]').click()
    assert p.locator('figure input').input_value()=='0'
    p.set_viewport_size({'width':390,'height':844})
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('PASS atlas, filters, map, slider, mobile, decoded images',summary)
    browser.close()
