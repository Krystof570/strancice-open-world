"""Join engineering evidence to the historical audit without assigning new photo scores."""
from pathlib import Path
import math,json,csv
here=Path(__file__).parent
root=here.parents[1]
s=(root/'Saved/Review/Strancice_V083.html').read_text('utf8')
spec=json.loads(s.split('const spec=')[1].split(';')[0])
route=json.loads((root/'Saved/Review/run083.tmp').read_text())
fronts=spec['gardens']
layers={'rail':[[pt[:2] for pt in path] for path in spec['railways']], 'route':[p[:2] for p in route],
        'fence':[[[round(x+l*u,2),round(z+l*v,2)] for l in [-w+.116,w-.116]] for x,z,u,v,w,*_ in fronts]}
(here/'vrstvy.json').write_text(json.dumps(layers,separators=(',',':')))
with (here.parent/'v082/stav.csv').open(encoding='utf-8-sig') as file:
    rows=list(csv.reader(file,delimiter=';'))
header=rows.pop(0)
header[4:7]=['stav_V083','zásah_V083','nejistota_V083']
header+=['plotová_pole_do_40_m','stav_V082','změna_V082','k_ověření_V082']
specific={
'K4':('Obecní dům má doplněné komíny, svody a přístřešek u Sokolské.','Ověřit polohu prvků na fasádě a hřeben ve dvoře.'),
'K5':('Sokolovna má podélnou lomenou střechu s nižším pásem, světlými konci a svody.','Půdorys dle registru, členění z ortofota. Sklon a výšky jsou odhady.'),
'K6':('Čtyři samostatné skupiny panelů a lemování na střeše školy, členění čelní stěny.','Členění vychází z ortofota, počet článků a technické detaily jsou odhad.'),
'K9':('Doplněná dlažba u náměstí a nová plynulá interpolace pod vozidlem.','Vizuálně prověřit švy na styku se starou plochou.'),
'32':('Přístup ke třem vozům CityElefantu, nová geometrie kolejí a vedení pod lávkou.','Výtah testován. Polohu závěsů ani interiér nelze ověřit ze země.'),
'33':('Nástupiště S9 s funkčním nástupem a výstupem, viditelným svrškem a pohyblivou soupravou.','Přidělení koleje je herní. Zkontrolovat mezeru u nástupních hran.'),
'31':('Zachovaný průchod a výtahy nad novým svrškem, průjezd funkční jednotky.','Ověřit skutečnou výšku drátu a konstrukci závěsů.'),
'27':('Výstraha, střídání světel, zvuk, pohyblivá ramena a úrovňové napojení obou kolejí.','Sekvence je herní, provozní časování není ověřeno.'),
'67':('Závory reagují i na návrat vlaku od východu. Kontrola blokování a příjezdu od jihu.','Zbývá ověřit chování při stání vozidla přímo na kolejích.'),
'34':('Stanice má provoz S9, doplněné postavy na nástupištích a nový kolejový svršek.','Výpravní budova zachována z V0.8.2, čeká na srovnání s fotografiemi.')}
for k in ['K1','K2','K3','36']:
    specific[k]=('Doplňková vrstva dlažby náměstí a jeho obslužných větví. Stávající tvar domů zachován.','Překryvy původní dlažby a fasády čekají na kontrolu z ulice.')
for r in rows:
    i=r[1];old=r[4:7]
    n=sum(math.hypot(float(r[7])-x,float(r[8])-z)<=40 for x,z,*_ in fronts) if r[7] and r[8] else None
    if i in specific:status=['Místní úprava',*specific[i]]
    elif i in ['10','15','25','29','42','57','60'] or n is None:
        status=['Neurčeno','Bez samostatného zásahu podle této karty.','Bez nových fotografií zůstává identifikace otevřená.']
    elif n:
        status=['Odhad okolí',f'V okruhu 40 m je {n} odhadovaných polí oplocení. Poloha byla kontrolována proti půdorysům a zpevněným plochám.','Bez údajů o parcelách. Ověřit volné vjezdy a způsob ukončení polí.']
    else:
        status=['Převzato','Místní model zachován z předchozí verze. '+old[1],old[2]]
    r[4:7]=status
    r.extend(['' if n is None else n,*old])
assert len(rows)==92 and len({r[1] for r in rows})==92
with (here/'stav.csv').open('w',encoding='utf-8-sig') as file:
    w=csv.writer(file,delimiter=';');w.writerow(header);w.writerows(rows)
from collections import Counter
print(Counter(r[4] for r in rows))
