"""V082 metric terrain, obstacle mask and course construction."""
import base64,gzip,sqlite3
import numpy as np
import shapely as sh
from shapely import Point,Polygon,LineString
from scipy.ndimage import gaussian_filter
import grade
from grade import grid_at,encode

def ease(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)

def names(n,k,x,z):
    if not n and k=='residential':
        if 1213<=x<1335 and 1665<=z<=1701:return 'Na Vyhlídce'
        if 1194<=x<1303 and 1406<=z<=1597:return 'Na Vráž'
    return n

def prepare(spec,root):
    r=spec['region']
    for l in r['lines']:l[2]=names(l[2],l[3],*l[0])
    with sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True) as db:
        ways=[(l,names(n,k,l.centroid.x,l.centroid.y),k,s,i) for l,n,k,s,i in grade.read(db,'roads')]
        paths=list(grade.read(db,'paths'))
    raw=(np.frombuffer(gzip.decompress(base64.b64decode(r['raw'])),'<u2').reshape(1009,1009).astype(float)-32768)/512
    new,d=grade.level(raw,ways)
    # A second low-pass on all approaches together. Taper the correction at the
    # edge of the shelf, protect the fixed rail/stair datum and cap cut & fill.
    z,x=np.mgrid[:2018:2,:2018:2]
    rail=np.maximum.reduce([851-z,z-886,876-x,x-950])
    blend=(1-ease((d-1.6)/4))*ease((rail-2)/8)
    # These approaches already had a gentler longitudinal grade in V081.
    # Feather to that solution across the verge instead of smoothing twice.
    for left,top,right,bottom in [(661,460,720,579),(1130,799,1264,863),(774,898,850,970)]:
        blend*=ease(np.maximum.reduce([left-x,x-right,top-z,z-bottom])/14)
    for sigma in (1.42,1.14):
        new+=blend*np.clip(gaussian_filter(new,sigma)-new,-.15,.15)
    verge=new+.130*(1-ease((d-2.85)/3))
    pond=next(Polygon(p) for p in r['ponds'] if Polygon(p).contains(Point(1361,829)))
    a,b,c,e=pond.bounds
    window=np.s_[int(b/2)-5:int(e/2)+6,int(a/2)-5:int(c/2)+6]
    dist=sh.distance(pond,sh.points(x[window],z[window]))
    # Every DEM triangle touching the polygon lies below the water plane.
    water=round(float(np.median(new[window][(dist>0)&(dist<2.83)]))*512)/512
    spec['lake']=[a,b,c,e,water]
    for g in (new,verge):
        old=g[window]
        rim=water-.05+.25*ease((dist-2.85)/1.9)
        old[:]=rim+(old-rim)*ease((dist-4.8)/4)
    r['raw']=encode(np.rint(np.stack((new,verge))*512+32768).astype('<u2').tobytes())
    layers=grade.surfaces(ways,paths)
    houses={int(i):sh.make_valid(Polygon(p)) for p,i,*_ in r['homes']}
    # A continuous walking strip on the tight inside edge of Průmyslová.
    neck=houses[48026361].buffer(1.43).intersection(sh.box(615,596,632,606))
    cut=layers[0].intersection(neck)
    layers[0]=layers[0].difference(neck)
    strip=layers[5].union(layers[6]).union(cut)
    layers[6]=strip.intersection(layers[0].buffer(.145))
    layers[5]=strip.difference(layers[6])
    layers[8]=layers[8].difference(neck)
    # Forecourt and shop pedestrian connections stop at the carriageway.
    pads=[Polygon(p) for p in (
        [(848,894.52),(866,894.87),(874,895.22),(874,899.35),(848,898.92)],
        [(755.03,974.83),(758.09,972.67),(760.93,979.45),(752.91,983.81),(746.4,988.55),(739.42,994.19),(733.55,997.19),(733.04,995.44),(755.12,976.81)],
        [(733,995.31),(743.8,986.12),(750.3,981),(754.7,977.4),(755.66,979.73),(734,997.28)],
        [(732.54,1002),(731.48,1006.9),(729.72,1006.5),(730.61,1002)])]
    layers[7]=layers[7].union(sh.union_all(pads).difference(sh.union_all([layers[k] for k in range(7)])))
    layers[9]=pond.buffer(3.35).difference(pond)
    avoid=sh.union_all(sh.buffer(list(houses.values()),.09,quad_segs=3),grid_size=.002)
    for k,g in layers.items():
        layers[k]=sh.difference(g,avoid,grid_size=.002)
    spec['paving']=grade.triangulate(layers)
    return raw,new,d

def finish(spec,grid,params):
    raw,new,d=params
    buf=bytearray(gzip.decompress(base64.b64decode(grid)))
    h=np.frombuffer(buf,'<i2',853*969).reshape(969,853)
    z,x=np.mgrid[732:1216.1:.5,630:1056.1:.5]
    edge=np.minimum.reduce([x-630,1056-x,z-734,1216-z])
    w=ease(edge/3)
    print('Invalid core samples',int((h<=-30000).sum()),'lake',spec['lake'])
    w[h<=-30000]=0
    target=grid_at(new+.130*(1-ease((d-2.85)/3)),x,z)
    h[:]=np.rint(h*w+(1-w)*1000*target)
    assert h.min()>-30000
    from structures import frontages,remove_old
    frontages(spec,buf)
    remove_old(spec)
    return encode(buf)
