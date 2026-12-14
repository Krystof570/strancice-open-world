"""Bundle only paired, verified Cycles renders into one offline review page."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
GEO=ROOT/'Geo/DigitalTwin'
shots=[
('Pivovarska','Pivovarský rybník','Pohled od silnice. Všimni si přední hrany vody, trsů u břehu a korun stromů na druhé straně.'),
('Mostek','Mostek na Pivovarské','V původní scéně chyběl kus asfaltu nad potokem. Vpravo je vizuální propojení obou konců.'),
('Revolucni','Revoluční','Pohled do zatáčky. Zkontroluj okraje vozovky, chodníky, ploty a živé ploty.'),
('Skola','Škola od Pivovarské','Parkovací místa, oplocení a žlutý obklad. Rozložení oken je stále zjednodušené.'),
('Breh','Břehy z výšky','Hladina a návaznost na silnici. Výška břehů je odvozená z terénu.'),
('Hriste','Školní hřiště','Půdorys vychází z OSM. Čáry, branky a výška sítí jsou odhady.'),
('Hrdinu','Hřiště u Hrdinů','Poloha podle mapy. Barevnost povrchu i vybavení zbývá potvrdit.'),
('Park','Malé hřiště','Ukázka vybavení na mapovaném půdorysu. Jednotlivé herní prvky jsou návrh.'),
('Centrum','Centrum z výšky','Barevné skupiny střech podle ortofota a doplněná zeleň v centrálním výřezu.'),
('Station','Nádraží','Kontrolní kamera z V0.7. Ověřuje zachování předchozího modelu nástupiště.'),
('Square','Náměstí Emila Kolbena','Kontrolní kamera z V0.7. Změny jsou v této části menší.'),
('School','Školní průčelí','Druhý pohled na školu ze starší kamery.'),
('Driver','Za volantem','Kontrola výhledu na silnici z původní kamery vozidla.'),
('Residential','Obytná ulice','Kontrolní pohled. Mimo centrum zůstávají rozsáhlá místa bez detailů zahrad.'),
('Student','Start studenta','Kontrolní záběr u původního herního startu.'),
('Adult','Start dospělého','Kontrolní záběr u původního herního startu.'),
('Aerial','Širší okolí','Přehled terénu z původní letecké kamery. Podrobnější porost je v centru.')]
def build(out):
    data=[]
    report=[]
    for key,title,note in shots:
        a,b=[GEO/'Previews'/f'{key}_{state}.jpg' for state in ('Before','After')]
        settings=[json.loads(path.with_suffix('.json').read_text(encoding="utf-8")) for path in (a,b)]
        assert settings[0]==settings[1],key
        rgb=[np.asarray(Image.open(p).convert('RGB')).astype(np.float32) for p in (a,b)]
        assert all(im.shape==(648,1152,3) and im.std()>4 for im in rgb)
        report.append(dict(id=key,settings_match=True,samples=settings[0]['samples'],
                           mean_absolute_rgb_change=round(float(abs(rgb[0]-rgb[1]).mean()),3),
                           sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in (a,b)]))
        data.append([title,note]+['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (a,b)])
    (GEO/'renders.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    template=(Path(__file__).with_name('review.html')).read_text(encoding='utf8')
    out.write_text(template.replace('/*RENDERS*/[]',json.dumps(data,ensure_ascii=False)),encoding='utf8')
    print('Compared',len(report),'matched cameras',out.stat().st_size)
if __name__=='__main__':build(Path(sys.argv[1]))
