"""Verify every roof plane against both the game and actual GIS footprints."""
from pathlib import Path
import csv,json,sqlite3,sys
import shapely as sh
here=Path(__file__).resolve().parent
ver=sys.argv[1] if len(sys.argv)>1 else '092'
page=Path(f'Saved/Review/Strancice_V{ver}.html').read_text()
s=json.JSONDecoder().raw_decode(page.split('const spec=',1)[1])[0]
data=s['fronts92']
plans={key:sh.Polygon(ring) for ring,key,*_ in s['region']['homes'] if key in data}
db=sqlite3.connect('file:Geo/Processed/strancice_ruian.gpkg?mode=ro',uri=True)
from shapely import affinity
def geo(raw):
    g=sh.from_wkb(raw[8+[0,32,48,48,64][raw[3]>>1&7]:])
    return affinity.affine_transform(g,[1,0,0,-1,-475997,5533933])
ref={str(i):geo(g) for g,i in db.execute('select geom,ruian_id from buildings_ruian') if str(i) in data}
assert ref.keys()==plans.keys()==data.keys()
with open(f'docs/v{ver}/domy.csv','w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['RÚIAN','X','Z','půdorys_m2','odchylka_od_RÚIAN_m','rozdíl_střechy_m2','překryv_m2','vzhled_odhad'])
    for key,p in plans.items():
        parts=[sh.Polygon([(x,z) for x,y,z in face]) for face in data[key]['faces'] if face[-1]!='wall']
        g=sh.union_all(parts)
        missing=g.symmetric_difference(p).area
        excess=sum(q.area for q in parts)-g.area
        diff=p.hausdorff_distance(ref[key])
        assert diff<.02 and missing<.003 and excess<.001,(key,diff,missing,excess)
        writer.writerow([key,round(p.centroid.x,2),round(p.centroid.y,2),round(p.area,3),round(diff,5),round(missing,6),round(excess,6),data[key]['feature']])
print('RÚIAN and roofs OK',len(data))
