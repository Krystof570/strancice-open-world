"""Audit expected coverage, exact WebGL mesh/height agreement and V085 regressions."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import shapely as sh

from build import DEFAULT_SOURCE, DEFAULT_GAME, read_game
from plan import CELL, HERE, tile_origin, unpack

sys.path.insert(0,str(HERE.parent/'v085'))
from validator import run as legacy_validate


def plans(spec):
    geometry = {}
    overlap = []
    duplicates = invalid = 0
    for key,arr in unpack(spec['paving']).items():
        flat = arr[np.isin(arr[:,0],[8,9],invert=True),1:].reshape(-1,3,2)
        ordered = np.take_along_axis(flat,np.lexsort(flat.transpose(2,0,1),axis=1)[:,:,None],axis=1)
        duplicates += len(flat)-len(np.unique(ordered.reshape(-1,6),axis=0))
        triangles = sh.polygons(flat/500+tile_origin(key))
        invalid += int((~sh.is_valid(triangles)).sum())
        plane = sh.union_all(triangles)
        geometry[key]=plane
        overlap.append((key,max(0.,float(sh.area(triangles).sum()-plane.area))))
    return geometry,duplicates,invalid,overlap


def area_in(sector_index, roof):
    x,z = sector_index%21*100,sector_index//21*100
    a,b = min(2016,x+100),min(2016,z+100)
    s = sh.box(x,z,a,b)
    total = sum(sh.intersection(s,roof.get(j*128+i,sh.GeometryCollection())).area
                for i in range(x//CELL,(a-1)//CELL+1) for j in range(z//CELL,(b-1)//CELL+1))
    return total

def find_status(old, new):
    lookup={(r['type'],r['id']):r for r in new}
    checks=[]
    for row in old:
        typ,id=row['type'],row['id']
        status='přetrvává' if (typ,id) in lookup else 'pod prahem při opakovaném vzorkování'
        note=''
        if id in {'osa-2620','osa-2621','osa-2698','osa-2699','osa-3310','osa-3311','osa-3312',
                  'osa-3313','osa-3314','osa-3315','osa-3316','osa-2625','osa-2626','osa-2627','osa-2628','osa-2619'}:
            note='Víceúrovňová trasa se šachtou nebo schodištěm. Půdorysný vzorek nevyjadřuje průchod lávkou. Viz samostatný test výtahu a dveří.'
        checks.append({**row,'status':status,'note':note})
    return checks


def audit(before,after,work,out):
    old,_=read_game(before)
    new,_=read_game(after)
    before_shapes,dup0,bad0,loss0=plans(old)
    after_shapes,dup1,bad1,loss1=plans(new)
    raw = work/'runtime.json'
    surface_raw=raw.with_name('runtime-surface.json')
    stamp=work/'validated-game.sha256'
    checksum=sha256(after.read_bytes()).hexdigest()
    if not (raw.exists() and surface_raw.exists() and stamp.exists() and stamp.read_text()==checksum):
        subprocess.run(['node',str(HERE/'probe.cjs'),str(after),str(raw)],check=True)
        stamp.write_text(checksum)
    full=out/'kontrola-trasy.json'
    legacy_validate(after,full,raw)
    prev=json.loads(Path('docs/v085/testy/validator-po.json').read_text())
    current=json.loads(full.read_text())
    mesh=json.loads(surface_raw.read_text())
    overlap0=sum(area for _,area in loss0)
    overlap1=sum(area for _,area in loss1)
    summary={'before_m2':sum(g.area for g in before_shapes.values()),'after_m2':sum(g.area for g in after_shapes.values()),
             'before_overlap_m2':overlap0,'after_overlap_m2':overlap1,
             'before_duplicates':dup0,'after_duplicates':dup1,'before_invalid':bad0,'after_invalid':bad1,
             'mesh_faces':mesh['physical'],'mesh_collision_samples':sum(r['ySamples'] for r in mesh['sectors']),
             'mesh_misses':sum(r['negativeCover'] for r in mesh['sectors']),
             'max_mesh_delta':max(r['maxDelta'] for r in mesh['sectors']),
             'max_ground_overshoot':max(r['maxGroundOvershoot'] for r in mesh['sectors']),
             'mesh_area_error':abs(sum(r['visibleArea'] for r in mesh['sectors'])-sum(g.area for g in after_shapes.values())),
             'road_checks':sum(r['roads'] for r in current['sectors']),
             'walk_checks':sum(r['walks'] for r in current['sectors']),
             'rail_checks':sum(r['rails'] for r in current['sectors']),
             'heights':sum(r['heights'] for r in current['sectors']),
             'runtime_before':dict(Counter(f['type'] for f in prev['findings'])),
             'runtime_after':dict(Counter(f['type'] for f in current['findings']))}
    assert len(mesh['sectors'])==441==len(current['sectors'])
    assert not dup1 and not bad1,summary
    assert overlap1<.0005 and summary['mesh_area_error']<.0005, summary
    assert summary['mesh_misses']==0 and summary['max_mesh_delta']<.012, summary
    assert old['railways']==new['railways'] and old['rail83']==new['rail83'] and old['lifts']==new['lifts']
    assert all(old[k]==new[k] for k in ('route','footprints'))
    removed=new['surface86'].get('removedPanels',[])
    omitted={row['index'] for row in removed}
    assert [row for i,row in enumerate(old['gardens']) if i not in omitted]==new['gardens']
    summary['cleared_entrance_panels']=len(omitted)
    rows=[]
    for sector_idx,(s,r) in enumerate(zip(mesh['sectors'],current['sectors'])):
        i,j=sector_idx%21,sector_idx//21
        rows.append(dict(sector=f'{i:02d}-{j:02d}', x=i*100,z=j*100, area_m2=min(100,2016-i*100)*min(100,2016-j*100),
                         paved_before=round(area_in(sector_idx,before_shapes),3),
                         paved_after=round(area_in(sector_idx,after_shapes),3),
                         mesh=s['faces'], roads=r['roads'],paths=r['walks'],rail=r['rails'],terrain=r['heights'],
                         grade_alerts=r['steps'], collision_delta=round(s['maxDelta'],5)))
    crosschecks=find_status(prev['findings'],current['findings'])
    report=dict(summary=summary,mesh_warnings=mesh['warnings'],sectors=rows,previous_checks=crosschecks,
                runtime_findings=current['findings'])
    for filename,payload in (('sektory',rows),('kontrola-31',crosschecks)):
        with (out/(filename+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=payload[0],lineterminator='\n')
            w.writeheader();w.writerows(payload)
    (out/'vysledky.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')))
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before',type=Path,default=DEFAULT_SOURCE)
    p.add_argument('--after',type=Path,default=DEFAULT_GAME)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=True)
    a.out.mkdir(parents=True,exist_ok=True)
    audit(a.before,a.after,a.work,a.out)
