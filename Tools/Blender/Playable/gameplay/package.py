"""Bundle the playable game, documentation, test reports and in-game screenshots."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

def world_parts(page):
    start=page.index('const spec=')+len('const spec=')
    _,end=json.JSONDecoder().raw_decode(page[start:])
    packed=page.split('const grid=await unzip("',1)[1].split('"',1)[0]
    return page[start:start+end],packed

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('build',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    base,build=(path.read_text(encoding='utf-8') for path in (args.base,args.build))
    assert world_parts(base)==world_parts(build), 'The gameplay build changed world data.'
    encode=re.compile(r'[A-Za-z0-9+/]{160,}={0,2}')
    assert encode.findall(base)==encode.findall(build),'Embedded material or geodata differs.'
    forbidden=re.compile(r'https?://|github_pat_|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|<iframe|<video|<audio\b',re.I)
    assert not forbidden.search(encode.sub('',build))
    prefix='Strancice_Gameplay'
    target=args.output/(prefix+'.html')
    target.write_bytes(args.build.read_bytes())
    doc=Path('docs/gameplay')
    docs={file.name:file.read_bytes() for file in doc.iterdir() if file.suffix in {'.txt','.md','.json','.jpg','.csv'}}
    files={**docs,prefix+'.html':target.read_bytes(),'THIRD_PARTY_LICENSES.md':Path('THIRD_PARTY_LICENSES.md').read_bytes()}
    files['SHA256SUMS.txt']=''.join(f'{hashlib.sha256(data).hexdigest()}  {name}\n' for name,data in sorted(files.items())).encode()
    archive=args.output/(prefix+'.zip')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,value in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name,(2027,1,1,0,0,0)),value,
                       compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for row in z.read('SHA256SUMS.txt').decode().splitlines():
            digest,name=row.split('  ',1)
            assert hashlib.sha256(z.read(name)).hexdigest()==digest
    print(len(files),'files verified',archive.stat().st_size)

if __name__=='__main__':
    main()
