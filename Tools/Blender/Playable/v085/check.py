"""Regression assertions over two releases and the final world audit."""
import argparse
from pathlib import Path
import json
from validator import specification

def check(before,after,report):
    a=before.read_text()
    b=after.read_text()
    x,y=map(specification,[a,b])
    changed=[key for key in x if x[key]!=y.get(key)]
    assert set(changed)<= {'paving','chunks','batches'},changed
    assert a.split('const grid=await unzip("',1)[1].split('"',1)[0]==b.split('const grid=await unzip("',1)[1].split('"',1)[0]
    def stock(source):
        marker='})({"doors"'
        return source[source.rindex(marker)+3:].split('\n jump(0);',1)[0]
    assert stock(a)==stock(b)
    print('PASS unchanged terrain, collision grid, source cadastral/OSM layers, original railway and train payload')
    print('Updated mesh keys',changed)
    data=json.loads(report.read_text())
    assert len(data['sectors'])==441
    assert sum(s['heights'] for s in data['sectors'])==254016
    assert all(v['degenerate']==v['duplicates']==0 for v in data['summary'].values())
    assert len(data['doors'])==6 and all(d['walkable'] and .06<d['gap']<.24 and abs(d['vertical'])<.02 for d in data['doors'])
    p=next(x for x in data['markings'] if x['id']=='namesti-parkovani')
    assert abs(p['yaw']+.76)<.001 and p['marks']==8
    assert all(v['type']>=0 and v['clear'] for v in p['points'])
    print('PASS sectors, 8 parking stripes on paved walkable surface and six doors')
    counts={k:v['train_clusters'] for k,v in data['summary'].items()}
    assert all(c==0 for c in counts.values()),counts
    print('PASS both tested body envelopes and geometry LODs')
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('before',type=Path)
    args.add_argument('after',type=Path)
    args.add_argument('report',type=Path)
    check(*vars(args.parse_args()).values())
