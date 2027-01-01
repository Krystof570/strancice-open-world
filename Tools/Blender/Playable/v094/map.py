"""Generate offline audit map strictly from assembled game and QA tables."""
import json,sys,csv,base64,gzip
from pathlib import Path
import numpy as np
import shapely as sh
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v086'))
from plan import unpack,tile_origin
def csvrows(f):
    with open(f) as stream:return list(csv.DictReader(stream))
def generate():
    data=json.loads(Path('Saved/Review/Strancice_V094.html').read_text().split('const spec=')[1].split(';')[0])
    reg=data['region']
    lookup={(r['osa'],r['typ']):r['zjištění'] for r in csvrows('docs/v092/revize.csv')}
    reports=csvrows('docs/v093/kontrola-31.csv')
    for r in reports:r['context']=lookup[(r['id'][4:],r['type'])]
    cells=csvrows('docs/v093/sektory.csv')
    houses=csvrows('docs/v093/domy.csv')
    assert len(cells)==441 and len(reports)==31 and len(houses)==29
    styles={**{str(k):1 for k in data['arch84']['custom']},**{k:2 for k in data['fronts92']}}
    paved=[]
    for k,v in unpack(data['paving']).items():
        triangles=v[~np.isin(v[:,0],[8,9]),1:].reshape(-1,3,2)/500+tile_origin(k)
        if not len(triangles):continue
        merged=sh.simplify(sh.union_all(sh.polygons(triangles)),.045)
        for part in sh.get_parts(merged):
            paved.append([np.round(sh.get_coordinates(ring),2).tolist() for ring in sh.get_rings(part)])
    return dict(cells=cells,issues=reports,buildings=houses,
        homes=[[ring,styles.get(str(k),0)] for ring,k,*_ in reg['homes']],paved=paved,
        water=reg['ponds'],roads=[[p,q,n] for p,q,n,*_ in reg['lines']],
        rail=[[p[:2] for p in path] for path in data['railways']],
        trees=data['green93'],routes=[r['points'] for r in data['routes93']])
if __name__=='__main__':
    buf=Path(sys.argv[1])
    if len(sys.argv)>2:
        text=(here/'map.html').read_text()
        Path(sys.argv[2]).write_text(text.replace('@@DATA@@',base64.b64encode(buf.read_bytes()).decode()))
    else:
        raw=json.dumps(generate(),ensure_ascii=False,separators=(',',':')).encode()
        buf.write_bytes(gzip.compress(raw,mtime=0))
        print(len(raw),buf.stat().st_size)
