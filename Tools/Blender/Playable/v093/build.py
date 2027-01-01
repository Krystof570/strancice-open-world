"""Generate V093 from V092. Preserve the verified grade and all shared paving."""
from pathlib import Path
import json
import sys
import shapely as sh
import gzip
from base64 import b64decode
HERE=Path(__file__).resolve().parent
P=HERE.parent
R=Path('Saved/Review')
public=P/'v091-public'
sys.path[:0]=[str(P/'v086'),str(P/'v092'),str(public)]
from build import read_game
from aprons import improve
from access import correct
from plan import CORE,SEPARATED

def integrate(s,page):
    additions=[]
    slots={'asphalt':10,'blocks':13,'concrete':11,'stone':12,'gravel':14}
    for key,label,finish,note,ring in json.loads((public/'surfaces.json').read_text()):
        # Do not lay a second pavement over the retained static centre.
        if sh.Polygon(ring).intersects(CORE):continue
        additions.append((key,slots[finish],ring))
    obstacles=[sh.Polygon(r) for r,*_ in s['region']['homes']]
    obstacles.extend(sh.Polygon(r) for r in s['region']['ponds'])
    obstacles.extend(sh.LineString([p[:2] for p in path]).buffer(2.85) for path in s['railways'])
    for x,z,u,v,w,d,*_ in s['gardens']+s['arch84']['fence09']+s['arch84']['panels']:
        obstacles.append(sh.Polygon([(x+a*u-b*v,z+a*v+b*u) for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]]))
    obstacle=sh.union_all([SEPARATED,*obstacles]).buffer(.06)
    improve(s,additions,obstacle)
    encoded=page.split('const grid=await unzip("',1)[1].split('"',1)[0]
    packed,s['access93']=correct(s,encoded)
    page=page.replace(encoded,packed,1)
    assert 93906404 not in s['arch84']['custom']
    s['arch84']['custom'].append(93906404)
    marker=' for(const {center,draws} of batches.values())'
    assert page.count(marker)==1
    page=page.replace(marker,(public/'models.js').read_text()+'\n'+marker)
    for old,new in [('862.27,895.72','862.27,895.37'),('x,896.3','x,895.98'),('x,895.55','x,895.23'),('895.925','895.605')]:
        assert old in page
        page=page.replace(old,new)
    return page

def main():
    s,page=read_game(R/'Strancice_V092.html')
    page=integrate(s,page)
    for module in ('nature','transit','coach'):
        path=HERE/(module+'.py')
        assert path.is_file()
        page=__import__(module).apply(s,page)
    page=page.replace('0.9.2','0.9.3')
    out=R/'Strancice_V093.html'
    tmp=out.with_suffix('.partial')
    tmp.write_text(page.replace('@spec@',json.dumps(s,ensure_ascii=False,separators=(',',':'))))
    tmp.replace(out)
    print(out,out.stat().st_size)
if __name__=='__main__':main()
