"""Pin public GIS constraints. No photographs, private paths or camera coordinates required."""
import sys,json
from pathlib import Path
from shapely import get_parts
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/CompleteWorld'))
from prepare_scene import features,GEO,ORIGIN,Ground,roads
assert ORIGIN==(475997,5533933,425)
out=ROOT/'Geo/Photo'
out.mkdir(parents=True,exist_ok=True)
terrain=Ground()
def layer(k):
    return {str(r['osm_id'] or r.get('osm_way_id')):(max(get_parts(g),key=lambda p:p.length),r)
            for g,r in features(GEO/'strancice_osm.gpkg',k)}
buildings={str(r['ruian_id']):g for g,r in features(GEO/'strancice_ruian.gpkg','buildings_ruian')}
paths=layer('paths')
platforms=layer('platforms')
features0=layer('public_features')
highways=layer('roads')
civic=buildings['14548020']
for key in ['3718216834','3718216835','3718216836']:
    assert civic.distance(features0[key][0])<.3
passage=LineString([(915,918.5),(923.5,927)])
assert 4.7<civic.intersection(passage).length<5.4
assert civic.distance(Point(911.4,918.35))>2
def coords(line):
    return [[round(x,4),round(y,4)] for x,y in line.coords]
route={k:coords(paths[k][0]) for k in ('196689676','196689677','367956649','375916696','375916699')}
for k in list(route)[1:]:
    assert LineString(route[k]).distance(LineString(route['196689676']))<.03
for step,pid in [('375916696','367958157'),('375916699','367958156')]:
    assert platforms[pid][0].contains(LineString(route[step]))
# Horizontal roof extents read from the 0.25 m orthophoto. Centre them over the OSM polygons.
roofs=[]
for pid,a,b in [('367958157',905,970),('367958156',866,932)]:
    poly=platforms[pid][0]
    def mid(x):
        section=poly.intersection(LineString([(x,840),(x,890)]))
        assert section.length>4.8
        return [x,round(section.centroid.y,4)]
    roofs.append(dict(platform=pid,ends=[mid(a),mid(b)]))
cross=features0['3792545605'][0]
road_ids=['171880192','1525239669','375925637','38280854','445913439','375916689']
lanes={k:highways[k][0].buffer(roads.width(highways[k][1])/2) for k in road_ids}
assert cross.distance(highways['1525239669'][0])<.05
# Trace inside the verge only, clip to the complement of the existing road widths.
candidate=Polygon([(894.2,1011.4),(895.1,1019.1),(893.6,1022.7),(886.6,1017.8),(887.1,1015.9),(892.4,1011.5)])
island=max(get_parts(candidate.difference(unary_union(list(lanes.values())).buffer(.38))),key=lambda g:g.area)
assert island.area>12 and island.is_valid
corner=json.loads((ROOT/'Geo/Centre/plan.json').read_text(encoding='utf8'))['shells']['Sever']
assert corner['id']=='27498506' and Polygon(corner['perimeter']).symmetric_difference(buildings[corner['id']]).area<.02
areas=layer('landcover')
play=areas['156615894'][0]
court=areas['156615895'][0]
depot=max(get_parts(buildings['14546922']),key=lambda p:p.area)
factory=max(get_parts(buildings['14544644']),key=lambda p:p.area)
assert 105<play.area<115 and 465<court.area<490
assert court.centroid.y<play.centroid.y<depot.centroid.y<LineString(route['196689676']).centroid.y
assert 10<depot.centroid.distance(highways['1518976250'][0])<35
assert factory.intersection(areas['367956650'][0]).area>.96*factory.area
assert 660<factory.area<690
north={key:coords(poly.exterior)[:-1]for key,poly in
       [('156615894',play),('156615895',court),('14546922',depot),('14544644',factory)]}
data=dict(north=north,origin=ORIGIN,epsg=[25833,8357],axes='east south up, m',routes=route,roofs=roofs,
          lengths={k:round(LineString(v).length,3)for k,v in route.items()},passage=coords(passage),well=[911.4,918.35],
          corner=corner['perimeter'][:3],crossing=coords(cross)[0],width=roads.width(highways['1525239669'][1]),
          island=coords(island.exterior)[:-1],island_area=round(island.area,3),roads=road_ids,
          terrain_checks=[[x,s,round(terrain.z(x,s),4)]for x,s in [route['196689677'][-1],route['367956649'][0],coords(cross)[0],[911.4,918.35]]])
(out/'plan.json').write_text(json.dumps(data,indent=2)+'\n')
print(data['lengths'],data['roofs'],data['island_area'],data['terrain_checks'])
