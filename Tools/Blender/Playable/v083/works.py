"""Engineering data for the web build. All coordinates are project metres."""
from pathlib import Path
import math,gzip,base64,json,sqlite3
from collections import defaultdict
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.spatial import cKDTree
import shapely as sh
from land import geometry
from grade import encode
from geometry import refresh
decode=lambda a:gzip.decompress(base64.b64decode(a))
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def rail_y(x):
    return -14.95-.003*(x-910)
def prepare(spec,grid,root):
    reg=spec['region']
    db=sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True)
    platforms={n:next(iter(geometry(g))) for g,n in db.execute('select geom,name from platforms')}
    db.close()
    # Find the connected through route using actual edges, retaining switch nodes.
    graph=defaultdict(list)
    edges=[]
    for a,b,n,k,*_ in reg['lines']:
        if k!='rail':continue
        if a[0]>b[0]:a,b=b,a
        graph[tuple(a)].append(tuple(b))
        edges.append([a,b])
    def find(a,via):
        if not via:return [a]
        x,z=via[0]
        if math.dist(a,(x,z))<.15:return find(a,via[1:])
        if a[0]>x+.2:return
        for b in graph[a]:
            found=find(b,via)
            if found:return [a]+found
    route=find((0.,512.9),[(363.6,710.83),(941.37,878.97),(1145.3,873.57),(1272.64,883.53),(2016,1285.89)])
    assert route
    print('Through route',len(route)-1,sh.LineString(route).length,flush=True)
    dem=(np.frombuffer(decode(reg['raw']),'<u2').reshape(2,1009,1009).astype(float)-32768)/512
    zz,xx=np.mgrid[0:2018:2,0:2018:2]
    # The motorway passes over the north-south road. Lower DEM follows the latter.
    lateral=(xx-267.05)*.975+(zz-1798.35)*.224
    chain=(zz-1798.35)*.975-(xx-267.05)*.224
    w=(1-smooth((np.abs(lateral)-5.8)/6.7))*(1-smooth((np.abs(chain)-16)/14))
    for j in (0,1):
        dem[j]+=w*(26.44-.003*chain+j*.130-dem[j])
    # Interpolate short DMR dropouts alongside tracks; suppress the road deck spikes.
    def sample(x,z):return map_coordinates(dem[0],[z/2,x/2],order=1,mode='nearest')
    E=np.array(edges)
    def cloud(E):
        return np.concatenate([np.linspace(a,b,max(2,int(math.dist(a,b)/.8)+1)) for a,b in E])
    cloud0=cloud(E)
    # Samples on both sides of each switch contribute to the same height field.
    from scipy.ndimage import gaussian_filter
    i,j=np.rint(cloud0.T/2).astype(int)
    wt=np.zeros_like(xx,float);np.add.at(wt,(j,i),1)
    blur=lambda a:gaussian_filter(a,7,mode='constant')
    averaged=blur(dem[0]*wt)/np.maximum(blur(wt),1e-10)
    crossY=float(sample(np.array([1272.64]),np.array([883.53]))[0]+.16)
    def levels(x,z):
        y=map_coordinates(averaged,[z/2,x/2],order=1,mode='nearest')+.158
        core=smooth((x-735)/76)*(1-smooth((x-1036)/64))
        y+=core*(rail_y(x)-y)
        y+=smooth((x-1946)/10)*smooth((1987-x)/11)*(-24.24-.011*(x-1930)-y)
        return y+(crossY-.008*(x-1272.64)-y)*(1-smooth((abs(x-1273)-9)/32))
    cloud_y=levels(*cloud0.T)
    tree=cKDTree(cloud0)
    d,idx=tree.query(np.c_[xx.ravel(),zz.ravel()],distance_upper_bound=10)
    close=d<10
    x,z=xx.ravel()[close],zz.ravel()[close]
    dist=d[close];rail=cloud_y[idx[close]]
    blend=(1-smooth((dist-3.1)/5))*(1-smooth((x-1950)/10)*smooth((1983-x)/10))
    for j in (0,1):
        dem[j].ravel()[close]+=blend*(rail-.336-dem[j].ravel()[close])
    # Seal the crossing to exactly the same plane on both sides.
    w=smooth((13-abs(xx-1272))/6)*smooth((14-abs(zz-881))/6)
    for j in (0,1):
        dem[j]+=w*(crossY-.008*(xx-1272.64)-.158+j*.13-dem[j])
    # Where the short spur shares pavement, set the running surface flush.
    w=smooth((22-abs(xx-1050))/10)*smooth((14-abs(zz-892))/8)
    for j in (0,1):
        dem[j]+=w*(-15.39-.001*(xx-1050)-.146+j*.13-dem[j])
    reg['raw']=encode(np.rint(dem*512+32768).astype('<u2').tobytes())
    hp=levels(*E.reshape(-1,2).T).reshape(-1,2)
    spec['rail83']={'profile':np.round(hp,4).tolist(),'line':route,'platform':platforms}
    # Reposition the low diagonal steel railing by the square with its mask.
    buf=bytearray(decode(grid))
    mask=np.frombuffer(buf,'u1',offset=853*969*2).reshape(-1,3409)
    j,i=np.mgrid[1820:1900,2320:2400]
    x,z=630+i/8,732+j/8
    take=(abs((x-923)*.77-(z-961.7)*.638)<.56)&(z>=961.25)&(z<967.9)&(mask[j,i]>0)
    u,v=j[take],i[take]
    old=mask[u,v].copy();mask[u,v]=0
    # The third bollard sits on a foot route. Shift it along the row.
    third=((u>=1848)&(u<=1853)&(v>=2353)&(v<=2357)).astype(int)
    mask[u-2*third,v+13-2*third]=old
    # Match the route hint to the actual usable side of the narrow street.
    def adjust(p):
        a,b=p
        if 914.8<a<915.2 and 937.9<b<938.3 or 906.8<a<907 and 926.4<b<926.6:
            return [round(a-.43,3),round(b+.30,3)]
        if abs(a-1424.75)<.02 and abs(b-1023.72)<.02:return [1425.15,1022.46]
        return p
    for l in reg['lines']:
        if l[2]=='Ulička' or l[3]=='service':l[:2]=[adjust(p) for p in l[:2]]
    # Remove baked rails by material and distance, retaining walkways and gantries.
    rails=[0x3f5776,0x4c5256,0x989a9b,0x7c99a4,0xa5b8bf]
    for key,pair in spec['chunks'].items():
        for lod,encoded in enumerate(pair):
            data=bytearray(decode(encoded))
            off=spec['batches'][key][lod][0]
            v=np.frombuffer(data,'<u2',off//10*5).reshape(-1,5)
            if not len(v):continue
            x,y,z=(v[:,:3]/[128,512,128]+[600,-45,spec['bias']]).T
            if z.min()>970 or z.max()<800:continue
            col=v[:,3:].copy().view('uint8').reshape(-1,4).copy().view('<u4').ravel()
            sel=np.isin(col,[0x2e2b2b,0x888884])&(abs((x-923)*.77-(z-961.7)*.638)<.26)&(z>961.48)&(z<967.66)&(y<-10.6)&(y>-11.95)
            v[sel,0]+=208
            third=sel&(abs(z-963.34)<.08)
            v[third,0]-=32
            v[third,2]-=32
            d,k=tree.query(np.c_[x,z],distance_upper_bound=3.9)
            near=(d<3.9)&((col>>24)==1)
            g=cloud_y[k[near]]-.334
            v[near,1]=np.rint(512*(45+np.minimum(y[near],g+smooth((d[near]-2.76)/1.14)*np.maximum(0,y[near]-g))))
            v[near,3:]=[0x6e76,0x1e63]
            apron=(((x>913)&(x<984)&(z>843)&(z<852))|
                   ((x>872)&(x<920)&(z>883)&(z<894))|
                   ((x>897)&(x<913)&(z>890)&(z<901)))
            v[apron&~near&((col>>24)==1),3:]=[0xa6ab,0x179e]
            pair[lod]=encode(data)
    removed=[0,0]
    def keep(p,c,lod):
        col=c.copy().view('<u4').ravel()
        x,y,z=p.mean(1).T
        candidate=np.isin(col,rails)&(y<-9)&(z<900)
        drop=np.zeros(len(x),bool)
        if candidate.any():
            d,_=tree.query(np.c_[x[candidate],z[candidate]],distance_upper_bound=1.86)
            drop[candidate]=d<1.86
        # Legacy painted platform edges, below the new boarding surface.
        drop|=np.isin(col,[0x43a7c6,0x58698a0])&(x>808)&(x<1036)&(z>853)&(z<877.2)&(y<-14)&(y>-15.25)
        removed[lod]+=int(drop.sum())
        return ~drop
    refresh(spec,keep)
    print('Rail faces replaced',removed,'barrier cells moved',len(u),flush=True)
    return encode(buf)
