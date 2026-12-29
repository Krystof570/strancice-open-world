"""Upgrade an offline V0.8 release, retaining indexed centre meshes and V0.8.1 logic."""
import argparse,sys,json,base64,gzip,zipfile
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[3]
dst=root/'Saved/Review'
sys.path[:0]=[str(here.parent/v) for v in ['v081','v08']]
import grade,integrate081
def decode(s):
    return gzip.decompress(base64.b64decode(s))

def load(src):
    if src.suffix.lower()=='.zip':
        with zipfile.ZipFile(src) as z:
            page=z.read('Strancice_V08.html').decode('utf-8-sig').replace('\r\n','\n')
    else:
        page=src.read_text('utf-8-sig')
    a,tail=page.split('const spec=',1)
    data,tail=tail.split(';',1)
    b,tail=tail.split('const grid=await unzip("',1)
    grid,c=tail.split('"',1)
    spec=json.loads(data)
    if 'paving' in spec or spec['bias']!=718 or len(spec['lifts'])!=4:
        raise ValueError('Expected indexed V0.8 release')
    return (a+'const spec=', ';'+b+'const grid=await unzip("','"'+c),spec,grid

def profile(spec,grid,params):
    # grade.reshape expects non-indexed triangles. Each shared vertex needs the
    # identical transform, so keep the original indices and extract just vertices.
    tails={}
    for key,pair in spec['chunks'].items():
        for i,b in enumerate(pair):
            buf=decode(b)
            offset=spec['batches'][key][i][0]
            cut=offset//10*10
            tails[key,i]=buf[cut:]
            pair[i]=grade.encode(buf[:cut])
    grid=grade.reshape(spec,grid,*params)
    for key,pair in spec['chunks'].items():
        for i,b in enumerate(pair):
            pair[i]=grade.encode(decode(b)+tails[key,i])
    return grid

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--reuse',action='store_true',help='Only when iterating JS against same terrain cache')
    args=parser.parse_args()
    version='081' if args.baseline else '082'
    dst.mkdir(parents=True,exist_ok=True)
    target=dst/f'Strancice_V{version}.html'
    cache=dst/f'terrain{version}.tmp'
    if args.reuse:
        page=cache.read_text('utf8')
    else:
        parts,spec,grid=load(args.source)
        if args.baseline:
            grid=profile(spec,grid,grade.prepare(spec,root))
        else:
            import terrain
            params=terrain.prepare(spec,root)
            grid=profile(spec,grid,params)
            grid=terrain.finish(spec,grid,params)
        from geometry import refresh
        if args.baseline:refresh(spec)
        page=parts[0]+json.dumps(spec,ensure_ascii=False,separators=(',',':'))+parts[1]+grid+parts[2]
        cache.write_text(page,'utf8')
    page=integrate081.apply(page,here.parent/'v081')
    if not args.baseline:
        from integrate082 import apply
        page=apply(page,here)
    target.write_text(page,'utf8')
    print(target,target.stat().st_size)
if __name__=='__main__':main()
