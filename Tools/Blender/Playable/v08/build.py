"""Recompose from the V077 terrain cache without executing scripts in the input."""
import argparse, base64, gzip, json, re, sys, zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from compose import compose

root=here.parents[3]
output=root/'Saved/Review'
def load(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            source=z.read(next(n for n in z.namelist() if n.endswith('.html'))).decode()
    else:
        source=path.read_text('utf8')
    spec=json.loads(source.split('const spec=',1)[1].split(';',1)[0])
    grid=re.search(r'const grid=await unzip\("([A-Za-z0-9+/=]+)"\)',source)[1]
    assert spec['north']==732 and len(spec['photo'])==25 and len(spec['pavement'])==96
    assert len(gzip.decompress(base64.b64decode(grid)))==853*969*2+3409*3873
    return spec,grid

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('cache',type=Path)
    args.add_argument('--baseline',action='store_true')
    opt=args.parse_args()
    output.mkdir(exist_ok=True,parents=True)
    spec,grid=load(opt.cache)
    if opt.baseline:
        path=output/'Strancice_V0771.html'
        page=compose(spec,grid)
    else:
        from overhaul import upgrade
        path=output/'Strancice_V08.html'
        page=upgrade(compose,spec,grid,root,here)
    path.write_text(page,'utf8')
    print(path,path.stat().st_size)
