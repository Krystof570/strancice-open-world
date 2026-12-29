"""Make a portable before/after viewer from two capture.py directories."""
from pathlib import Path
import base64,json,sys
from capture import views

notes="""celo|CityElefant u nástupiště|Souprava stojí u jižní hrany. V obou pohledech sleduj stejnou část stanice, původní statická souprava byla na jiné koleji.
vlak|Nástup do S9|Modrobílé vozy mají pohyblivé dveře. K nástupu slouží J a potom E.
sterk|Detail svršku|Průběžné hlavy kolejnic, dříky, patky, upevnění, betonové pražce, šedé lože a postranní žlab.
oblouk|Oblouk za obcí|Samostatné osy obou kolejí. Porovnejte rozteč pražců, okraje náspu a tvar vedení.
koleje|Nádraží a lávka|Kolejiště používá stejnou geometrii jako trať za nádražím. Výšky jsou odvozené.
jazyk|Zhlaví směrem k přejezdu|Odbočení sleduje tečnu průběžné koleje. Jazyky a přídržnice jsou zjednodušené, výhybka se nepřestavuje.
prejezd|Hrdinů u závor|Výstraha a pohyblivá ramena reagují na polohu vlaku. Na snímku je otevřený přejezd.
vyjezd|Hrdinů od jihu|Napojení asfaltu na úroveň kolejnic. U chodníku zůstává snížená hrana.
tunel|Východní železniční most|Silnice v zářezu pod dvojicí kolejí. Opěry, zábradlí a světlost jsou modelové.
dalnice|Kunická pod D1|Podélný profil dolní silnice, dvě samostatné konstrukce nad ní. Horní vozovky jsou pohledový model.
spodek|Pod mostem v Rudé armády|Pohled z úrovně kolejí pod zachovanou mostovkou. Kontrola průjezdného prostoru.
most|Rudé armády|Horní přejezd zůstává sjízdný. Změny pod ním jsou vidět lépe z tratě.
rez|Západní zářez|Samostatný profil obou průběžných kolejí v místě nadjezdu.
sit|Na Sídlišti|Odhad hranice zahrady, svislé kovové díly a stříhaná zeleň. Prázdné plochy ponechávají prostor pro přístup.
zahrada|U Parku|Pohled podél zahrad. Sloupky a podezdívky sledují terén, typy jsou odhadnuté.
vyhlidka|Na Vyhlídce|Řidší osazení ulic podle odstupu od domů a veřejných cest. Poloha plotů není katastrálně potvrzena.
domy|Obytná ulice|Porovnejte předzahrádky, výškové osazení a průchody v oplocení.
sidle|Zahrady od křižovatky|Pohled podél otevřených prostor a souvislých polí oplocení v Na Sídlišti.
sokol|Sokolovna|Zešikmení hlavní střechy, světlé koncové pásy a nižší boční díl. Odhad podle půdorysu a ortofota.
hala|ZŠ a tělocvična|Oddělená střešní pole, rámování a nové uspořádání fotovoltaiky. Počet článků je orientační.
radnice|Obecní dům|Zachována starší křídla. Komíny a detaily okapu u Sokolské jsou interpretační.
podlipami|Pod Lipami|Doplněná zpevněná vrstva na okraji náměstí. Původní dlažba v centru místy prosvítá.
prumyslova|Průmyslová|Kontrolní pohled podél chodníku. Zvýšené zpomalovací polštáře zůstaly zachované.
rev|Revoluční|Kontrolní pohled u přechodu na rozšířené trase dopravy. Nové vozidlo se objeví podle okamžiku průjezdu.
skolka|Ke Školce|Stávající školka a upravené okolí ulice. Fasáda čeká na podrobnější referenci.
souprava|Stanice z výšky|Nová poloha spoje vůči lávce a nástupištím.
jednotka|Původní poloha vlaku|Pohled na kolej uvolněnou po odstranění statického modelu.
lavka|Uvnitř lávky|Kontrolní záběr krytého průchodu, který zůstal dostupný výtahy."""
def make(before,after,dest):
    rows=[]
    for line in notes.splitlines():
        key,title,note=line.split('|')
        images=['data:image/jpeg;base64,'+base64.b64encode((src/(key+'.jpg')).read_bytes()).decode() for src in [before,after]]
        rows.append([key,title,note,views[key],*images])
    assert {r[0] for r in rows}==set(views)
    html=Path(__file__).with_name('gallery.html').read_text('utf8')
    dest.write_text(html.replace('/*DATA*/',json.dumps(rows,ensure_ascii=False)),'utf8')
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
