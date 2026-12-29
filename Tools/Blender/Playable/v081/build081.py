"""Build the standalone world from the V077 cache and checked-in project data."""
from pathlib import Path
import argparse,sys
here=Path(__file__).resolve().parent
prev=here.parent/'v08'
sys.path.insert(0,str(prev))
from build import compose,load,root,output
from overhaul import upgrade
from grade import prepare,reshape

def road_profile(spec,grid,root):
    return reshape(spec,grid,*prepare(spec,root))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('--reuse',action='store_true',help='Re-use only the last local terrain build for JS iteration')
    args=parser.parse_args()
    output.mkdir(exist_ok=True,parents=True)
    interim=output/'terrain081.tmp'
    if args.reuse:
        page=interim.read_text('utf8')
    else:
        page=upgrade(compose,*load(args.cache),root,prev,road_profile)
        interim.write_text(page,'utf8')
    from integrate081 import apply
    target=output/'Strancice_V081.html'
    target.write_text(apply(page,here),'utf8')
    print(target,target.stat().st_size)

if __name__=='__main__':main()
