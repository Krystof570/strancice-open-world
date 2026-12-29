"""Reproduce the geometry checks against the supplied offline web build. No JS execution."""
import argparse
import base64
import collections
import ctypes
import gzip
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import shapely as sh
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("game", type=Path, help="Strancice_V08.html or Strancice_V08.zip")
parser.add_argument("--root", type=Path, default=here.parents[1], help="checkout root")
args = parser.parse_args()
root = args.root.resolve()
src = root / 'Tools/Blender/Playable/v08'
geo = root / 'Geo/Processed'
sys.path.insert(0, str(src))
import land

if args.game.suffix.lower() == ".zip":
    with zipfile.ZipFile(args.game) as archive:
        raw = archive.read('Strancice_V08.html')
else:
    raw = args.game.read_bytes()
print('SHA256', hashlib.sha256(raw).hexdigest())
html = raw.decode('utf-8-sig').replace('\r\n', '\n')
spec = json.JSONDecoder().raw_decode(html.split('const spec=', 1)[1])[0]
region = spec['region']
assert spec['bias'] == 718 and spec['north'] == 732
for file in src.glob('*.js'):
    assert file.read_text(encoding="utf-8").strip() in html, file
fresh = land.pack(geo)
def unpack(b):
    return gzip.decompress(base64.b64decode(b))

for key in ('homes','lines','cover','ponds'):
    assert region[key] == json.loads(json.dumps(fresh[key])), key
assert unpack(region['raw']) == unpack(fresh['raw'])
print('Ověřeny vrstvy i moduly V0.8')
grid = np.frombuffer(unpack(html.split('const grid=await unzip("')[1].split('"')[0]),
                     '<i2', 853*969).reshape(969,853)/1000.
dem = (np.frombuffer(unpack(region['raw']), '<u2').reshape(1009,1009).astype(float)-32768)/512

def core(x,z):
    return 630 <= x < 1056 and 734 <= z < 1216

def height(x,z):
    m,u,v = (grid,2*(x-630),2*(z-732)) if core(x,z) else (dem,min(1007.999,max(0,x/2)),min(1007.999,max(0,z/2)))
    i,j = int(u),int(v)
    u,v = u-i,v-j
    return (1-v)*((1-u)*m[j,i]+u*m[j,i+1])+v*((1-u)*m[j+1,i]+u*m[j+1,i+1])

for x,z in [(719.9,735.38),(859.2,1215.74),(859.2,1216)]:
    print('height',x,z,round(height(x,z),3))
roads = MultiLineString([[a,b] for a,b,n,k,t in region['lines'] if k not in ('paths','rail')])
hrdinu = MultiLineString([[a,b] for a,b,n,k,t in region['lines'] if n=='Hrdinů'])
print('Stojany od osy', [round(hrdinu.distance(Point(x,z)),3) for x,z in [(1270.61,872.4),(1275.39,889.6)]])
count = total = 0
with sqlite3.connect((geo/'strancice_ruian.gpkg').as_uri()+'?mode=ro', uri=True) as db:
    for name, blob in db.execute('select name,geom from street_names_ruian'):
        line = MultiLineString(land.geometry(blob)).intersection(box(0,0,2016,2016))
        pts = sh.line_interpolate_point(line,np.arange(0,line.length,1.))
        dist = sh.distance(pts,roads)
        total += len(pts)
        if np.mean(dist<=4)<.9:
            count += 1
            print(name, round(np.mean(dist<=4)*100,1),round(dist.max(),1))
print('Vzorky a ulice pod 90 %',total,count)

# Project the high-detail static buffers on a 25 cm grid with origin X=653, Z=734.
top = np.full((2000,2000),-100,dtype='f')
color = np.zeros((2000,2000,4),dtype='uint8')
triangles = 0
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    dll = Path(temp).resolve()/'projection.so'
    subprocess.run(['g++','-O3','-fPIC','-shared',str(here/'projekce.cpp'),'-o',str(dll)],check=True)
    lib = ctypes.CDLL(str(dll))
    lib.project.restype = None
    ptr = ctypes.c_void_p
    lib.project.argtypes = [ptr,ptr,ctypes.c_int,ptr,ptr]
    for key,pair in spec['chunks'].items():
        offset,stride,n,_ = spec['batches'][key][0]
        data = unpack(pair[0])
        idx = np.frombuffer(data,dtype='<u'+str(stride),count=n,offset=offset).astype('uint32')
        if not (0 < n < 2**31 and n%3==0 and int(idx.max())*10+10<=offset):
            raise ValueError('Neplatné indexy')
        lib.project(data,idx.ctypes.data,n,top.ctypes.data,color.ctypes.data)
        triangles += n//3
print('Trojúhelníky',triangles)
gaps = []
centres = sampled = no_door = 0
for coords,ident,floors,kind in region['homes']:
    p = Polygon(coords)
    a,b,c,d = p.bounds
    if not core((a+c)/2,(b+d)/2):
        no_door += int(str(ident)!='14546574' and math.dist(*coords[:2])<2.1)
        continue
    centres += 1
    if a<653 or c>1056 or b<734 or d>1216:
        continue
    z,x = np.mgrid[int((b-734)*4):math.ceil((d-734)*4),int((a-653)*4):math.ceil((c-653)*4)]
    X,Z = 653+(x+.5)/4,734+(z+.5)/4
    h = top[z,x][sh.contains_xy(p.buffer(-.35),X,Z)]
    if not h.size:
        continue
    sampled += 1
    ground = np.median([height(*a) for a in coords[:-1]])
    if np.mean(h>ground+2)<.55:
        gaps.append(ident)
    if str(ident) in ('14545101','14544679','27498506','26715023','26715031','14544661'):
        mask = sh.contains_xy(p.buffer(-1.),X,Z)
        dx,dz = 2*(top[z,x+1]-top[z,x-1]),2*(top[z+1,x]-top[z-1,x])
        slope = np.hypot(dx,dz)
        angle = np.degrees(np.arctan2(dz,dx))%180
        modes = collections.Counter(np.rint(angle[mask & (slope>.13) & (slope<1.6)]).astype(int)%180)
        print(ident,'ploché %',round(100*np.mean(slope[mask]<.07),1),
              'směr vrstevnic',[(int(k),v) for k,v in modes.most_common(2)])
print('Jádro, odečty, kandidáti mezer, první hrana pod 2,1 m',centres,sampled,len(gaps),no_door)
print('Prověřit',gaps)
