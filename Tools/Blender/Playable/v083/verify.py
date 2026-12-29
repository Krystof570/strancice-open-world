"""Measure built paving, not the source buffers. Run after world.cjs."""
from pathlib import Path
import numpy as np
import shapely as sh
import json
import gzip,base64
root=Path.cwd()
dst=root/'Saved/Review'
def decode(s):return gzip.decompress(base64.b64decode(s))
import csv
data=json.loads((dst/'Strancice_V083.html').read_text('utf8').split('const spec=')[1].split(';')[0])
paving=data['paving']
raw=np.frombuffer(decode(paving['raw']),'<u2').reshape(-1,7)
tris=raw[:,1:].astype(float).reshape(-1,3,2)/500
for k,(offset,n) in paving['tiles'].items():
    tris[offset//7:offset//7+n]+=[int(k)%128*32,int(k)//128*32]
world=sh.polygons(tris)
tree=sh.STRtree(world[raw[:,0]<8])
def check(title,poly):
    i,j=tree.query(poly,predicate='intersects')
    areas=sh.area(sh.intersection(poly[i],tree.geometries[j]))
    print(title,len(poly),'positive areas',np.sum(areas>1.e-6),'total m2',np.sum(areas))
    assert areas.sum()<1.e-5
homes={str(i):sh.Polygon(p) for p,i,*_ in data['region']['homes']}
def audit(name):
    with open(root/'docs/v081-audit'/name,encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
check('Listed buildings',np.array([homes[row['ID']] for row in audit('pruniky.csv')]))
check('All footprints',np.array(list(homes.values())))
rect=[]
for x,z,u,v,w,d in json.loads((dst/'fences083.json').read_text()):
    rect.append(sh.Polygon([(x+a*u-b*v,z+a*v+b*u) for a,b in [(-w,d),(w,d),(w,-d),(-w,-d)]]))
check('Fences including 17 regression sites',np.array(rect))
print('Checked',len(world),'facets including paint and pond rim')
