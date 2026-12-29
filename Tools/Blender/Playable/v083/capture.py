"""Fixed-camera comparisons via the game's own WebGL renderer, no HUD."""
import base64,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
views={
 'most':[172.9,567,173,620,-.075,0],
 'rez':[143,603,173,600,-.26,9],
 'revolucni':[904.9,958.55,917.91,942.27,-.048,0],
 'jednotka':[947,864.83,928,868,.075,0],
 'zapad':[851,906,859,890,.09,0],
 'sad':[903,1041,892,1020,-.34,10],
 'valby':[914,943,948,968,-.485,30],
 'souprava':[911,906,900,866,-.45,25],
 'prejezd':[1270,863,1273,889,-.05,0],
 'prumyslova':[601.42,572.61,626,598,-.11,0],
 'rev':[1357.29,1051.45,1380,1063,-.06,0],
 'voda':[1355,805,1362,828,-.29,9],
 'domy':[958.18,626.69,948,695,-.04,0],
 'vyhlidka':[1264,1694,1290,1686,-.06,0],
 'stanice':[887,908,861,892,.06,0],
 'obchod':[765,988,744,978,.13,0],
 'strecha':[767,996,731,978,-.49,26],
 'namesti':[928.5,972.2,963.6,996.2,.09,0],
 'stity':[943,966,940,991,-.46,27],
 'naves':[881,1030,900,1016,-.1,0],
 'vlak':[945,875.1,914,873,.07,0],
 'koleje':[955,861,920,866,-.36,14],
 'lavka':[906.5,881.05,923,859,0,0,-7.55],
 'park':[948,837,931,847,.03,0],
 'hrana':[859,1215,853,1205,-.3,1],
 'skolka':[1396,1017,1413,1021,.085,0],
 'sidle':[1106,820,1109,801,-.07,0],
 'sever':[724,720,724,733,-.06,0],
}
views.update({
 'celo':[998.4,875.1,982,879,.025,0],
 'sokol':[812,923,839,936,-.51,25],
 'hala':[737,1106,709,1128,-.52,25],
 'radnice':[895,890,917,905,-.422,23],
 'oblouk':[1562,932,1525,921,-.14,2],
 'sterk':[1427,905.27,1411,900,-.385,0],
 'jazyk':[1161,878,1190,876,-.27,5],
 'tunel':[1956.7,1276,1967,1258,.02,0],
 'dalnice':[261,1823,267,1796,.014,0],
 'podlipami':[958.93,953.98,938,969,-.163,0],
 'vyjezd':[1272.5,891,1271,878,-.18,0],
 'sit':[1103,810,1111,799,-.09,0],
 'zahrada':[960,643,955,671,-.04,0],
 'spodek':[170,607,196,619,-.08,0]
})
keys=['celo', 'vlak', 'sterk', 'oblouk', 'koleje', 'jazyk', 'prejezd', 'vyjezd', 'tunel', 'dalnice', 'spodek', 'most', 'rez', 'sit', 'zahrada', 'vyhlidka', 'domy', 'sidle', 'sokol', 'hala', 'radnice', 'podlipami', 'prumyslova', 'rev', 'skolka', 'souprava', 'jednotka', 'lavka']
views={k:views[k] for k in keys}
def run(file,out,names):
 out.mkdir(parents=True,exist_ok=True)
 page=file.read_text('utf8').replace('function jump(i){','window.snap=(a,b,c,d,tilt,H,Y=null)=>{x=a;s=b;deck=Y;flight=H;yaw=Math.atan2(c-a,b-d);pitch=tilt;dirty=true;window.frame=null;window.take=true};function jump(i){')
 page=page.replace('todo.slice(0,3)','todo.slice(0,999)').replace('4-pending','100-pending')
 page=page.replace("stream(span);streamLand(span)","stream(span);streamLand(span);if(pending||landRevision){dirty=true;return}")
 page=page.replace(';showGate',';if(window.take&&!pending&&!landRevision){window.frame=canvas.toDataURL("image/jpeg",.94);window.take=false};showGate')
 with sync_playwright() as pp:
  b=pp.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
  p=b.new_page(offline=True,viewport={'width':1024,'height':604})
  p.on('pageerror',lambda e: print('error',e,e.stack,flush=True))
  p.set_default_timeout(300000)
  p.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=page))
  p.goto('http://localhost:3088/')
  p.locator('#loader').wait_for(state='hidden')
  p.select_option('#preset','1');p.click('#restart')
  p.wait_for_function('window.playStats?.pending===0')
  for key in names or views:
   p.evaluate('r=>snap(...r)',views[key])
   p.wait_for_function('!!window.frame')
   data=p.evaluate('window.frame')
   (out/(key+'.jpg')).write_bytes(base64.b64decode(data.split(',')[1]))
   print(key,p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()'),flush=True)
  b.close()
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
