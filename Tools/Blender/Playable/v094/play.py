"""Use the actual V094 game, input handlers and save slots in an isolated offline origin."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v084'))
from local import load_page
folder=Path('docs/v094')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':960,'height':650})
 p.set_default_timeout(145000)
 errors=[]
 p.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack,flush=True)))
 load_page(p,Path('Saved/Review/Strancice_V094.html').read_bytes())
 p.locator('#loader').wait_for(state='hidden')
 assert p.locator('#place option').count()==79
 print(p.title(),'79 places')
 ev=p.evaluate
 key=p.keyboard.press
 click=lambda id:ev("id=>document.getElementById(id).click()",id)
 def snap(name):
  assert ev("document.querySelector('#market').scrollWidth<=document.querySelector('#market').clientWidth")
  p.screenshot(path=str(folder/(name+'.jpg')),quality=93)
  assert not errors,errors
  assert ev("document.getElementById('scene').getContext('webgl2').getError()")==0
 def jump(i):
  ev("i=>{let e=document.querySelector('#place');e.value=i;e.dispatchEvent(new Event('change'))}",i)
  p.wait_for_function('i=>playStats.id===i&&!playStats.pending',arg=i)
 def cash(n):assert p.locator('#packCash').inner_text()==str(n)+' Kč'
 ev("""()=>{let e=document.getElementById('preset');e.value=0;e.dispatchEvent(new Event('change'));document.getElementById('resume').click()
 for(let i=0;i<79;i++){e=document.getElementById('place');e.value=i;e.dispatchEvent(new Event('change'))}}""")
 jump(77)
 print('Kiosk',p.locator('#action').inner_text())
 key('e')
 p.locator('#market').wait_for()
 assert p.locator('#packTitle').inner_text()=='Kiosek u nádraží'
 cash(300)
 click('buy4');cash(241);snap('kiosek')
 click('toBag')
 before=p.locator('#packFood').inner_text()
 click('eat4')
 assert before!=p.locator('#packFood').inner_text() and p.locator('#eat4').count()==0
 key('Escape')
 p.locator('#market').wait_for(state='hidden')
 print('PASS keyboard, buy, consume and close')
 jump(78)
 click('action')
 assert p.locator('#packTitle').inner_text()=='Potraviny na Revoluční'
 click('buy1');cash(196)
 click('buy2');cash(170)
 snap('potraviny')
 click('packClose')
 key('p');snap('batoh');key('p')
 click('pause');click('store')
 print('Save',p.locator('#feedback').inner_text())
 assert ev("JSON.parse(localStorage.getItem('strancice-play-v094')).pocket.cash") ==170
 ev("""()=>{let e=document.querySelector('#hour');e.value=22;e.dispatchEvent(new Event('input'))}""")
 click('resume');key('e')
 assert p.locator('#buy1').is_disabled()
 cash(170);click('packClose')
 key('p');click('eat2');click('packClose')
 click('pause');click('continue')
 print('Load',p.locator('#feedback').inner_text())
 assert not p.locator('#start').is_visible()
 key('p')
 cash(170)
 assert p.locator('#eat2').count()==1
 key('p');key('e')
 for _ in range(4):click('buy1')
 cash(35)
 assert 'dost peněz' in p.locator('#packMsg').inner_text()
 click('packClose')
 print('PASS store, closed, inventory, load and rejected overdraft')
 click('pause')
 ev("""()=>{let a=JSON.parse(localStorage.getItem('strancice-play-v094'));a.pocket.cash=-1;localStorage.setItem('strancice-play-v094',JSON.stringify(a));delete a.pocket;a.id=0;localStorage.setItem('strancice-play-v077',JSON.stringify(a))}""")
 click('continue')
 assert 'batohu' in p.locator('#feedback').inner_text()
 ev("localStorage.removeItem('strancice-play-v094')")
 click('continue')
 key('p');cash(300)
 assert p.locator('#eat1').count()==0
 key('p')
 print('PASS malformed save rejected and legacy fallback')
 key('j')
 print("Testing S9 boarding",flush=True)
 p.wait_for_function('playStats.id===70&&!playStats.pending')
 key('e')
 p.wait_for_function('playStats.rail.rider!==null')
 key('g')
 print("Testing S9 departure",flush=True)
 p.wait_for_function('playStats.rail.speed>.4')
 print('PASS S9',ev('playStats.rail.speed'))
 assert not errors,errors
 b.close()
