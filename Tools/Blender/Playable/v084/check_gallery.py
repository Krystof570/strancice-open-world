"""Open the exported offline comparison and decode every embedded screenshot."""
from pathlib import Path
import sys
from local import load_page
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    p=browser.new_page(viewport={'width':1366,'height':840})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    load_page(p,Path(sys.argv[1]).read_bytes())
    summary=p.evaluate('''async()=>{
      const count=document.querySelectorAll('option').length
      for(let j=0;j<count;j++){
        show(j)
        for(const el of document.querySelectorAll('figure img')){
          await el.decode()
          if(el.naturalWidth!==1120||el.naturalHeight!==650)throw Error('wrong resolution')
        }
      }
      const buttons=document.querySelectorAll('#fx button')
      for(const b of buttons){b.click();await document.querySelector('#still').decode()}
      return [count,buttons.length]
    }''')
    assert summary[0]==36 and summary[1]>=8,summary
    p.locator('[data-s="0"]').click()
    assert p.locator('input').input_value()=='0'
    p.locator('canvas').click(position={'x':27,'y':27})
    assert p.locator('select').input_value()!='35'
    p.set_viewport_size({'width':390,'height':830})
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('PASS gallery offline, profile slider, camera map, mobile width, decoded pairs and extras',summary)
    browser.close()
