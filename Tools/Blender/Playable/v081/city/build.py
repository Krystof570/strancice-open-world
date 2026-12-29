"""Layer the train simulation onto the web build without touching its private inputs."""
from pathlib import Path
import json,math,base64,gzip,struct
from collections import defaultdict
here=Path(__file__).resolve().parent
output=here.parents[4]/'Saved/Review'
s=(output/'Strancice_V081.html').read_text('utf8')
spec=json.loads(s.split('const spec=')[1].split(';')[0])
def retire_static():
    # The V077 train is baked into two indexed centre cells. Drop only the
    # faces of that vehicle in each LOD. Retain the track, sleepers and wire.
    import numpy as np
    palette=[0x3b3837,0x807344,0x4c5256,0x989a9b,0xd0dcdd,0x236302b,0x3f5776,
             0x292a29,0xcde8f0,0x43a7c6,0x99a2ab,0x535b57,0xdedfd4,0x313398]
    removed=0
    for key in ('2015814','2545647'):
        for lod,encoded in enumerate(spec['chunks'][key]):
            off,stride,count,parts=spec['batches'][key][lod]
            data=gzip.decompress(base64.b64decode(encoded))
            v=np.frombuffer(data[:off//10*10],'<u2').reshape(-1,5)
            faces=np.frombuffer(data[off:],'<u'+str(stride)).reshape(-1,3)
            xyz=(v[:,:3]/[128,512,128]+[600,-45,spec['bias']])[faces]
            x,y,z=xyz.mean(1).T
            clr=np.frombuffer(data[:off//10*10],'u1').reshape(-1,10)[:,6:].copy().view('<u4').ravel()[faces[:,0]]
            skip=(abs(z-868)<1.76)&(x>915.38)&(x<940.58)&(y>-15.06)&(y<-10.08)&np.isin(clr,palette)
            keep=~skip
            offset=0
            for row in parts:
                a,b=row[-2:]
                length=3*int(keep[a//3:(a+b)//3].sum())
                row[-2:]=[offset,length]
                offset+=length
            removed+=int(skip.sum())
            spec['batches'][key][lod][2]=offset
            spec['chunks'][key][lod]=base64.b64encode(gzip.compress(data[:off]+faces[keep].tobytes(),2,mtime=0)).decode()
    print('Retired static triangles incl. LOD',removed)
    assert removed>8000
retire_static()
s=s.split('const spec=')[0]+'const spec='+json.dumps(spec,separators=(',',':'),ensure_ascii=False)+';'+s.split('const spec=')[1].split(';',1)[1]
def route():
    graph=defaultdict(list)
    for a,b,n,k,*_ in spec['region']['lines']:
        if k!='rail':continue
        if a[0]>b[0]:a,b=b,a
        graph[tuple(a)].append(tuple(b))
    def path(a,via):
        if not via:return [a]
        x,z=via[0]
        if math.dist(a,(x,z))<1:return path(a,via[1:])
        if a[0]>x+1:return
        for b in graph[a]:
            found=path(b,via)
            if found:return [a]+found
    start=min(graph,key=lambda a:math.dist(a,(847,875)))
    end=min(graph,key=lambda a:math.dist(a,(1450,907)))
    pts=path(start,[(941.4,879),(1125.7,873.42),(1272.6,883.5),end])
    assert pts,(start,end)
    print('Rail',start, end,len(pts))
    return pts

def replace(old,new):
    global s
    if old not in s:raise ValueError(old)
    s=s.replace(old,new)
def read(n):return (here/n).read_text('utf8')
replace('for(const row of extraStops){',"""extraStops.push(['S9 • Nastoupit do CityElefantu',943.96,875.13,944,879,.018],
 ['S9 • Čelo soupravy',999.1,874.43,984,879,.024],['S9 • Pohled na stanici',987,862,950,879,-.30,null,10])
for(const row of extraStops){""")
replace('function jump(i){if(ride)return;',"""function jump(i){if(ride||train.inside)return;
 if(i>=62&&i<=64&&!drivingNow)train.station();""")
replace('function begin(){if(ride)return;', 'function begin(){if(ride)return;train.station();')
replace('function fly(){if(ride)return;', 'function fly(){if(ride||train.inside)return;')
replace('function enter(){if(ride)return;', 'function enter(){if(ride||train.use())return;')
replace('function requestLift(){', 'function requestLift(){if(train.inside)return;')
replace('function streetCar(){','function streetCar(){if(train.inside)return;')
replace('if(deck===null&&blocked(a,b))','if(deck===null&&(blocked(a,b)||train.block(a,b,0)))')
replace('function occupied(a,except){','function occupied(a,except){if(train.block(a.x,a.s,2.1))return true;')
replace('alt=(deck??height(x,s))+1.72+flight','alt=train.inside?train.eye:(deck??height(x,s))+1.72+flight')
replace('drawActors(span);showGate','drawActors(span);train.draw([ex,ey,es],f,r,vUp,lensX,lens,span);showGate')
replace("if(e.code==='KeyT'", "if(train.key(e))return;if(e.code==='KeyT'")
replace('animateLift(dt);if(!ride&&!drivingNow&&(a||b))','animateLift(dt);train.step(dt,a,b,rate);if(!ride&&!drivingNow&&!train.inside&&(a||b))')
replace('window.playStats={id,','window.playStats={id,rail:train.stats(),')
replace(" $('place').disabled=drivingNow"," $('place').disabled=drivingNow||train.inside")
replace("for(let i=0;i<11;i++)m.box(x,y+1.24+i*.49,z,.13,.5,.13,i%2?0xf9eed5:0xb53128)","// Animated arms are attached at these pivots.")
replace("Vyber místo ve spodní liště.","J otevře scénář S9 u nástupiště. E nastupuje a vystupuje, C ovládá sezení, Q vede po schodech. Vyber místo ve spodní liště.")
replace(' jump(0);quality(1);begin();',"""const train=await (async function(unit,line){
"""+'\n'.join(read(f) for f in ['track.js','coach.js','render.js','sound.js','ride.js'])+"""
})("""+read('unit471.json')+','+json.dumps(route())+""")
 jump(0);quality(1);begin();""")
replace('</style></head>',read('panel.css')+'</style></head>')
replace('<div hidden id="checkpoint">','<div id="service" hidden></div><div hidden id="checkpoint">')
(output/'Strancice_V081S9.html').write_text(s,'utf8')
