"""OSM planar graph, smooth rail formation, local DMR constraints and supplementary paving."""
import math,sqlite3,gzip,base64
import numpy as np
from scipy.interpolate import CubicSpline,CubicHermiteSpline
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
import shapely as sh
import grade,land
def decode(s):return gzip.decompress(base64.b64decode(s))

def prepare(spec,root):
    db=sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True)
    region=spec['region']
    dem=(np.frombuffer(decode(region['raw']),'<u2').reshape(2,1009,1009).astype(float)-32768)/512
    data={int(i):sorted(land.geometry(b)[0]) for i,b in db.execute("select osm_id,geom from rail where railway='rail'")}
    def path(*ids):
        out=[]
        for i in ids:
            p=data.pop(i)
            if out:assert out.pop()==p[0]
            out+=p
        return np.array(out)
    # First two through tracks, then station loops, crossings and industrial spur.
    lines=[path(1550522332,49532513,282478595,345022083,345022120,39380407,282467092),
           path(282478592,1550522331,1550522333,345022082,345022087,282467090,282467086,345022115),
           path(282471246),path(282471242,282471254,1550522334),
           path(282471247),path(282471250),path(282471240),path(282471249),path(282471259),path(164407399)]
    assert not data
    tangent={}
    curves=[]
    for i,arr in enumerate(lines):
        x,z=arr.T
        curve=CubicSpline(x,z,bc_type='natural')
        deriv=curve(x,1)
        for j,q in enumerate(arr):
            if tuple(q) in tangent:deriv[j]=tangent[tuple(q)]
            else:tangent[tuple(q)]=deriv[j]
        curves.append(CubicHermiteSpline(x,z,deriv))
    axis=np.arange(2017)
    def sample(x,z):return map_coordinates(dem[0],[z/2,x/2],order=1,mode='nearest')
    raw=np.mean([sample(axis,c(axis)) for c in curves[:2]],axis=0)+.26
    # Avoid fitting bridge deck and underpass to each other.
    for a,b in [(136,211),(1930,2000)]:
        raw[a:b]=np.linspace(raw[a],raw[b],b-a+1)[:-1]
    y=gaussian_filter1d(raw,37,mode='nearest')
    def anchor(a,value,width):
        nonlocal y
        y+=(value-y[a])*np.exp(-.5*((axis-a)/width)**2)
    anchor(173,-18.48,62)
    anchor(952,-14.99,85)
    anchor(1273,float(sample(np.array([1273]),np.array([881]))[0]+.149),52)
    # Slightly raised rail bridge over the eastern road.
    anchor(1966,-24.39,53)
    def ease(t):
        k=np.clip(t,0,1)
        return k*k*(3-2*k)
    # Match the boarding edge and all through tracks in the station.
    y+=ease((axis-733)/76)*ease((1112-axis)/76)*(-14.95-.003*(axis-910)-y)
    sy=CubicSpline(axis,y)
    sp=np.arange(439)
    special=gaussian_filter1d(sample(sp,curves[-1](sp))+.24,31)
    w=np.clip((sp-313)/124,0,1);special+=(y[:439]-special)*w*w*(3-2*w)
    spur=CubicSpline(sp,special)
    rails=[];dense=[];tree=None
    for i,(arr,c) in enumerate(zip(lines,curves)):
        X=arr[:,0]
        xs=np.r_[np.concatenate([np.linspace(a,b,math.ceil((b-a)*1.25),endpoint=False) for a,b in zip(X,X[1:])]),X[-1]]
        xyz=np.stack([xs,c(xs), (spur if i==9 else sy)(xs)],1)
        dense.append(xyz)
        # One shared normal at each joint. Labels suppress duplicate turnout bearers.
        dx=np.hypot(np.diff(xs),np.diff(xyz[:,1]))
        select=[0];s=0
        for j,l in enumerate(dx,1):
            s+=l
            if s>=3 or xs[j] in X:select.append(j);s=0
        out=xyz[select]
        dist=np.full(len(out),99.) if tree is None else tree.query(out[:,:2])[0]
        tree=cKDTree(np.concatenate(dense)[:,:2])
        rails.append(np.column_stack([out,np.arctan(c(out[:,0],1)),np.minimum(9,dist)]).round(5).tolist())
    region['lines']=[e for e in region['lines'] if e[3]!='rail']
    for arr in lines:
        for a,b in zip(arr,arr[1:]):
            pts=np.linspace(a,b,math.ceil(math.dist(a,b)/20)+1).round(3).tolist()
            region['lines'] += [[p,q,'','rail',''] for p,q in zip(pts,pts[1:])]
    spec['railways']=rails
    def sub(i,a,b):return [r[:3] for r in rails[i] if a<=r[0]<=b]
    route=sub(0,0,363.59)+sub(2,363.6,1145.3)+sub(0,1145.31,2016)
    assert max(np.diff(np.array(route)[:,0]))<5
    # Cut the visible ground under the ballast only. Keep the two independent
    # levels at road bridges. Blend through a shoulder into the original verge.
    cloud=np.concatenate(dense)
    z,x=np.mgrid[0:2017:2,0:2017:2]
    near=np.zeros_like(x,bool)
    j,k=np.rint(cloud[:,:2].T/2).astype(int)
    for a in range(-4,5):
        for b in range(-4,5):near[k+a,(j+b).clip(0,1008)]=True
    xx,zz=x[near],z[near]
    d,idx=tree.query(np.c_[xx,zz])
    top=cloud[idx,2]
    fade=np.clip((7.3-d)/3.7,0,1)
    fade*=np.clip((abs(xx-1966)-11)/7,0,1)
    fade*=np.clip((abs(xx-1272)-4)/3,0,1)
    dem[1,near]+=(top-.48-dem[1,near])*fade*fade*(3-2*fade)
    # One at-grade surface at Hrdinů, from the same analytic profile.
    fade=np.clip((19-abs(z-881))/11,0,1)*np.clip((16-abs(x-1272))/8,0,1)
    for g,h in zip(dem,[.154,.44]):g+=(sy(x)-h-g)*fade*fade*(3-2*fade)
    # Preserve the road below the motorway and the eastern rail bridge.
    for X,Z,u,v,A,B in [(266.4,1799,-.226,.974,34,41),(1967,1258,-.491,.871,17,25)]:
        t=(x-X)*u+(z-Z)*v
        lateral=(x-X)*v-(z-Z)*u
        ends=np.array([-A,B])
        low,high=sample(X+ends*u,Z+ends*v)
        if X>1900:low,high=-29.74,-30.33
        print('Underpass',X,low,high)
        target=low+(high-low)*(t+A)/(A+B)
        fade=np.clip(np.minimum(t+A,B-t)/12,0,1)*np.clip((12-abs(lateral))/6,0,1)
        for g in dem:g+=(target-g)*fade*fade*(3-2*fade)
    # Keep the sidetrack, apron, and intersecting access road at one level.
    fade=ease((26-abs(x-1050))/14)*ease((14-abs(z-892))/8)
    for g,h in zip(dem,[.152,.43]):g+=(sy(x)-h-g)*fade
    region['raw']=grade.encode(np.rint(dem*512+32768).astype('<u2').tobytes())
    return route,db

def paving(spec,db):
    p=spec['paving']
    def unpack(p):
        return {int(k):np.frombuffer(decodebuf,'<u2',n*7,a*2).reshape(-1,7) for k,(a,n) in p['tiles'].items()}
    decodebuf=decode(p['raw']);old=unpack(p)
    blocks=[]
    for key,arr in old.items():
        if 19<=key%128<=33 and 22<=key//128<=38:
            blocks.extend(sh.polygons(arr[arr[:,0]<8,1:].reshape(-1,3,2)/500+[key%128*32,key//128*32]))
    box=sh.box(630,734,1056,1216)
    houses=[sh.Polygon(r).buffer(.07) for r,*_ in spec['region']['homes'] if box.intersects(sh.Polygon(r))]
    extra=[l.buffer(grade.halfwidth(n,k),quad_segs=5) for l,n,k,*_ in grade.read(db,'roads') if (k=='service' or n=='Náměstí Emila Kolbena') and l.intersects(box)]
    layer=sh.union_all(extra).intersection(box).difference(sh.union_all(blocks+houses).buffer(.004))
    new=grade.triangulate({2:layer})
    decodebuf=decode(new['raw'])
    for k,arr in unpack(new).items():old[k]=np.vstack([old[k],arr]) if k in old else arr
    buf=bytearray();p['tiles']={}
    for k,arr in sorted(old.items()):
        p['tiles'][str(k)]=[len(buf)//2,len(arr)]
        buf.extend(arr.tobytes())
    p['raw']=grade.encode(buf)
def guard(spec):
    """Constrain the verge nodes of the nine failing cells, including adjacent triangles.
    Dense subsampling catches differences between grid interpolation and the spline.
    Outside the local tiles the two height fields remain byte-identical.
    """
    r=spec['region']
    dem=(np.frombuffer(decode(r['raw']),'<u2').reshape(2,1009,1009).astype(float)-32768)/512
    old=dem[1].copy()
    for X,Z in [(256,1792),(224,1792),(256,1760),(224,1760),(608,1984),(1760,736),(1568,800),(1280,832),(1824,1152)]:
        z,x=np.mgrid[Z:Z+32:.125,X:X+32:.125]*.5
        i,j=x.astype(int),z.astype(int)
        u,v=x-i,z-j
        h=old[j,i]*(1-np.maximum(u,v))+old[j+1,i+1]*np.minimum(u,v)+old[j,i+1]*np.maximum(0,u-v)+old[j+1,i]*np.maximum(0,v-u)
        road=map_coordinates(dem[0],[z,x],order=3,prefilter=False,mode='nearest')
        drop=np.maximum(h-road-.059,0)
        for c,d in ((0,0),(1,0),(1,1),(0,1)):
            np.minimum.at(dem[1],(j+c,i+d),old[j+c,i+d]-drop)
    print('Local subgrade corrections',np.count_nonzero(old>dem[1]),np.max(old-dem[1]))
    r['raw']=grade.encode(np.rint(dem*512+32768).astype('<u2').tobytes())
