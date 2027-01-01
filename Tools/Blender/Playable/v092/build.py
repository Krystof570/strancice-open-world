"""Street front reconstruction from RC rings and author-selected ortho interpretations."""
from pathlib import Path
import csv
import json
import sys
import math
import numpy as np
import shapely as sh
from shapely import affinity

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v086'))
from build import read_game
from aprons import improve
REVIEW=Path('Saved/Review')

def canopy(ring,style):
    # Split the actual non-rectangular plan against facets of a local pitched
    # or hipped envelope. Gable infills use exactly the same boundary heights.
    poly=sh.Polygon(ring)
    assert poly.is_valid and poly.area>1
    i=style['edge']
    x,z=ring[i-1]
    dx,dz=np.subtract(ring[i],[x,z])
    length=math.hypot(dx,dz)
    assert length>2.65,(style,length)
    co,si=dx/length,dz/length
    shape=affinity.affine_transform(poly,[co,si,-si,co,0,0])
    l,t,r,b=shape.bounds
    w,d=r-l,b-t
    shape=affinity.translate(shape,-l,-t)
    rise=style['rise']
    style['sign']=-1 if poly.exterior.is_ccw else 1
    style['pitch']=round(rise*2/d,5)
    planes=[(0,0,0)]
    if rise:
        planes=[(0,2/d,0),(0,-2/d,2)]
        if style['roof']=='hip':
            run=min(w*.38,d*.5)
            planes.extend([(1/run,0,0),(-1/run,0,w/run)])
    out=[]
    area=0
    def xyz(a,c,h):
        return [round((a+l)*co-(c+t)*si,5),round(h,5),round((a+l)*si+(c+t)*co,5)]
    def cut(face,p,q):
        # Half-plane bounded by the intersection of two roof planes.
        A,B,C=np.subtract(p,q)
        L=math.hypot(A,B)
        u,v=A/L,B/L
        def at(a,b):
            return ((a-C/L)*u-b*v,(a-C/L)*v+b*u)
        return sh.intersection(face,sh.Polygon([at(-200,-200),at(0,-200),at(0,200),at(-200,200)]))
    for p in planes:
        part=shape
        for other in planes:
            if other!=p:
                part=cut(part,p,other)
        A,B,C=p
        point=lambda a,c:xyz(a,c,rise*(A*a+B*c+C))
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            if tri.area<1e-7:continue
            area+=tri.area
            out.append([point(a,c) for a,c in list(tri.exterior.coords)[:3]])
    # Project each exterior edge separately to avoid floating point cracks
    # where a boolean clip produces a GeometryCollection.
    coords=list(shape.exterior.coords)
    for start,end in zip(coords,coords[1:]):
        p,q=np.array([*start,1]),np.array([*end,1])
        values={0.,1.}
        for j,plane in enumerate(planes):
            for other in planes[:j]:
                delta=np.subtract(plane,other)
                denom=delta@(q-p)
                if abs(denom)>1e-8:
                    k=round(float(-(delta@p)/denom),8)
                    if 0<k<1:values.add(k)
        knots=sorted(values)
        def boundary(k):
            point=p+(q-p)*k
            h=rise*min(plane@point for plane in planes)
            return xyz(*point[:2],max(h,0)),xyz(*point[:2],0)
        for k,m in zip(knots,knots[1:]):
            a,bottom=boundary(k)
            c,base=boundary(m)
            face=[a,c]
            if c!=base:face.append(base)
            if a!=bottom:face.append(bottom)
            if len(face)>2 and base!=bottom:out.append([*face,'wall'])
    assert abs(poly.area-area)<.001
    return out

def assemble(spec):
    homes={id:(ring,levels) for ring,id,levels,_ in spec['region']['homes']}
    models={}
    with (HERE/'fronts.csv').open() as f:
        for style in csv.DictReader(f):
            key=style.pop('id')
            ring,levels=homes[key]
            assert int(key) not in spec['arch84']['custom'] and key not in models
            assert levels and levels<=3
            for k in ('edge','bays','entry'):style[k]=int(style[k])
            for k in ('cover','wall','trim'):style[k]=int(style[k],16)
            style.pop('source')
            style['rise']=float(style['rise'])
            style['faces']=canopy(ring,style)
            models[key]=style
    spec['fronts92']=models
    return models

def main():
    spec,page=read_game(REVIEW/'Strancice_V091.html')
    models=assemble(spec)
    improve(spec)
    anchor='function house(m,[p,id,storeys,use],near){'
    assert page.count(anchor)==1
    page=page.replace(anchor,(HERE/'fronts.js').read_text()+'\n'+anchor+'''
 if(spec.fronts92[id])return streetHouse92(m,p,storeys,spec.fronts92[id],near)''')
    spec['walk92']=json.loads((HERE/'detours.json').read_text())
    a=page.index('function roadType(x,z){')
    b=page.index('// Entrance and crossing locations',a)
    page=page[:a]+(HERE/'index.js').read_text()+page[b:]
    page=page.replace('let radarTile=-1,nearbyWays=[]',"""places.push(
 ['Partyzánská • zahrady',1081,1062,1092,1031,.079],
 ['Krátká • jižní konec',1086,1119,1069,1101,.12],
 ['Ke Skále • dvojdům',1118,1118,1122,1134,.19],
 ['Březová • jižní řada',1111,1225,1098,1211,.092])
const walking92=Object.values(spec.walk92)
let radarTile=-1,nearbyWays=[]""")
    page=page.replace("[ [spec.route],'#c9fa86',2.4]", "[ [spec.route],'#c9fa86',2.4],[walking92,'#8be2e4',2.1]")
    page=page.replace("for(const [p] of geoData.homes){", """for(const [p,key] of geoData.homes){
   ctx.fillStyle=spec.fronts92[key]?'#e1ac78':'#80999a'""",1)
    page=page.replace('  for(const p of geoData.ponds){',"""  ctx.strokeStyle='#8be2e4';ctx.lineWidth=3
  for(const path of walking92){ctx.beginPath();for(const a of path)ctx.lineTo(...a);ctx.stroke()}
  for(const p of geoData.ponds){""")
    page=page.replace('0.9.1','0.9.2')
    target=REVIEW/'Strancice_V092.html'
    target.write_text(page.replace('@spec@',json.dumps(spec,ensure_ascii=False,separators=(',',':'))))
    print(target,len(models),'individual plans',sum(len(r['faces']) for r in models.values()),'roof and infill faces')

if __name__=='__main__':main()
