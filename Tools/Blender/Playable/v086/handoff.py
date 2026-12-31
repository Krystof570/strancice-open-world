"""Package the playable game, embedded audit atlas, original screen pairs and source."""
import argparse
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
import zipfile

from PIL import Image

from build import DEFAULT_GAME, HERE
from plan import GEO

ROOT=HERE.parents[3]
DOCS=ROOT/'docs/v086'


def data_uri(image,media='image/jpeg'):
    return 'data:'+media+';base64,'+b64encode(image).decode('ascii')


def prepare_atlas(work, out):
    views=json.loads((HERE/'views.json').read_text())
    model=json.loads((work/'model.json').read_text())
    audit=json.loads((DOCS/'testy/vysledky.json').read_text())
    source=Image.open(GEO/'Centrum_ortofoto_CUZK.tif').convert('RGB')
    ortho=BytesIO()
    source.save(ortho,'WEBP',quality=84,method=6)
    images, assets={},{}
    for key,*_ in views:
        old=work/'pred-retake'/f'{key}.jpg'
        if not old.exists():
            old=work/'pred'/f'{key}.jpg'
        newer=work/'po'/f'{key}.jpg'
        raw=[p.read_bytes() for p in (old,newer)]
        frame=[Image.open(path) for path in (old,newer)]
        assert all(im.size==(960,544) for im in frame),(key,[im.size for im in frame])
        assert all(im.getextrema()!=((0,0),(0,0),(0,0)) for im in frame), key
        images[key]=[data_uri(binary) for binary in raw]
        assets[key]=(old,newer)
    assert len(assets)==len(views)>=30
    payload=json.dumps(dict(model=model,audit=audit,images=images,views=views,ortho=data_uri(ortho.getvalue(),'image/webp')),
                       ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    atlas=out/'Mapa_povrchu_V086.html'
    atlas.write_text((HERE/'atlas.html').read_text().replace('@DATA@',payload))
    return atlas,assets,model


def publish(game, work, out):
    out.mkdir(parents=True,exist_ok=True)
    atlas,assets,model=prepare_atlas(work,out)
    browser=out/'Strancice_V086.html'
    if game.resolve()!=browser.resolve():
        shutil.copyfile(game,browser)
    signature='\n'.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}' for p in (browser,atlas))+'\n'
    (DOCS/'SHA256.txt').write_text(signature)
    archive=out/'Strancice_V086.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(browser,browser.name)
        z.write(atlas,atlas.name)
        z.write(DOCS/'README.md','Precti_me.md')
        for path in sorted(DOCS.rglob('*')):
            if path.is_file() and 'dukazy' not in path.relative_to(DOCS).parts:
                z.write(path,'Dokumentace/'+path.relative_to(DOCS).as_posix())
        for key,(old,newer) in assets.items():
            z.write(old,f'Srovnani/pred/{key}.jpg')
            z.write(newer,f'Srovnani/po/{key}.jpg')
        for path in sorted((work/'jizda').glob('*.jpg')):
            z.write(path,f'Snimky_jizdy/{path.name}')
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                z.write(path,'Zdroj_V086/'+path.name)
        z.writestr('Data/mapa-povrchu.json',json.dumps(model,ensure_ascii=False,separators=(',',':')))
        z.write(GEO/'geodata_manifest.json','Data/geodata_manifest.json')
        z.write(ROOT/'DATA_SOURCES.md','Data/DATA_SOURCES.md')
    with zipfile.ZipFile(archive) as verify:
        assert verify.testzip() is None
        assert set(p for p in verify.namelist() if p.startswith('Srovnani/'))=={
            f'Srovnani/{mode}/{key}.jpg' for key in assets for mode in ('pred','po')}
        print(len(verify.namelist()),'files')
    print(archive,archive.stat().st_size)
    print(signature,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',default=DEFAULT_GAME,type=Path)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    publish(a.game,a.work,a.out)
