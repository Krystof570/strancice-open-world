from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
root=here.parents[3]
output=root/'Saved/Review'
sys.path[:0]=[str(here.parent/v) for v in ['v082','v081','v08']]
from build import load
from works import prepare
cache=output/'world083.tmp'
if '--reuse' not in sys.argv:
    s=(output/'Strancice_V082.html').read_text('utf8')
    a,s=s.split('const spec=',1)
    data,s=s.split(';',1)
    b,s=s.split('const grid=await unzip("',1)
    grid,c=s.split('"',1)
    spec=json.loads(data)
    grid=prepare(spec,grid,root)
    cache.write_text(a+'const spec='+json.dumps(spec,ensure_ascii=False,separators=(',',':'))+';'+b+'const grid=await unzip("'+grid+'"'+c,'utf8')
from integrate083 import apply083
apply083(cache.read_text('utf8'),here,output)
