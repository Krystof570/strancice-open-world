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
      const key=time+'/'+weather;
      if(window.auditWeather!==key){environment.set(time,weather,false);window.auditWeather=key}
      dirty=true;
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

def sector_views(spec,aerial_level=2,full_ground=False):
    """Cover the 2 km map with cameras at 202 m spacing."""
    views = {}
    # 100 m sectors are grouped in overlapping footage. Raster covers the
    # square map, with per-camera footprint approximate on sloping terrain.
    for j in range(10):
        for i in range(10):
            x,z=100.8+201.6*i,100.8+201.6*j
            height=123 if aerial_level>=3 else 110
            views[f'a-{i:02d}-{j:02d}']=([x,z,x,z-1,-math.pi/2,height],[aerial_level,15.6,'clear'])
    lines={}
    for a,b,street,kind,*_ in spec['region']['lines']:
        length=math.dist(a,b)
        if length<.01 or kind=='rail':
            continue
        if not full_ground:
            if length<2:
                continue
            t_values=[.5]
        else:
            # Divide the line at every 100 m sector boundary. Even short
            # portions near an edge can be associated with an eye-level camera.
            t_values=[0,1]
            for u,v in zip(a,b):
                if u==v:
                    continue
                for n in range(math.floor(min(u,v)/100)+1, math.ceil(max(u,v)/100)):
                    t_values.append((100*n-u)/(v-u))
            boundaries=sorted(t_values)
            t_values=[(u+v)/2 for u,v in zip(boundaries,boundaries[1:]) if v-u>1e-8]
        for t in t_values:
            x,z=[p+(q-p)*t for p,q in zip(a,b)]
            if full_ground:
                inside=.4<x<2015.6 and .4<z<2015.6
            else:
                inside=12<x<2004 and 12<z<2004
            if not inside:
                continue
            element=(int(x//100),int(z//100),kind=='paths')
            points=[x,z,*b,-.08,0]
            if element not in lines or lines[element][0]<length:
                lines[element]=(length,points,street)
    if full_ground:
        for j in range(21):
            order=range(21) if j%2==0 else range(20,-1,-1)
            for i in order:
                road=lines.get((i,j,False))
                foot=lines.get((i,j,True))
                if road:
                    views[f'r-{i:02d}-{j:02d}']=(road[1][:5]+[-.44],[0,15.6,'clear'])
                if foot:
                    cam=foot[1]
                elif road:
                    X,Z,a,b,*_=road[1]
                    dx,dz=a-X,b-Z
                    length=math.hypot(dx,dz)
                    cam=[X-2.7*dz/length,Z+2.7*dx/length,a,b,-.08,0] if length else road[1]
                else:
                    X,Z=min(2012,i*100+50),min(2012,j*100+50)
                    cam=[X,Z,X+(-12 if X>1980 else 12),Z+1,-.14,0]
                views[f'p-{i:02d}-{j:02d}']=(cam,[0,15.6,'clear'])
    else:
        sampled={}
        for (i,j,foot),row in lines.items():
            region=(i//3,j//3,foot)
            if region not in sampled or sampled[region][0]<row[0]:
                sampled[region]=[*row,i,j]
        for (_,_,foot),(_,points,street,i,j) in sampled.items():
            if not foot:points[5]=.70
            views[f'{"p" if foot else "r"}-{i:02d}-{j:02d}']=(points,[1,15.6,'clear'])
    return views

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('views',nargs='*')
    p.add_argument('--sector',choices=['aerial','ground'])
    p.add_argument('--profiles',action='store_true')
    p.add_argument('--findings',type=Path)
    p.add_argument('--all-ground',action='store_true')
    p.add_argument('--aerial-level',type=int,choices=[2,3,4],default=2)
    p.add_argument('--width',type=int,default=880)
    p.add_argument('--height',type=int,default=510)
    a=p.parse_args()
    if a.findings:
        findings=json.loads(a.findings.read_text())['findings']
        views={}
        for f in findings:
            if f['type'] not in {'pesina_kolize','skok_vysky'}:
                continue
            x,z=f['x'],f['z']
            dx=-4 if x>1994 else 4
            dz=-5 if z>1994 else 5
            key=f['type']+'-'+f['id']
            views[key]=([x+dx,z+dz,x,z,-.48,3.8],[1,15.6,'clear'])
    elif a.profiles:
        views={name:(VIEWS['zebra_park'],[i,t,w]) for i,(name,t,w) in enumerate(
            [('ultra-low',15.6,'clear'),('low',14,'cloud'),('medium',8,'fog'),
             ('high',16,'wet'),('ultra',18,'rain')])}
        views['noc']=(VIEWS['zebra_horni'],[3,22,'clear'])
    elif a.sector:
        data=json.JSONDecoder().raw_decode(a.source.read_text().split('const spec=',1)[1])[0]
        views={k:v for k,v in sector_views(data,a.aerial_level,a.all_ground).items() if k.startswith('a-')==(a.sector=='aerial')}
    else:
        views={k:(VIEWS[k],[2,15.6,'clear']) for k in a.views or VIEWS}
    run(a.source,a.folder,views,a.width,a.height)
