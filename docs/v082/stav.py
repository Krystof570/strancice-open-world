"""Append current implementation and remaining acceptance checks to the independent V08 list."""
from pathlib import Path
import csv
dst=Path(__file__).parent
records={}
def mark(keys,category,detail,test):
    for k in keys.split():
        assert k not in records,k
        records[k]=[category,detail,test]
local='Místní úprava'
prior='Převzato z V0.8.1'
rule='Společná úprava'
closed='Technicky vyřešeno'
pending='Otevřeno'
mark('K10',closed,'Náhrada chybějících výšek, napojení mřížky, odstranění zdvojených stěn.','Ověřeno testem world.cjs. Samostatně zůstává vzhled skutečné fasády.')
mark('K11',closed,'Plynulý přechod na obvodový rastr u Z 1216.','Ověřeno testem world.cjs po 5 cm na obou stranách švu.')
mark('34',local,'Průčelí výpravní budovy zachováno, nová dlažba a západní soused.','Skutečné výšky a boční vazbu zaměřit.')
mark('35',local,'Doplněn OSM 367956645 s dvoubarevnou střechou, chodníkem a doplňky.','Prověřit výšku, otvory, obsazenost a tvar napojení u kontejneru.')
mark('39',local,'Původní plochá horní hrana překryta valbami, světlé křídlo, střešní okna, římsy a přístřešek.','Potvrdit sklon, členění pater a odstín.')
mark('37 38',local,'Dlažba navazuje na přechody V0.8.1. Doplněna zebra u Zahradní a hmatové pruhy.','Prověřit snížení obrubníků ve starém jádru.')
mark('K1',local,'Valby severního křídla, komín a lemování tří polí původní arkády.','Přesná křivka oblouků a barva omítky zůstávají odhadem.')
mark('K2',local,'Samostatné střechy obou ramen, šikmé hřebeny a příčné štíty.','Ověřit napojení na oblý balkon a styky střešních ploch.')
mark('K3',local,'Dvě šikmá křídla nad stávajícím obrysem, světlíky a komín.','Zkontrolovat dvorní výšky a skutečné světlíky.')
mark('K9',local,'Další zebra přes parkovací větev, stání a lampy. Odstraněno pevně vložené auto v ose Revoluční.','Přesnou polohu parkovacích čar a počty ověřit v terénu.')
mark('41',local,'Původní řada keřů odstraněna. Zelený klín se světlým pásem, různou výškou zeleně, lavičkou a lampou.','Ověřit hranici v jižním cípu, druhy stromů a mobiliář.')
mark('27 67',closed,'Oba stojany i jejich kolize leží mimo nové pěší a jízdní pásy. Doplněny výplně přejezdu a směrové čáry.','Ověřeno testem world.cjs a jízdou v Hrdinů. Funkce světel a pohon závory zůstávají mimo tento zásah.')
mark('30',local,'Západní chodník a stojany rozšiřují přednádražní prostor. Přechod z V0.8.1 zůstal zachovaný.','Ověřen pěší profil u západní budovy. Upřesnit parkovací režim.')
mark('32 33',local,'Jedna nová statická patrová jednotka, výplně podél tratě. Výtahy a nástupiště zachovány.','Prošly kontroly v checks.cjs. Ověřit odstupy fyzickým měřením.')
mark('31','Kontrola funkce','Konstrukce lávky zachována, ověřen obousměrný průchod a vazba výtahů.','Prošly kontroly v checks.cjs. Kryt a spoje samostatně nezaměřeny.')
mark('24',closed,'Stejná výška všech vrcholů hladiny a tvarovaný břeh.','Hladina ověřena testem world.cjs. Ověřit absolutní výšku odtoku i skutečné místo fotografie.')
mark('4 6',local,'U 48026361 vyhrazen průchozí pás, ořez asfaltu a přesun obrubníku.','Průchod ověřen testem world.cjs. Ověřit geometrii všech vjezdů.')
mark('50',local,'Doplněna návaznost názvu Na Vyhlídce, užší profil, oplocení a brány.','Povrch a skutečný typ jednotlivých plotů potvrdit.')
mark('49',local,'Jižní návaznost Na Vráž v liniích hry se jménem a materiálem.','Zaměřit hranici zpevnění vůči poli.')
mark('21 51 69 70 52 71',rule,'Prostorový ořez silnic podle domů a vyloučení kolidujících plotů.','Plošná kontrola ve verify.py. Místní brány, opěry a fasády vyžadují roh po rohu vlastní podklad.')
mark('75',local,'Doplněn přechod výšky obruby v blízkosti napojení Spojovací.','Kontrola obou stran a místní šířky zbývá.')
mark('61 64 59',prior,'Zachován posun přechodu a nájezdů na Revoluční. Upraven výškový profil.','Ověřit přesnou polohu vodicích proužků a větve.')
mark('8 5',prior,'Zachovány místní haly V0.8.1 a změněno generování okolních fasád.','Zaměřit všechny průmyslové vjezdy a stranu s nakládacími vraty.')
mark('65',prior,'Místní pravidlo fasády školky zachováno, vstup řeší nová volba hrany. Uvolněn příjezd přes plot.','Ověřit skutečnou polohu dveří a barvy.')
mark('9 12 13 17 26 40 K7',prior,'Převzaty místní zásahy V0.8.1 v širším okolí.','Platí původní místní přejímka, chybí přesné porovnání ze stejného místa.')
mark('11 18 36',pending,'Kontrolní pohled a úpravy u kolejí v sousedství. Bez přestavby zastávek.','Doplnit nástupištní hrany a skutečné polohy stojanů.')
mark('K4 K5 K6 K8 K12 K13 K14 K15 K16',pending,'Bez samostatné změny podle této karty.','Platí původní přejímka.')
mark('58 63 14 22 23 54 72 73',rule,'Nová volba vstupní hrany, okna a detaily blízké zástavby.','Potvrdit garážová vrata, zahrady a fasády samostatně. Typové řešení není místním zaměřením.')
mark('1 2 3 7 16 19 20 28 43 44 45 46 47 48 53 55 56 62 66 68 74 76',rule,'Přebírá obecná pravidla komunikací a zástavby. Bez samostatné rekonstrukce tohoto místa.','Ověřit místní rozdíly podle původního zadání.')
mark('10 15 25 29 42 57 60','Neurčeno','Bez spolehlivého přiřazení. Žádné doplnění podle pouhého pořadí snímků.','Dohledat společný orientační bod. Karta 42 je doplňková hypotéza.')
with open(dst.parent/'v081-audit/priority.csv',encoding='utf-8-sig') as f:
    fields,*rows=csv.reader(f,delimiter=';')
assert len(rows)==len(records)==92
with (dst/'stav.csv').open('w',newline='',encoding='utf-8-sig') as f:
    out=csv.writer(f,delimiter=';')
    out.writerow(['priorita','úsek','lokalita','původní_odhad_V08_10','stav_V082','změna','ověření_a_zbytek','X','Z','původní_zadání','původní_přejímka'])
    for row in rows:out.writerow([*row[1:5],*records[row[2]],*row[7:9],*row[13:15]])
