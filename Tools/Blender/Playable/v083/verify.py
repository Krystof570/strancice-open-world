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
f=np.array(rect)
t=sh.STRtree(list(homes.values()))
assert not t.query(f,predicate='intersects').size
print('Fence/building overlap count 0. Estimated street frontage, metres',round(sum(2*(p[4]-.116) for p in data['gardens']),1))
print('Distinct streets',len({p[-1] for p in data['gardens']}))
dem=(np.frombuffer(decode(data['region']['raw']),'<u2').reshape(2,1009,1009).astype(float)-32768)/512
def sample(g,x,z):
    a,b=(x*.5).clip(0,1007.999999),(z*.5).clip(0,1007.999999)
    i,j=a.astype(int),b.astype(int);u,v=a-i,b-j
    return (1-np.maximum(u,v))*g[j,i]+np.minimum(u,v)*g[j+1,i+1]+np.maximum(u-v,0)*g[j,i+1]+np.maximum(v-u,0)*g[j+1,i]
results=[]
for i,path in enumerate(data['railways']):
    p=np.asarray(path)
    steps=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
    abscissa=np.r_[0,np.cumsum(steps)]
    a=np.linspace(0,abscissa[-1],int(np.ceil(abscissa[-1]*4))+1)
    x,z,y,angle=[np.interp(a,abscissa,r) for r in p.T[:4]]
    rail=np.array([[x-d*np.sin(angle),z+d*np.cos(angle)] for d in [-.7175,.7175]])
    gauge=np.linalg.norm(rail[0]-rail[1],axis=0)
    assert np.max(abs(gauge-1.435))<1e-8
    drift=np.diff(p[:,2])/steps
    clear=(x<630)|(x>=1056)
    outside=clear&(abs(x-1272)>6)&(abs(x-1966)>18)
    grass=np.maximum.reduce([sample(dem[1],x-d*np.sin(angle),z+d*np.cos(angle)) for d in [-1.4,-.75,0,.75,1.4]])
    clash=outside&(grass>y-.25)
    results.append([i,round(a[-1],2),len(a),round(max(abs(drift))*1000,3),round(max(abs(np.diff(drift)))*1000,3),int(outside.sum()),int(clash.sum())])
    if clash.any():print('Verge above bed',i,x[clash].min(),x[clash].max(),(grass-y)[clash].max())
    if i<2:
        for xx in [173,1273,1966]:
            j=np.argmin(abs(x-xx))
            print('Rail head',i,round(x[j],2),round(z[j],2),round(y[j],3),'DEM road delta',round(y[j]-sample(dem[0],x[j],z[j])-.146,3))
print('Routes',results)
print('Total',np.sum(results,axis=0))
with (root/'docs/v083/koleje.csv').open('w',encoding='utf-8-sig') as file:
    w=csv.writer(file,delimiter=';')
    w.writerow(['osa','délka_m','měření_rozchodu','max_sklon_promile','max_změna_sklonu_promile','profil_mimo_jádro_a_křížení','kolize_terén'])
    w.writerows(results)
