"""Use the web game's draw path with fixed camera, paused clock and streaming completed."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,sys,os
frames={
 'silnice':[172.9,567,173,620,-.075,0],
 'prumysl':[601.42,572.61,626,598,-.11,0],
 'vyhlidka':[1264,1694,1290,1686,-.06,0],
 'obchod':[765,988,744,978,.13,0],
 'hrana':[859,1215,853,1205,-.3,1],
 'sidle':[1106,820,1109,801,-.07,0],
 'sever':[724,720,724,733,-.06,0],
 'oblouk':[1562,932,1525,921,-.14,2],
 'jazyk':[1161,878,1190,876,-.27,5],
 'dalnice':[261,1823,267,1796,.014,0],
 'zapad':[851,906,859,890,.09,0],
 'park':[948,837,931,847,.03,0],
 'stanice':[887,908,861,892,.06,0],
 'pole':[463,1458,612,1540,-.32,25],
 'usporadani':[577,765,650,686,-.48,43],
 'jih':[1074,1320,1074,1230,-.37,30],
 'vychod':[1760,804,1779,891,-.35,39],
 'krajnice':[1414,590,1404,688,-.35,31],
 'spoj':[1007,874.4,987,879,.05,0],
 'namesti':[919,968,925,957,-.12,0],
 'rybnik':[1355,805,1362,828,-.27,9],
 'stromy':[947.1,716,953,699,-.06,0],
 'kostky':[881,1030,900,1016,-.105,0],
 'zastavka':[935,902,923,869,-.54,24],
 'ulice':[1223,815.5,1180,824,-.02,0],
 'sterk':[1427,905.27,1411,900,-.385,0],
 'skolka':[1396,1017,1413,1021,.06,0],
 'radnice':[895,890,917,905,-.422,23],
 'prejezd':[1270,863,1273,889,-.05,0],
 'skola':[684,1084,726,1148,-.52,43],
 'sokol':[812,923,839,936,-.51,25],
 'domy':[958.18,626.69,948,695,-.04,0],
 'podloubi':[928.5,972.2,963.6,996.2,.09,0],
 'asfalt':[1357.29,1051.45,1380,1063,-.06,0],
 'most':[1975,1246,1961,1268,.04,0],
 'les':[1502,1120,1467,1088,-.55,32],
}
def run(source,folder,keys):
    page=Path(source).read_text()
    v84='V0.8.4' in page
    out=Path(folder);out.mkdir(parents=True,exist_ok=True)
    quality=int(os.environ.get('QUALITY','2'))
    page=page.replace('todo.slice(0,3)','todo.slice(0,999)').replace('4-pending','400-pending')
    page=page.replace("stream(span);streamLand(span)","stream(span);streamLand(span);if(pending||landRevision){dirty=true;return}")
    page=page.replace(';showGate(ex',';if(window.take){window.jpg=canvas.toDataURL("image/jpeg",.95);window.take=false};showGate(ex')
    page=page.replace('function jump(i){',"""window.snap=(a,b,c,d,tilt,H,hour,weather,level)=>{
    x=a;s=b;deck=null;flight=H;yaw=Math.atan2(c-a,b-d);pitch=tilt;window.jpg=null;window.take=true;
    if(level!==profile)quality(level);train.station();
    """+('environment.set(hour,weather,false);' if v84 else '')+"""
    anchor=[-500,0,-500];dirty=true
    };function jump(i){""")
    page=page.replace('requestAnimationFrame(frame);','requestAnimationFrame(frame);if(!window.take)return;')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        p=browser.new_page(offline=True,viewport={'width':int(os.getenv('WIDTH','1120')),'height':int(os.getenv('HEIGHT','650'))})
        p.on('pageerror',lambda e: print(e.stack,flush=True))
        p.on('console',lambda m: print(m.text[:900],flush=True) if m.type=='error' else None)
        p.set_default_timeout(120000)
        p.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=page))
        p.goto('http://localhost:3088/')
        p.wait_for_function("document.querySelector('#loader').style.display==='none' || document.querySelector('#loader').textContent.includes('ERROR')")
        assert p.locator('#loader').is_hidden(),p.locator('#loader').inner_text()
        for key in keys or frames:
            scene,hour,weather,level=(key.split('-')+['','',''])[:4]
            camera=frames[scene]
            p.evaluate('r=>snap(...r)',[*camera,float(hour or 15.6),weather or 'clear',int(level or quality)])
            p.wait_for_function('!!window.jpg')
            err=p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')
            assert not err,err
            (out/(key+'.jpg')).write_bytes(base64.b64decode(p.evaluate('window.jpg').split(',')[1]))
            print(key,'OK',flush=True)
        browser.close()
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3:])
