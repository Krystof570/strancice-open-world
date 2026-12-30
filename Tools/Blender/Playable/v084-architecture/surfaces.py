"""Measure only the dynamic paving layer. The older baked centre and
drawn overlays are intentionally counted separately in the accompanying notes."""
import base64
import gzip
import json
import sqlite3
import sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from report import table, out

sys.path.insert(0,str(Path(__file__).parent.parent/'v08'))
from land import geometry

page=(out/'Strancice_V084A.html').read_text('utf8')
spec=json.JSONDecoder().raw_decode(page,page.index('const spec=')+11)[0]
paving=spec['paving']
data=np.frombuffer(gzip.decompress(base64.b64decode(paving['raw'])),'<u2')
added=unary_union([Polygon(q['ring']) for q in spec['arch84']['parking']])
assert added.is_valid and not added.intersects(box(0,0,1055.99,2016))
db=sqlite3.connect('file:Geo/Processed/strancice_osm.gpkg?mode=ro',uri=True)
rows=[]
for geom,osm_id,way,surface in db.execute('select geom,osm_id,osm_way_id,surface from parking'):
    plan=Polygon(geometry(geom)[0]).buffer(0).intersection(box(0,0,2016,2016))
    if plan.is_empty:continue
    a,b,c,d=plan.bounds
    tiles=[]
    for i in range(int(a//32),int(c//32)+1):
        for j in range(int(b//32),int(d//32)+1):
            start,count=paving['tiles'].get(str(i+128*j),(0,0))
            for tri in data[start:start+7*count].reshape(-1,7):
                if tri[0]>=8:continue
                polygon=Polygon(tri[1:].reshape(3,2)/500+[32*i,32*j])
                if polygon.intersects(plan):tiles.append(polygon)
    coverage=unary_union(tiles).intersection(plan).area
    central=plan.intersection(box(630,734,1056,1216)).area
    rows.append([way or osm_id,surface or 'neurčeno',round(plan.centroid.x,1),round(plan.centroid.y,1),
                 round(plan.area,1),round(coverage,1),round(central,1),round(added.intersection(plan).difference(unary_union(tiles)).area,1)])
table('parkoviste.csv','OSM;Povrch;X;Z;Plocha [m²];V regionální dlažbě [m²];V oblasti statického modelu [m²];Nově mimo regionální dlažbu [m²]',rows)
print(*rows,sep='\n')

db=sqlite3.connect('file:Geo/Processed/strancice_ruian.gpkg?mode=ro',uri=True)
custom=spec['arch84']['custom']
plans={int(i):Polygon(geometry(g)[0]) for g,i in db.execute(
    'select geom,ruian_id from buildings_ruian') if int(i) in custom}
rows=[]
for p,i,l,_ in spec['region']['homes']:
    if int(i) not in custom:continue
    a,b=Polygon(p),plans[int(i)]
    assert a.is_valid and a.hausdorff_distance(b)<.02
    rows.append([i,round(a.area,3),round(b.area,3),round(a.hausdorff_distance(b),4),l])
assert len(rows)==len(custom)
table('pudorysy.csv','RÚIAN;Herní půdorys [m²];Podklad [m²];Hausdorffova vzdálenost [m];Podlaží v datech',rows)
