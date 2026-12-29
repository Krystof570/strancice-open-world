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

from insert import install
s=install(s,lambda n:(here/n).read_text('utf8'),route())
(output/'Strancice_V081S9.html').write_text(s,'utf8')
