"""Meter-based road engineering at build time. Never modify the source GeoPackages."""
from pathlib import Path
import base64,gzip,sqlite3
from collections import defaultdict
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
import shapely as sh
from shapely.geometry import LineString,box
from land import geometry

def encode(buf):
    return base64.b64encode(gzip.compress(buf,3,mtime=0)).decode()

def read(db,table):
    for raw,n,k,s,i in db.execute('select geom,name,highway,surface,osm_id from '+table+' order by fid'):
        if raw:
            for pts in geometry(raw):
                if len(pts)>1:
                    yield LineString(pts),n or '',k,s or '',i

def halfwidth(n,k):
    if k=='motorway':return 5.4
    if k=='tertiary':return 3.13
    if k=='track':return 1.68
    if k=='service':return 1.89
    return {'Úzká':1.90,'Průmyslová':2.96,'Ke Školce':2.37,'K Pískovně':2.93,
            'Partyzánská':2.22,'8. května':2.32,'U Parku':2.18,'Březová':2.26,
            'Na Vyhlídce':2.06,'Na Výsluní':2.06,'Příkrá':2.01}.get(n,2.52)

def grid_at(g,x,z):
    return map_coordinates(g,[z*.5,x*.5],order=1,mode='nearest')

def level(raw,ways):
    # Bilinear splats avoid node-density bias. Use a normalized Gaussian along
    # centre lines. Near junctions multiple approaches share a single grade.
    weight=np.zeros_like(raw)
    total=np.zeros_like(raw)
    distance=np.full_like(raw,99.)
    for line,n,k,s,_ in ways:
        if k=='track' or s in ('ground','gravel','grass'):continue
        w=halfwidth(n,k)
        p=np.asarray(line.coords)
        for a,b in zip(p,p[1:]):
            length=np.linalg.norm(b-a)
            if length<.03:continue
            cnt=max(1,int(np.ceil(length/.55)))
            x,z=(a[:,None]+(b-a)[:,None]*(np.arange(cnt)+.5)/cnt)
            y=grid_at(raw,x,z)
            i=np.floor(x/2).astype(int);j=np.floor(z/2).astype(int)
            for u in [0,1]:
                for v in [0,1]:
                    gain=(1-abs(x*.5-i-u))*(1-abs(z*.5-j-v))*length/cnt*min(3,w)
                    idx=((j+v).clip(0,1008),(i+u).clip(0,1008))
                    np.add.at(weight,idx,gain);np.add.at(total,idx,gain*y)
            # Exact distance to the edge of each capsule, including narrow streets.
            l,t=np.maximum(0,(np.minimum(a,b)/2-7).astype(int))
            r,h=np.minimum(1009,(np.maximum(a,b)/2+8).astype(int))
            zz,xx=np.mgrid[t:h,l:r]*2
            dx,dz=b-a
            f=np.clip(((xx-a[0])*dx+(zz-a[1])*dz)/length**2,0,1)
            distance[t:h,l:r]=np.minimum(distance[t:h,l:r],np.hypot(xx-a[0]-dx*f,zz-a[1]-dz*f)-w)
    smooth=lambda a:gaussian_filter(a,2.55,mode='constant',truncate=3.5)
    grade=smooth(total)/np.maximum(smooth(weight),1e-8)
    # Keep a transverse shelf beyond each edge. Feather back over five metres.
    t=np.clip((distance-2.45)/5,0,1)
    w=1-t*t*(3-2*t)
    result=raw+(grade-raw)*w
    return np.round(result*512)/512,distance

def surfaces(ways,paths):
    # Work in planar metric coordinates. Union road sweeps before trimming
    # footways. A T junction must not inherit a kerb across its throat.
    by_type=defaultdict(list)
    walks=[]
    outer=box(0,0,2016,2016)
    centre=box(630,734,1056,1216)
    for line,n,k,s,i in ways:
        w=halfwidth(n,k)
        t=4 if s in ('ground','grass','gravel') or k=='track' else 3 if s=='sett' or n=='náves Četníka J. Bojase' and k=='residential' else 2 if s=='paving_stones' else 1 if n=='Na Vráž' else 0
        # The old centre contains detailed paved pedestrian areas and parking.
        strip=line.buffer(w,quad_segs=5)
        if k=='service' or n=='Náměstí Emila Kolbena':strip=strip.difference(centre)
        by_type[t].append(strip)
        if n in ('Revoluční','Průmyslová','Hrdinů','Rudé armády','K Pískovně'):
            side=1 if n in ('Průmyslová','K Pískovně') else -1
            if n=='Revoluční' and line.coords[0][0]>1200:side=-1
            walk=line.buffer(side*(w+1.48),single_sided=True,quad_segs=4)
            walks.append(walk.difference(centre))
    def merge(s):return sh.union_all(s,grid_size=.003).intersection(outer)
    asphalt=merge([a for layer in by_type.values() for a in layer])
    occupied=sh.GeometryCollection()
    result={}
    for t in (0,1,3,2,4):
        layer=merge(by_type[t]).difference(occupied)
        result[t]=layer
        occupied=sh.union(occupied,layer)
    walk=merge(walks).difference(asphalt)
    result[6]=walk.intersection(asphalt.buffer(.145,quad_segs=3))
    result[5]=walk.difference(result[6])
    # Existing paths remain visible, stopping at the lip of each road.
    path=merge([l.buffer(.8,quad_segs=3) for l,*_ in paths]).difference(centre)
    result[7]=path.difference(asphalt.union(walk))
    # Stripes sit inside the primary carriageway. Shorten them at side streets.
    borders=[]
    for l,n,k,*_ in ways:
        if k!='tertiary':continue
        for sign in (-1,1):
            borders.append(l.offset_curve(sign*2.94).buffer(.052,quad_segs=2))
    result[8]=merge(borders).difference(centre).intersection(asphalt.boundary.buffer(.35))
    return result

def triangulate(layers):
    # Intersect local cells before triangulation to bound aspect ratios and cull by tile.
    tiles=defaultdict(list)
    for kind,layer in layers.items():
        parts=sh.get_parts(sh.make_valid(layer))
        parts=parts[(sh.area(parts)>.001)]
        if not len(parts):continue
        tree=sh.STRtree(parts)
        z,x=np.mgrid[0:2016:16,0:2016:16].reshape(2,-1)
        cells=sh.box(x,z,x+16,z+16)
        ix,ip=tree.query(cells,predicate='intersects')
        clipped=sh.intersection(cells[ix],parts[ip],grid_size=.002)
        triangles=sh.get_parts(sh.constrained_delaunay_triangles(clipped))
        triangles=triangles[sh.area(triangles)>.000001]
        if not len(triangles):continue
        p=sh.get_coordinates(triangles).reshape(-1,4,2)[:,:3]
        for tri,(a,b) in zip(p,(p.mean(axis=1)//32).astype(int)):
            tiles[int(a+128*b)].append([kind,*np.round((tri-[32*a,32*b]).ravel()*500).astype(int).tolist()])
    # 14 bytes per source triangle, 2 mm coordinate steps within the 32 m tile.
    offsets={};data=bytearray()
    for k,v in sorted(tiles.items()):
        offsets[k]=[len(data)//2,len(v)]
        data+=np.asarray(v,'<u2').tobytes()
    print('Road tiles',len(tiles),'triangles',len(data)//14,flush=True)
    return dict(raw=encode(data),tiles=offsets)

def prepare(spec,root):
    with sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True) as db:
        ways=list(read(db,'roads'));paths=list(read(db,'paths'))
    region=spec['region']
    raw=(np.frombuffer(gzip.decompress(base64.b64decode(region['raw'])),'<u2').reshape(1009,1009).astype(float)-32768)/512
    new,d=level(raw,ways)
    # Plane two lifts the verge flush to within 16 mm of the wearing course.
    # Fade out across the outer 3 m, without disturbing the road datum.
    t=np.clip((d-2.85)/3,0,1)
    verge=new+.130*(1-t*t*(3-2*t))
    region['raw']=encode(np.rint(np.stack((new,verge))*512+32768).astype('<u2').tobytes())
    spec['paving']=triangulate(surfaces(ways,paths))
    return raw,new,d

def reshape(spec,grid,raw,new,d):
    # Preserve the built centre and vertical separation between its layers.
    # Shift ground-dependent details along with the new profile. Leave rails
    # and bridge approaches in their original survey frame.
    def delta(x,z):
        change=grid_at(new-raw,x,z)
        gap=np.maximum.reduce([851-z,z-886,876-x,x-950])
        return change*np.clip((gap-2)/6,0,1)
    buf=bytearray(gzip.decompress(base64.b64decode(grid)))
    h=np.frombuffer(buf,'<i2',853*969).reshape(969,853)
    z,x=np.mgrid[732:1216.1:.5,630:1056.1:.5]
    ok=h>-30000
    h[ok]+=np.rint(delta(x,z)[ok]*1000).astype('<i2')
    for key,pair in spec['chunks'].items():
        for i,packed in enumerate(pair):
            data=bytearray(gzip.decompress(base64.b64decode(packed)))
            v=np.frombuffer(data,'<u2').reshape(-1,5)
            if not len(v):continue
            x=v[:,0]/128+600;z=v[:,2]/128+spec['bias']
            y=v[:,1]/512-45
            k=v[:,4]>>8
            shift=delta(x,z)
            # Lift markings with asphalt but recess the legacy asphalt skin.
            shift[k==4]-=.035
            shift*=np.clip((3.5-np.abs(y-grid_at(raw,x,z)))/2,0,1)
            v[:,1]=np.rint(v[:,1]+512*shift).clip(0,65535).astype('<u2')
            pair[i]=encode(data)
    return encode(buf)
