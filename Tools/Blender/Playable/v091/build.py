"""Combine the V09 RC architecture with V086 terrain, including both material tables."""
import json
from pathlib import Path
import sys
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
REVIEW=Path('Saved/Review')
sys.path.insert(0,str(HERE.parent/'v086'))
import build as surfaces

def exactly(page,old,new):
    if page.count(old)!=1:
        raise ValueError(f'Compatibility check failed: {old[:80]}')
    return page.replace(old,new)

def integrate(page):
    # 42–48 are occupied by the architecture and Sokolovna. The pavement
    # table, kerb, material dispatch and wet-surface filter move together.
    page=exactly(page,'0,41,43,44,45,46,26,47]','0,41,49,50,51,52,26,53]')
    page=exactly(page,'0x848078,44);','0x848078,50);')
    block=(HERE.parent/'v086/materials.glsl').read_text()
    remapped=block
    for i in range(43,48):
        remapped=remapped.replace(f'kind=={i}.',f'kind=={i+6}.')
    remapped=remapped.replace('kind>=43.&&kind<=47.', 'kind>=49.&&kind<=53.')
    page=exactly(page,block,remapped)
    page=exactly(page,'material!=43.&&material!=44.&&material!=45.&&material!=46.',
                      'material!=49.&&material!=50.&&material!=51.&&material!=52.')
    # These two legacy overlays sit 18 mm above the now complete P+R lots.
    # Retain the RC survey in spec, let the continuous V086 surface own them.
    start=page.index(' // Two paved forecourts traced')
    stop=page.index(' // Ke Školce, bend north',start)
    assert 'spec.arch84.parking' in page[start:stop]
    page=page[:start]+page[stop:]
    assert 'bool architecture=kind>=42.&&kind<=47.' in page
    assert 'if(kind==48.)' in page
    assert '0.9 RC' in page
    return page.replace('0.9 RC','0.9.1')

def main():
    source=REVIEW/'Strancice_V09_RC.html'
    target=REVIEW/'Strancice_V091.html'
    if not source.exists():
        subprocess.run([sys.executable,str(HERE.parent/'v09/build.py')],check=True)
    with tempfile.TemporaryDirectory(dir=REVIEW) as work:
        stage=Path(work)/'stage.html'
        surfaces.build(source,stage,REVIEW/'surface091.json')
        spec,page=surfaces.read_game(stage)
        ref=REVIEW/'Strancice_V086.html'
        if ref.exists():
            before,_=surfaces.read_game(ref)
            for key in ('paving','rail83','lifts','railways','route','footprints'):
                assert spec[key]==before[key],key
            assert spec['surface86']['cells']==before['surface86']['cells']
        page=integrate(page)
        stage.write_text(page.replace('@spec@',json.dumps(spec,ensure_ascii=False,separators=(',',':'))))
        stage.replace(target)
    print(target,target.stat().st_size)

if __name__=='__main__':
    main()
