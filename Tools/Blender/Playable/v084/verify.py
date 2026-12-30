"""Fail if the upgrade edits the base map, train paths, or collision data."""
from pathlib import Path
import hashlib,json
from math import hypot
def input_data(v):
    raw=Path('Saved/Review/Strancice_V0'+v+'.html').read_text()
    spec=raw.split('const spec=')[1].split(';')[0]
    grid=raw.split('const grid=await unzip("')[1].split('"')[0]
    data=raw.split('const train=await (async function(unit,line){')[1].split(' jump(0);quality(')[0]
    train=data[data.rindex('})({'):]
    return spec,grid,train
a=input_data('83')
b=input_data('84')
assert a==b
for k,t in zip(['spec','grid','train'],a):print(k,len(t),hashlib.sha256(t.encode()).hexdigest())
spec=json.loads(b[0])
for k in ['railways','tiles','lifts','gardens','route','pavement']:print(k,len(spec[k]))
for k in ['homes','ponds','lines','cover']:print(k,len(spec['region'][k]))
print('rail centrelines (m)',round(sum(hypot(a[0]-b[0],a[1]-b[1]) for way in spec['railways'] for a,b in zip(way,way[1:])),1))
print('PASS identical map, height/collision grid and train payloads')
