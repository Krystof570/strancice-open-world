"""Verify game inputs and create a private offline delivery."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'gameplay'))
from package import world_parts

DOCS = Path('docs/experience')
STAMP = (2027, 1, 1, 0, 0, 0)
EMBEDDED = re.compile(r'[A-Za-z0-9+/]{160,}={0,2}')
EXTERNAL = re.compile(r'https?://|<iframe|<video|<audio\b', re.I)

def digest(contents):
    return hashlib.sha256(contents).hexdigest()

def verify(base, build):
    a, b = [path.read_text(encoding='utf-8') for path in (base, build)]
    assert world_parts(a) == world_parts(b), 'The map manifest or collision grid differs.'
    payloads = EMBEDDED.findall(a)
    assert payloads == EMBEDDED.findall(b), 'An inherited embedded payload differs.'
    assert not EXTERNAL.search(EMBEDDED.sub('', b)), 'Unexpected externally loaded media.'
    return len(payloads)

def package(base, build, gallery, output):
    count = verify(base, build)
    output.mkdir(parents=True, exist_ok=True)
    label = 'Strancice_Experience'
    target = output / (label + '.html')
    if target.resolve() != build.resolve():
        shutil.copyfile(build, target)
    files = {f.as_posix(): f.read_bytes() for f in DOCS.rglob('*')
             if f.is_file() and f.suffix in {'.md', '.jpg', '.txt', '.json', '.csv'}}
    files.update({target.name: target.read_bytes(), gallery.name: gallery.read_bytes(),
                  'THIRD_PARTY_LICENSES.md': Path('THIRD_PARTY_LICENSES.md').read_bytes()})
    files['SHA256SUMS.txt'] = ''.join(f'{digest(data)}  {name}\n' for name, data in sorted(files.items())).encode()
    archive = output / (label + '.zip')
    temporary = archive.with_suffix('.partial')
    try:
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            for name, data in sorted(files.items()):
                z.writestr(zipfile.ZipInfo(name, STAMP), data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=5)
        with zipfile.ZipFile(temporary) as z:
            assert z.testzip() is None
            for line in z.read('SHA256SUMS.txt').decode().splitlines():
                sha, name = line.split('  ', 1)
                assert sha == digest(z.read(name)), name
        temporary.replace(archive)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'{len(files)} verified archive entries; {count} unchanged embedded payloads. SHA-256 {digest(target.read_bytes())}')
    print(f'{archive.name} {archive.stat().st_size} bytes')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base', type=Path)
    p.add_argument('build', type=Path)
    p.add_argument('gallery', type=Path)
    p.add_argument('output', type=Path)
    opts = p.parse_args()
    package(opts.base, opts.build, opts.gallery, opts.output)
