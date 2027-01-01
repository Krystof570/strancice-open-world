"""Create a reproducible offline ZIP and uncached, static HTTP release directory."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import zipfile

DOCS = Path('docs/performance')
PROTECTED = re.compile(r'https?://|Bearer\s+[A-Za-z0-9._-]{12,}|github_pat_|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|<iframe|<video|<audio\b',re.I)
MEDIA = re.compile(r'[A-Za-z0-9+/]{160,}={0,2}')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_assets(base, final):
    # This release inherits every embedded mesh, compressed payload and texture
    # byte-for-byte from V094. Refuse to package new unknown media or credentials.
    assert MEDIA.findall(base) == MEDIA.findall(final), 'Embedded payloads differ from the approved input.'
    assert not PROTECTED.search(MEDIA.sub('',final)), 'Unexpected external endpoint, media tag or credential-like text.'
    def spec(html):
        encoded = html.split('const spec=',1)[1]
        _, end = json.JSONDecoder().raw_decode(encoded)
        return encoded[:end]
    assert spec(base) == spec(final), 'World payload changed'

def gzip_encode(data):
    return gzip.compress(data, compresslevel=6, mtime=0)

def archive(target, files):
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,data in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('game',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    base,final=args.base.read_text(encoding='utf-8'),args.game.read_text(encoding='utf-8')
    validate_assets(base,final)
    prefix,tail=final.split('<script>',1)
    script,suffix=tail.rsplit('</script>',1)
    js=script.encode()
    filename=f'game-{digest(js)[:12]}.js'
    index=(prefix+f'<script src="{filename}" defer></script>'+suffix).encode()
    web={filename:js,filename+'.gz':gzip_encode(js),'index.html':index}
    web['LICENSES.md']=Path('THIRD_PARTY_LICENSES.md').read_bytes()
    web['DEPLOY.md']=(DOCS/'DEPLOY.md').read_bytes()
    web['SHA256SUMS.txt']=''.join(f'{digest(data)}  {name}\n' for name,data in sorted(web.items())).encode()
    release=args.output/'Strancice_Performance_Web'
    release.mkdir(exist_ok=True,parents=True)
    for name,value in web.items():(release/name).write_bytes(value)
    archive(args.output/'Strancice_Performance_Web.zip',web)
    offline={path.name:path.read_bytes() for path in DOCS.iterdir() if path.suffix in {'.md','.json','.csv','.jpg','.txt'}}
    offline['THIRD_PARTY_LICENSES.md']=web['LICENSES.md']
    offline['Strancice_Performance.html']=args.game.read_bytes()
    offline['SHA256SUMS.txt']=''.join(f'{digest(data)}  {name}\n' for name,data in sorted(offline.items())).encode()
    archive(args.output/'Strancice_Performance_Offline.zip',offline)
    print(f'Offline HTML {len(offline["Strancice_Performance.html"]):,} B. Web index {len(index):,} B, JS {len(js):,} B, gzip {len(web[filename+".gz"]):,} B.')

if __name__=='__main__':
    main()
