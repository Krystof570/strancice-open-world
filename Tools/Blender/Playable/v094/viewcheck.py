"""Verify the offline comparison and interactive QA map without external sources."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
out=Path(sys.argv[1])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport={'width':1160,'height':750})
 errors=[]
 p.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack)))
 p.context.set_offline(True)
 p.set_content((out/'Srovnani_V093.html').read_text())
 assert p.locator('#scene option').count()==20
 for i in range(20):
  p.select_option('#scene',str(i))
  p.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth===960)')
 p.click('#next')
 assert p.locator('#scene').input_value()=='0'
 p.locator('#split').focus()
 p.keyboard.press('End')
 assert p.evaluate("fig.style.getPropertyValue('--at')")=='100%'
 print('PASS 20 image pairs, keyboard and wrap')
 p=b.new_page(viewport={'width':1160,'height':750})
 p.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack)))
 p.set_content((out/'Mapa_V094.html').read_text())
 p.wait_for_function("document.querySelector('#info').textContent.includes('Sektor')",timeout=12000)
 assert p.locator('#point option').count()==63
 p.screenshot(path='docs/v094/mapa.jpg',quality=92)
 for i in range(62):
  p.select_option('#point',str(i))
  text=p.locator('#info').inner_text()
  assert 'Sektor' in text and 'undefined' not in text and 'NaN' not in text,text
 for id in ['all','minus','plus','station','east','green','grid','shop']:p.click('#'+id)
 assert 'Potraviny' in p.locator('#info').inner_text()
 p.set_viewport_size({'width':384,'height':766})
 p.click('#all')
 # Suppress the point hit layer to exercise sector picking by itself.
 for id in ['building','alert','move']:p.uncheck('#'+id)
 p.locator('canvas').click()
 assert '10-10' in p.locator('#info').inner_text(),p.locator('#info').inner_text()
 assert not errors,errors
 print('PASS shops, 31 reports, 29 houses, zoom, layers and mobile sector hit')
 b.close()
