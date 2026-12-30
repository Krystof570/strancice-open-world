"""Repeatable in-game images, with optional survey cameras and train stationing."""
import argparse
import base64
import csv
import json
import math
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).parent.parent/'v084'))
from local import load_page

VIEWS = {
 'zebra_horni':[918,943,918,938,-1.34,13],
 'zebra_park':[924,949,927,954,-.96,9],
 'zebra_jih':[892,989,898,991,-1.26,12],
 'zebra_obchod':[764,980,763,974,-.93,15],
 'lavka':[922,874,934,859,-.19,7],
 'stanice_zapad':[861,906,869,893,-.25,8],
 'most_vychod':[176,579,175,565,-.5,4],
 'spoj':[1007,874.4,987,879,.05,0],
 'zastavka':[935,902,923,869,-.54,24],
 'podloubi':[928.5,972.2,963.6,996.2,.09,0],
 'most_kolej':[1968,1269,1965,1257,-.31,7,2172],
 'zapadni_hrana':[891,874.65,896,878,-.07,0,972],
 'zahradni':[731,1003,732,1001,-1.2,13],
 'skolni':[713,1105,713,1095,-1.15,14],
 'sokol':[812,923,839,936,-.51,25],
 'jizni_spojka':[821,1277,823,1274,-1.05,9],
 'hrdinu_zebra':[1173,952,1178,950,-1.08,11],
 'skolka_zebra':[1371,1062,1374,1059,-1.06,11],
}
def prepare(page):
    page=page.replace('todo.slice(0,3)','todo.slice(0,999)').replace('4-pending','400-pending')
    page=page.replace("stream(span);streamLand(span)",
                      "stream(span);streamLand(span);if(window.auditTaking&&(pending||landRevision)){dirty=true;return}")
    page=page.replace(';showGate(ex',';if(window.auditTaking){window.auditJpg=canvas.toDataURL("image/jpeg",.91);window.auditTaking=false};showGate(ex')
    page=page.replace('function jump(i){',"""window.auditCamera=(a,b,c,d,tilt,H,level,time,weather,t)=>{
      x=a;s=b;deck=null;flight=H;yaw=Math.atan2(c-a,b-d);pitch=tilt;window.auditJpg=null;window.auditTaking=true;
      if(level!==profile)quality(level);
      train.auditPosition(t);
      environment.set(time,weather,false);anchor=[-500,0,-500];dirty=true;
    };function jump(i){""")
    page=page.replace('return {station,block,key,use,draw,step:stepTrain,',
      '''return {auditPosition(value){
        station();
        if(Number.isFinite(value)){t=clamp(value,west,end);poses=offsets.map(q=>pose(t+q));open=0}
      },station,block,key,use,draw,step:stepTrain,''')
    return page.replace('requestAnimationFrame(frame);','requestAnimationFrame(frame);if(!window.auditTaking)return;')

def run(source,folder,views,width,height):
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',
            args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        p=browser.new_page(viewport={'width':width,'height':height})
        p.set_default_timeout(120000)
        errors=[]
        p.on('pageerror',lambda e: (errors.append(str(e)),print(e.stack,flush=True)))
        p.on('console',lambda m: print(m.text[:550],flush=True) if m.type=='error' else None)
        load_page(p,prepare(source.read_text()))
        p.locator('#loader').wait_for(state='hidden')
        for key,row in views.items():
            cam,options=row
            f=folder/(key+'.jpg')
            if f.exists():
                continue
            p.evaluate('r=>auditCamera(...r)',[*cam[:6],*options,cam[6] if len(cam)>6 else None])
            p.wait_for_function('!!window.auditJpg')
            err=p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')
            assert not err and not errors,(err,errors)
            f.write_bytes(base64.b64decode(p.evaluate('window.auditJpg').split(',')[1]))
            print(key,'OK',flush=True)
        browser.close()

def sector_views(spec):
    """Cover the 2 km map with cameras at 202 m spacing."""
    views = {}
    # 100 m sectors are grouped in overlapping footage. Raster covers the
    # square map, with per-camera footprint approximate on sloping terrain.
    for j in range(10):
        for i in range(10):
            x,z=100.8+201.6*i,100.8+201.6*j
            views[f'a-{i:02d}-{j:02d}']=([x,z,x,z-1,-math.pi/2,123],[3,15.6,'clear'])
    lines={}
    for idx,(a,b,street,kind,*_) in enumerate(spec['region']['lines']):
        length=math.dist(a,b)
        if length<2 or kind=='rail':
            continue
        x,z=[(p+q)/2 for p,q in zip(a,b)]
        element=(int(x//100),int(z//100),kind=='paths')
        if not (12<x<2004 and 12<z<2004):
            continue
        points=[x,z,*b,-.08,0]
        if element not in lines or lines[element][0]<length:
            lines[element]=(length,points,street)
    # Choose one ground camera per spatial stratum plus the manually checked areas.
    sampled={}
    for (i,j,foot),row in lines.items():
        region=(i//3,j//3,foot)
        if region not in sampled or sampled[region][0]<row[0]:
            sampled[region]=[*row,i,j]
    for (_,_,foot),(_,points,street,i,j) in sampled.items():
        x,z=points[:2]
        if not foot:points[5]=.70
        views[f'{"p" if foot else "r"}-{i:02d}-{j:02d}']=(points,[1,15.6,'clear'])
    return views

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('views',nargs='*')
    p.add_argument('--sector',choices=['aerial','ground'])
    p.add_argument('--width',type=int,default=880)
    p.add_argument('--height',type=int,default=510)
    a=p.parse_args()
    if a.sector:
        data=json.JSONDecoder().raw_decode(a.source.read_text().split('const spec=',1)[1])[0]
        views={k:v for k,v in sector_views(data).items() if k.startswith('a-')==(a.sector=='aerial')}
    else:
        views={k:(VIEWS[k],[2,15.6,'clear']) for k in a.views or VIEWS}
    run(a.source,a.folder,views,a.width,a.height)
