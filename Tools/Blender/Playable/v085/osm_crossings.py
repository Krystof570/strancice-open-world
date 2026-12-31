"""Inventory every mapped OSM crossing and compare to the game marking list."""
import csv
import json
from pathlib import Path
import math
import sqlite3
from shapely import wkb

HERE=Path(__file__).parent

def point(value):
    flag=value[3]
    skip=[0,32,48,48,64][(flag>>1)&7]
    q=wkb.loads(value[8+skip:])
    return (q.x-475997,5533933-q.y)

def inventory(source=Path('Geo/Processed/strancice_osm.gpkg')):
    c=sqlite3.connect(source)
    references=json.loads((HERE/'crossings.json').read_text())
    rows=[]
    for id,geom,ped,rail in c.execute("""select osm_id,geom,highway,railway from public_features
                 where highway='crossing' or railway='level_crossing'"""):
        x,z=point(geom)
        in_ortho=653<=x<1153 and 793<=z<1293
        nearest,delta=None,None
        if ped:
            measure=lambda c:math.hypot(x-c.get('x',c.get('old',[0,0])[0]),z-c.get('z',c.get('old',[0,0])[1]))
            candidate=min(references,key=measure)
            delta=measure(candidate)
            if delta<9:
                nearest=candidate
        level=bool(rail and math.hypot(x-1273,z-881)<12)
        match=(nearest['id'] if nearest else 'Hrdinů' if level else '')
        detail=(nearest['source'] if nearest else 'Animované závory a jízdní zkouška' if level else 'Bod OSM, druh značení a výšková vazba k ověření')
        rows.append(dict(osm=id,x=round(x,3),z=round(z,3),type='přejezd' if rail else 'přechod',
                         ortho=int(in_ortho),match=match,delta_m=round(delta,2) if delta is not None else '',detail=detail))
    return rows

if __name__=='__main__':
    rows=inventory()
    out=Path('docs/v085/prechody-osm.csv')
    with out.open('w',newline='') as f:
        csvout=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        csvout.writeheader()
        csvout.writerows(rows)
    for r in rows:
        print(r['osm'],r['type'],r['x'],r['z'],r['ortho'],r['match'])
