"""Ship only allowlisted game assets and public QA results."""
import hashlib
import shutil
import zipfile
import sys
from pathlib import Path
from report import docs,out,check_glb

target=Path(sys.argv[1]) if len(sys.argv)>1 else out
target.mkdir(exist_ok=True,parents=True)
base=out/'Strancice_V084A.html'
combo=out/'Strancice_V084_combined.html'
asset=out/'Architecture084.glb'
print(check_glb())
for p in (base,combo):
    s=p.read_text('utf8')
    assert all(t in s for t in ['spec.arch84.parking','MS-parcela','14544679-platform','spec.arch84.panels','U-Parku'])
    assert not any(t in s for t in ['STRANCICE_VIDEO_REFERENCE','_v08/order84','window.observer='])
    if target.resolve()!=out.resolve():shutil.copyfile(p,target/p.name)
checks=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in (base,combo,asset))
(docs/'SHA256.txt').write_text(checks,'utf8')
for name,files in [('Strancice_V084A.zip',[base,asset]),('Strancice_V084_spojena.zip',[combo])]:
    with zipfile.ZipFile(target/name,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in files:z.write(p,p.name)
        if base in files:
            for p in docs.rglob('*'):
                if not p.is_file():continue
                if p.suffix not in ('.md','.csv','.jpg','.txt','.html'):raise ValueError(p)
                if p.suffix=='.jpg':
                    assert p.parent.name in ('V083','V084A','V084_combined')
                    assert p.read_bytes()==(out/'qa84'/p.parent.name/p.name).read_bytes()
                if p.suffix=='.html':
                    assert '.webp' not in p.read_text('utf8')
                z.write(p,'Kontrola/'+p.relative_to(docs).as_posix())
    with zipfile.ZipFile(target/name) as z:
        assert z.testzip() is None
        print(name,len(z.namelist()),(target/name).stat().st_size)
