"""Build the offline before/after viewer from validated Cycles pairs."""
import base64,hashlib,io,json
from pathlib import Path
from PIL import Image,ImageChops
from views import SHOTS

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
template=(HERE.parent/'DigitalTwin/review.html').read_text(encoding='utf-8')
template=template.replace('STRANČICE 1:1','STRANČICE · CENTRUM').replace('14. 12. 2026','15. 12. 2026')
template=template.replace('V0.7 &nbsp; Před','14. 12. &nbsp; Před').replace('V0.7.5 &nbsp; Po','15. 12. &nbsp; Po')
template=template.replace('</footer>',' · Obrazové reference Palickap, Wikimedia Commons (CC BY 4.0). Zobrazené výlohy a nápisy obchodů jsou ilustrativní. Sedm normálových map má v obou verzích neutrální náhradu.</footer>')
def validate(shots,area):
    out=ROOT/'Geo'/area
    preview=out/'Previews'
    frames=[]
    pairs=[]
    for key,(eye,aim,lens,title,note) in shots.items():
        images=[]
        settings=[]
        encoded=[]
        pair=dict(view=key,title=title,files=[])
        for stage in ['Before','After']:
            path=preview/f'{key}_{stage}.jpg'
            blob=path.read_bytes()
            img=Image.open(io.BytesIO(blob))
            assert img.size==(1280,720) and img.format=='JPEG' and img.convert('L').getextrema()[1]>100
            images.append(img.convert('RGB'))
            settings.append(json.loads(path.with_suffix('.json').read_text(encoding='utf-8')))
            pair['files'].append(dict(name=path.name,sha256=hashlib.sha256(blob).hexdigest()))
            encoded.append('data:image/jpeg;base64,'+base64.b64encode(blob).decode('ascii'))
        assert settings[0]==settings[1],key
        cfg=settings[0]
        assert cfg['samples']==32 and cfg['width']==1280 and cfg['f_mm']==lens
        assert max(abs(a-b) for a,b in zip(cfg['location'],(eye[0],-eye[1],eye[2])))<.0001
        diff=ImageChops.difference(*images).convert('L')
        pair['changed_px_above_12']=sum(diff.histogram()[13:])
        assert pair['changed_px_above_12']>1000
        frames.append([title,note,*encoded])
        pairs.append(pair)
    assert len(pairs)==len(shots) and template.count('/*RENDERS*/[]')==1
    (out/'renders.json').write_text(json.dumps(pairs,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return frames

def build(result,frames,markup):
    result.parent.mkdir(parents=True,exist_ok=True)
    result.write_text(markup.replace('/*RENDERS*/[]',json.dumps(frames,ensure_ascii=False)),encoding='utf-8')
    print(result,len(frames),result.stat().st_size)

if __name__=='__main__':
    build(ROOT/'Saved/Review/Strancice_Centrum_porovnani.html',validate(SHOTS,'Centre'),template)
