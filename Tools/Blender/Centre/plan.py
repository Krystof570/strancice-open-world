"""Extract only the public exterior outlines needed by the centre revision."""
from pathlib import Path
import sys,json
from shapely.geometry import Point
from shapely import get_parts

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/CompleteWorld'))
from prepare_scene import features, GEO, ORIGIN

names={'26715031':'Jih','27498506':'Sever','26715023':'Vychod','14544679':'Stanice'}
polys={}
shells={}
for shape,row in features(GEO/'strancice_ruian.gpkg','buildings_ruian'):
    key=str(row['ruian_id'])
    if key not in names:continue
    footprint=max(get_parts(shape),key=lambda p:p.area)
    assert footprint.is_valid
    polys[names[key]]=footprint
    shells[names[key]]=dict(id=key,source='RU',xy_precision='A',area_m2=round(footprint.area,3),
        perimeter=[[round(x,4),round(y,4)] for x,y in footprint.exterior.coords[:-1]])
assert set(shells)==set(names.values())
roads=[]
for f,r in features(GEO/'strancice_osm.gpkg','roads'):
    if str(r['osm_id']) in ('171880192','129004600','375916689','375916686','375928035'):
        roads.append((f,str(r['osm_id'])))
assert len(roads)==5
# Positions are approximate, estimated on the open ortho, then checked against vector data.
green=[(901,983.2,0.65),(903,978.5,.85),(905.3,973.6,.67),(907.8,969,.85),
       (910.3,964.7,.76),(913,960.1,.63),(918.35,951.3,.77),(921.6,947.3,.65)]
for x,y,s in green:
    p=Point(x,y)
    assert min(p.distance(shape) for shape in polys.values())>4
    assert min(p.distance(line) for line,key in roads)>3.4,(x,y)
out=ROOT/'Geo/Centre'
out.mkdir(parents=True,exist_ok=True)
data=dict(origin_en_bpv_m=ORIGIN,axis='local E+, S+, metres',shells=shells,trees=green,
          roads=[dict(osm_id=k,es=[[round(x,3),round(y,3)] for x,y in f.coords]) for geometry,k in roads for f in get_parts(geometry)])
(out/'plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print([(n,s['area_m2']) for n,s in shells.items()])
