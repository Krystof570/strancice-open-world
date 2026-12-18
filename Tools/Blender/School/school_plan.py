"""Partition RU 14545942 without moving its outline. Local axes follow the hall."""
import sys, json
from pathlib import Path
import numpy as np
from shapely import get_parts, constrained_delaunay_triangles
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import substring, unary_union
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/CompleteWorld'))
from prepare_scene import features, GEO, ORIGIN, DETAIL

shape=next(g for g,r in features(GEO/'strancice_ruian.gpkg','buildings_ruian') if str(r['ruian_id'])=='14545942')
assert len(get_parts(shape))==1 and shape.is_valid
a=np.asarray(get_parts(shape)[0].exterior.coords[:-1])
# Fixed vertices for the pinned RÚIAN snapshot. Refuse a different indexing or winding.
assert len(a)==67 and np.allclose(a[[14,15,48]],[[695.38,1115.81],[711.88,1107.76],[707.83,1159.70]],atol=.02)
origin=a[14]
v=a[13]-origin
v/=np.linalg.norm(v)
basis=np.array([[v[1],-v[0]],v])
coords=(a-origin)@basis.T
pieces={'West':list(range(4))+list(range(48,67)),
        'Hall':list(range(13,22)),'Classrooms':list(range(3,14))+list(range(21,49))}
plan={}
parts=[]
for key,ids in pieces.items():
    geom=Polygon(a[ids])
    assert geom.is_valid
    parts.append(geom)
    triangles=get_parts(constrained_delaunay_triangles(geom))
    assert abs(sum(t.area for t in triangles)-geom.area)<1.e-5
    plan[key]=dict(indices=ids,area_m2=round(geom.area,3),triangles=[np.array(t.exterior.coords[:3]).round(5).tolist() for t in triangles])
error=shape.symmetric_difference(unary_union(parts)).area
assert error<1.e-5 and abs(shape.area-sum(g.area for g in parts))<1.e-5

# Compare approximate solar patches with the georeferenced orthophoto, not the street panorama.
im=np.asarray(Image.open(GEO/'Centrum_ortofoto_CUZK.tif').convert('RGB')).astype(float)
assert tuple(im.shape[:2])==(2000,2000)
arrays=[]
for x,y,ncol,nrow in [(1.4,1.1,5,4),(1.4,9.3,5,4),(1.4,17.4,5,4),
                       (12.,1.1,4,4),(12.,9.2,4,4),(12.,17.3,4,4),
                       (1.,34.5,4,4),(6.,46.,6,5),(15.8,46.,6,4),(24.8,34.4,6,9),(16.,33.,5,4)]:
    cells=[]
    for i in range(ncol):
        for j in range(nrow):
            u=x+1.055*i+.50
            w=y+1.76*j+.85
            center=np.array([u,w])@basis+origin
            if not any(poly.buffer(-1.06).contains(Point(center)) for poly in parts[1:]): continue
            px,py=np.floor((center-DETAIL[:2])*4).astype(int)
            level=im[py-2:py+3,px-1:px+2].mean()
            cells.append([round(u,3),round(w,3),round(level,2)])
    if cells and np.median([q[2] for q in cells])<163:
        arrays.append(dict(wing='Hall' if y<26 else 'Classrooms',cells=cells))
assert len(arrays)>4
roads={}
for g,r in features(GEO/'strancice_osm.gpkg','roads'):
    if str(r['osm_id']) in ('38280844','171880191'):
        road=LineString((np.array(get_parts(g)[0].coords)-origin)@basis.T)
        roads[r['name']]=road
assert len(roads)==2
piv=roads['Pivovarská']
rev=roads['Revoluční']
assert piv.coords[0]==rev.coords[0]
# Avoid reinterpreting a road centreline as a surveyed kerb.
axis=substring(piv,5.25,61.25)
sides=[axis.offset_curve(v) for v in [-1.76,5.24]]
green=substring(rev,6,39).offset_curve(-4.05)
out=ROOT/'Geo/School'
out.mkdir(parents=True,exist_ok=True)
data=dict(ruian='14545942',origin_en_bpv_m=ORIGIN,origin=origin.tolist(),basis=basis.tolist(),
          shape_es_m=a.round(5).tolist(),area_m2=round(shape.area,3),area_error_m2=round(error,9),
          sections=plan,solar=arrays,section_uv=coords.round(4).tolist(),
          road_axis=np.array(axis.coords).round(5).tolist(),verge=np.array(green.coords).round(5).tolist(),
          side_lines=[np.array(q.coords).round(4).tolist() for q in sides],sources=['RU','DMR','ORT','OSM','Z25A','Z25B','Z25C','Z25D','SV-S','TR19'])
(out/'plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(data['area_m2'],[(v['wing'],len(v['cells'])) for v in arrays],data['road_axis'],data['verge'][:4])

