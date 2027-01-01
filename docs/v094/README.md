# Strančice Online V0.9.4 · nákupy a batoh

Samostatná offline hra pro prohlížeč s WebGL 2, větev `codex/v094-station-life`. Výchozí [V0.9.3](../v093/README.md) je v commitu 48bb6b5. [Mapa](mapa.html) se spouští po stažení. Zobrazí 441 sektorů, měření ploch vůči RC, 31 původních podnětů, 29 individuálních budov V092, dopravu, obě prodejny a novou zeleň. Klepnutí vybírá nejbližší značku v dosahu, pro samotný sektor vypni vrstvy značek. Nejbližší pojmenovaná ulice je orientační. Podklad polygonů je pro zobrazení zjednodušený o 4,5 cm a zaokrouhlený na centimetry.

## Jak si zahrát

1. Otevři Strancice_V094.html v aktuálním Chromu nebo Edge. V menu stiskni Hrát. V dolní nabídce zvol místo 78 [Kiosek u nádraží](kiosek.jpg) nebo 79 [Potraviny na Revoluční](potraviny.jpg).
2. Postav se před okénko či dveře do 2,85 m a obrať se k nim. E nebo tlačítko Nakoupit otevře prodej. Otevírací dobu ukazuje panel. Začínáš v pondělí s 300 Kč. Kiosek prodává tři druhy zboží v pracovní dny od 6 do 18 hodin. Potraviny prodávají pět druhů od 7 do 21 hodin, v neděli od 8 hodin. Jde o herní rozvrh a herní ceny.
3. P nebo tlačítko [Batoh](batoh.jpg) otevře zásoby. U každé položky vidíš počet a přírůstek sytosti. Neseš nejvýše 12 kusů každého druhu. V batohu můžeš jíst a pít. Při plné sytosti se zásoby nespotřebují. Esc zavře panel. Obchod i batoh pozastavují svět.
4. V Menu zvol Uložit, příště Načíst. Prohlížeč musí povolit místní úložiště. Při přejmenování HTML nebo změně umístění či profilu nemusí být původní data dostupná. Verze má oddělený klíč strancice-play-v094. Pokud chybí, pokusí se o starší záznam strancice-play-v077 na stejném originu. Zachová jeho data a inicializuje nový batoh. Neplatný batoh je odmítnut před změnou rozpočtu. Uložení během jízdy a v nadhledu zůstalo omezené.
5. J a K připraví vlak v příslušném směru, E ovládá nástup a výstup, G zkrátí čekání. T přistaví auto, M otevře herní mapu a V přivolá výtah.

## Rozsah přenosu a jistota

Výběr vychází z nákupů a konzumace v dřívějším StranciceLifeDirector a dat [LifeSim](../../Data/LifeSim/). Skript používá pět položek bez věkového omezení ze shopping.json, počáteční částku podle scénáře student_15 a částku na týden z economy.json. Hráč si ponechal původní možnosti řízení. Nevybírá se věk ani celý scénář. Z opening_hours.json jsou použité herní profily str-benea pro fiktivní kiosek a str-billa pro prodejnu. Umístění odkazuje na objekty herní mapy. Přiřazení prodejce, sortiment a rozvrh nejsou ověřením reálných provozoven. Prodej probíhá u vstupů. Veřejné ani soukromé interiéry nebyly domodelovány.

V0.9.4 používá stávající délku herního dne 1 440 sekund simulace. Po přirozené půlnoci se změní den v týdnu. Při pevně nastavené denní době zůstane den stejný. Zůstatek se zvýší o 200 Kč za 10 080 sekund aktivní simulace i při pevném osvětlení, samotný posun hodin nic nepřipíše. Sytost klesá o bod za 18 sekund simulace. Nula nemá zdravotní postih. Tyto parametry, kapacita batohu a počáteční sytost 58 % jsou návrh pro hru.

## Ověření

- [Nezměněné HTML v offline Chromiu](hrani.txt) prošlo přes všech 79 voleb místa, nákup u obou prodejen, sytost, zavřený obchod, nedostatek peněz, uložení a obnovu, vadný stav, starší klíč a rozjezd S9. Vznikly tři snímky přímo z této verze. [SHA-256](SHA256.txt).
- [Kontrola modelu](obchody.txt) zahrnuje všech 20 160 minutových případů pro dvě provozovny, přechody dnů, celý týden příspěvků, sedm vadných stavů, kapacitu a ochranu před přečerpáním. Srovnání zabalené specifikace světa a kolizní mřížky proti V093 je binárně shodné. Modul vlaku se liší pouze přidáním ztišení při otevřeném panelu. Měření 441 sektorů se proto přebírá z V093.
- [22 tras auta](auta.txt), [výhybné trasy pěších a výtahy](test.txt), [místní doprava](doprava.txt), [vlak](train.txt), [kontakt a výměna cestujících](sberac.txt). Jízdy a test výtahů proběhly před úpravou šířky tlačítek a doplněním ztišení. Ovládání v prohlížeči, kontrola stavu, dopravy a sběrače byly ověřeny na výsledném souboru. [Offline prohlížeče](prohlizec.txt) pokrývají také všech 20 porovnání obrazů a všechny položky mapy.
- Testy využívají Linux, Chromium, SwiftShader, Node.js a Python. Bez fyzického měření FPS, zkoušky na Windows nebo sestavení Unreal Engine. Snímky pocházejí ze hry. Mapové podklady © ČÚZK a © OpenStreetMap contributors (ODbL). Fotografie a videa nejsou přibalené.

## Další vývoj

Nejprve rozlišit výškové úrovně pěšího grafu v okolí šachet a lávky. V [kontrole os](../v093/kontrola-31.csv) zbývá 18 průchodů a devět výšek. Doplnit důkazy k fasádám Úzké a Sokolské a k parcelám. Archiv fotografií přesáhl přenosový limit, původní DJI a Street View nebyly přímo prohlíženy. Využít dostupné podklady jen podle příslušných licencí, nezveřejňovat soukromá média. Dále otestovat konflikty na křižovatkách při souběhu autobusů s chodci. Přenos domácností, školy, zaměstnání a denních režimů je otevřený.

## Sestavení po V093

```sh
P=Tools/Blender/Playable
D=$P/v094
R=Saved/Review
python "$D/build.py"
node "$D/check.cjs"
python "$D/play.py"
node "$P/v093/traffic.cjs" V094
node "$P/v093/contact.cjs" "$R/Strancice_V094.html"
node "$P/v084/train.cjs" "$R/Strancice_V094.html"
node "$P/v092/inspect.cjs" V094
node "$P/v086/regress.cjs" docs/v094/jizdy.json V093 V094
python "$D/map.py" "$R/qa-map.gz"
python "$D/map.py" "$R/qa-map.gz" "$R/Mapa_V094.html"
python "$P/v093/gallery.py" "$R/Srovnani_V093.html"
python "$D/viewcheck.py" "$R"
```
