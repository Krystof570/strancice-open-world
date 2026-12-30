"""Generate the comparison without resampling or editing any game screenshots."""
import base64,csv,hashlib,json
from pathlib import Path
from PIL import Image
from capture import frames
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from shutil import copy2

here=Path(__file__).resolve().parent
docs=Path('docs/v084')
review=Path('Saved/Review')
def jpg(p):
    return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(folder,preview=False):
    notes=[s.split('|') for s in (docs/'kamery.txt').read_text().splitlines()]
    assert len(notes)==len(frames)==len(set(n[0] for n in notes))
    rows=[]
    with (docs/'testy/kamery.csv').open('w',newline='') as f:
        csvout=csv.writer(f,lineterminator="\n")
        csvout.writerow(['id','x','z','to_x','to_z','pitch_rad','height_m','mean_abs_change_0_255','before_sha256','after_sha256'])
        for key,title,note in notes:
            cam=frames[key]
            a,b=[docs/folder/(key+'.jpg') for folder in ('pred','po')]
            x,y=[np.asarray(Image.open(p),dtype='f') for p in (a,b)]
            assert x.shape==y.shape==(650,1120,3) and np.std(y)>6,key
            difference=np.abs(x-y).mean()
            assert difference>1,key
            csvout.writerow([key,*cam,round(float(difference),2),sha(a),sha(b)])
            rows.append([key,title,note,cam,jpg(a),jpg(b)])
    effects={
     'namesti-22-clear-4':'Náměstí · noc · Ultra','prejezd-18-rain-3':'Přejezd · déšť · High',
     'rybnik-17-clear-4':'Rybník · odpoledne · Ultra','spoj-6.5-clear-3':'S9 · svítání · High',
     'spoj-8-fog-2':'S9 · mlha · Medium','skola-8-fog-2':'Škola · mlha · Medium','domy-14-cloud-1':'U Parku · zataženo · Low',
     'asfalt-16-wet-3':'Revoluční · po dešti · High','podloubi-20-clear-3':'Podloubí · večer · High'
    }
    fx=[[label,jpg(docs/'atmosfera'/(k+'.jpg'))] for k,label in effects.items() if not preview or (docs/"atmosfera"/(k+".jpg")).exists()]
    for k,label in [('chuze','Chůze'),('auto','Auto'),('nastup','Nástup'),('dole','Dolní podlaží'),('sedadlo','Sedadlo'),('patro','Patro'),('jizda','Jízda S9')]:
        p=docs/'ovladani'/(k+'.jpg')
        if p.exists():fx.append([label+' · test ovládání',jpg(p)])
    raw=(review/'Strancice_V084.html').read_text()
    spec=json.loads(raw.split('const spec=',1)[1].split(';',1)[0])
    lines=[[a,b,int(k=='rail')] for a,b,n,k,*_ in spec['region']['lines'] if k not in ('track','paths')]
    html=(here/'gallery.html').read_text()
    for key,v in [('LINES',lines),('FX',fx),('DATA',rows)]:
        html=html.replace('/*'+key+'*/',json.dumps(v,ensure_ascii=False,separators=(',',':')))
    out=folder/'Srovnani_V084.html'
    out.write_text(html)
    return out

def release(folder):
    folder.mkdir(exist_ok=True,parents=True)
    gallery=compare(folder)
    game=folder/'Strancice_V084.html'
    if game.resolve()!=(review/game.name).resolve():copy2(review/game.name,game)
    for name in ['Strancice_V084_hra','Strancice_V084']:
        zipfile=folder/(name+'.zip')
        with ZipFile(zipfile,'w',ZIP_DEFLATED,compresslevel=5) as z:
            z.write(game,game.name)
            z.writestr('Cti_me.md',(docs/'README.md').read_text().split('V repozitáři jsou také dokumenty')[0].strip()+'\n')
            z.write(docs/'materialy.md','materialy.md')
            for name_doc in ['testy.md','renderer.md']:z.write(docs/name_doc,name_doc)
            for sub in ['testy','laborator']:
                for p in (docs/sub).iterdir():
                    if p.is_file():z.write(p,str(p.relative_to(docs)))
            if name=='Strancice_V084':
                z.write(gallery,gallery.name)
                for base in [docs,here]:
                    for p in sorted(base.rglob('*')):
                        if p.is_file() and '__pycache__' not in p.parts and 'node_modules' not in p.parts:z.write(p,p)
                for p in ['TEST_REPORT.md','PROJECT_STATE.md','CHANGELOG.md']:z.write(p,p)
        with ZipFile(zipfile) as z:assert z.testzip() is None
        print(zipfile,zipfile.stat().st_size,sha(zipfile))
if __name__=='__main__':
    import sys
    release(Path(sys.argv[1]) if len(sys.argv)>1 else review)
