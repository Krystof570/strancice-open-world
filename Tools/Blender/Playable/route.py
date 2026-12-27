from pathlib import Path
import numpy as np,json,sys,gzip,base64
from scipy.ndimage import gaussian_filter1d
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(here.parent/'CompleteWorld'))
from prepare_scene import features,GEO
from shapely.geometry import LineString
source=(root/'Saved/Review/Strancice_V076_prochazka.html').read_text('utf8')
grid=source.split("unzip('")[2].split("'")[0]
data=gzip.decompress(base64.b64decode(grid))
height=np.frombuffer(data,'<i2',969*853).reshape(969,853)/1000
blocked=np.frombuffer(data,'u1',offset=969*853*2).reshape(-1,3409)
roads={int(m['osm_id']):(g.geoms[0],m) for g,m in features(GEO/'strancice_osm.gpkg','roads')}
ids=[39380413,38280844,706995355,706995354,171880190,375923769,375923768,122861819]
points=[]
for k in ids:
    g,r=roads[k]
    if k==122861819:g=g.reverse()
    if points:assert np.linalg.norm(np.subtract(points[-1],g.coords[0]))<.02
    points.extend(g.coords)
assert np.linalg.norm(np.subtract(points[0],points[-1]))<.02
axis=LineString(points)
raw=np.array([axis.interpolate(d).coords[0] for d in np.arange(0,axis.length,.25)])
def route(sigma,offset):
    path=gaussian_filter1d(raw,sigma*4,axis=0,mode='wrap')
    tangent=np.roll(path,-1,0)-np.roll(path,1,0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    right=tangent[:,::-1]*[-1,1]
    return path+right*offset,tangent,right
def verify(path,t,r):
    hits=np.zeros(len(t),bool)
    for i in np.linspace(-2.2,2.2,23):
        for j in np.linspace(-1,1,11):
            a,b=np.round((path+t*i+r*j-[630,732])*8).astype(int).T
            hits|=blocked[b,a].astype(bool)
    return hits
path,t,r=route(4,.55)
assert not verify(path,t,r).any()
a,b=np.round((path-[630,732])*2).astype(int).T
z=height[b,a]
assert z.min()>-30
track=np.roll(path,-140,axis=0)[::4].round(3).tolist()
if __name__=='__main__':
    print(ids,axis.length,z.min(),z.max(),len(track))
    (root/'Saved/Walk/track.json').write_text(json.dumps(track))
