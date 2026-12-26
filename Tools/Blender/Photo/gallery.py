"""One portable, offline gallery. Accept only matched, distinct Cycles frames."""
from pathlib import Path
import base64,json,hashlib
from PIL import Image,ImageChops
root=Path(__file__).resolve().parents[3]
data=root/'Geo/Photo'
frames=[];report=[]
shots=[
('Lavka','Přes kolejiště','Prkenná podlaha, průsvitná střecha, příhradové nosníky a odbočky na nástupiště.'),
('Stanice','Pohled na stanici','Nová osa měří podle mapy 45,52 m. Zastřešení sleduje obě nástupiště. Výšky jsou odhadnuté.'),
('Peron','První nástupiště','Střecha se zvedá nad schody. Sedadla a modré cedule doplňují původní dlažbu a žlutý pás.'),
('Balkony','Náměstí Emila Kolbena','Tři balkony obepínají nároží. Spodní má zelenou clonu. Oblouky a okna zůstaly na původních místech.'),
('Dvur','Dvůr u pošty','Dřevěná studna s kolem a členěnou střechou, dlažba a prosklená stěna. Poloha studny je přibližná.'),
('Pruchod','Od chodníku do dvora','Krytý průchod pod stávajícím podlažím má dřevěný rám a vývěsky. Jeho šířku zbývá změřit.'),
('Naves','Revoluční a náves','Zeleň uvnitř rozvětvení a obruby u přechodu. Polohy os a šířky komunikací zůstaly zachované.'),
('Park','Hřiště u parku','Skluzavka, hrazdy, kolotoč, pískoviště, lavičky a dvě provedení plotu. Poloha vybavení a okolních stromů je orientační.'),
('Mlyn','Průmyslový areál za kolejemi','Dvě barvy střešního pláště a vyvýšená věžička. Půdorys i původní řady oken zůstaly zachované.')]
def clean(p):
    # Blender writes scene paths into COM segments. Copy entropy data verbatim.
    src=p.read_bytes()
    assert src[:2]==b'\xff\xd8'
    result=bytearray(src[:2])
    i=2
    while src[i:i+2]!=b'\xff\xda':
        assert src[i]==255
        end=i+2+int.from_bytes(src[i+2:i+4],'big')
        assert i+4<=end<=len(src)
        if src[i+1]!=254:result.extend(src[i:end])
        i=end
    result.extend(src[i:])
    if result!=src:p.write_bytes(result)

for key,title,note in shots:
    paths=[data/'Previews'/(key+'_'+part+'.jpg') for part in ('Before','After')]
    for p in paths:clean(p)
    setup=[json.loads(p.with_suffix('.json').read_text())for p in paths]
    assert setup[0]==setup[1]
    a,b=[Image.open(p)for p in paths]
    assert a.size==b.size==(1024,576) and ImageChops.difference(a,b).getbbox()
    frames.append([title,note,*['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()for p in paths]])
    report.append(dict(view=key,settings=setup[0],sha256=[hashlib.sha256(p.read_bytes()).hexdigest()for p in paths]))
(data/'renders.json').write_text(json.dumps(report,indent=2)+'\n')
template=(root/'Tools/Blender/DigitalTwin/review.html').read_text('utf8')
html=template.replace('14. 12. 2026','26. 12. 2026').replace('V0.7.5 &nbsp; Po','V0.7.6 &nbsp; Po').replace('V0.7 &nbsp; Před','V0.7.5 &nbsp; Před')
assert html.count('/*RENDERS*/[]')==1
target=root/'Saved/Review/Strancice_V076_porovnani.html'
target.parent.mkdir(exist_ok=True,parents=True)
rendered=html.replace('/*RENDERS*/[]',json.dumps(frames,ensure_ascii=False)).encode('utf8')
if not target.exists() or target.read_bytes()!=rendered:target.write_bytes(rendered)
print('MATCHED',len(report))
