# Technické předání pro modelování

Výchozí větev `codex/v08-real-world-overhaul`, commit `1360ddaedc0a767fbb77b7a33cbf2e725f3caf90`. Žádný zásah do generátoru hry. Uvedené prahy jsou návrhy přejímky, nepředstavují geodetickou přesnost. Identifikátory 1–76 a K1–K16 propojují [karty](zadani.md), [CSV](priority.csv), [GeoJSON](lokality.geojson) a [atlas](atlas.html).

## Vstupy a souřadnice

- Dodané Strancice_V08.html, SHA-256 `1d2f6db067145b6120febb1ee2f3fc808682b8f5fc6d78eff20b8832dbba76ea`. Všech devět modulů JS z adresáře v08 bylo nalezeno v HTML. Export land.pack dává po sjednocení JSON stejné homes, lines, cover a ponds. Dvoumetrový výškový rastr se shoduje po rozbalení. Kontrola statické geometrie se vztahuje k přiloženému buildu. Kompletní rebuild ze starší V0.7.7.1 nebyl součástí srovnání.
- Web má X východ, Z jih, výšku Y nahoru, vše v metrech. E = 475997 + X, N = 5533933 − Z v EPSG:25833, Bpv = 425 + Y v metrech. Blender používá (X, −Z, Y), Unreal lokálně (100X, 100Z, 100Y) v cm. U hotových anchor_cm už dál nenásobit. GeoJSON má pořadí délka, šířka ve WGS84. Zaokrouhlení není přesnost zaměření.
- Orientace v tabulkách je od síťového severu po směru hodin. U obdélníku jde o delší osu modulo 180°, nikoli směr vchodu. U L a téměř čtvercových obrysů použít přímo jednotlivé hrany polygonu. X_box a Z_box jsou středy osově orientovaných mezí, mohou ležet mimo objekt. Plocha je plocha použitých vnějších obrysů bez vnitřních děr. Půdorysy v HTML jsou zaokrouhleny na 0,01 m.
- Raster ORT má hranice X 653–1153, Z 793–1293, rozlišení 0,25 m. Jádro dle land.js pokrývá X 630–1056, Z 734–1216, horní konce intervalů vyloučeny. Společný výřez 403 × 423 m má 1612 × 1692 px. Převod polohy středu pixelu ve společném výřezu je X = 653 + (u + 0,5)/4, Z = 793 + (v + 0,5)/4. U starších referencí prověřit datum, perspektivu a zákryty střech. Ruční vodítka mají nejistotu řádu metrů.

## Soubory a použití

| Soubor | Obsah |
|---|---|
|[budovy.csv](budovy.csv)|1 338 záznamů, rozměry obalu, orientace, podlaží, generátor, rozsah terénu po vrcholech a výšky modelu. Nejbližší pojmenovaná osa je geometrická vazba, nikoli adresa.|
|[vyrezy-ruian.geojson](vyrezy-ruian.geojson)|143 obrysů jádra a osm vybraných z okolí. Obal = délka, šířka, osa. Samostatná vrstva ČÚZK.|
|[mezery-osm.geojson](mezery-osm.geojson)|18 kandidátů chybějících hmot OSM s ruční kontrolou v [mezery.md](mezery.md).|
|[ulice.csv](ulice.csv)|Úřední délky uvnitř výřezu, vzdálenosti a kontrola názvů, všechny ulice RÚIAN.|
|[pruniky.csv](pruniky.csv)|9 plošných průniků obálky silnice či chodníku s půdorysem. Bod je těžiště průniku.|
|[ploty.csv](ploty.csv)|17 hlášení překryvů kolizních kvádrů s vozovkou nebo chodníkem. Poloha je střed kolizní obálky a více řádků může patřit jedné překážce.|
|[kamery.csv](kamery.csv)|Pohledy 0–41 z načteného pole places po úpravách a dalších 12 kamer A0–A11. Úhly sklonu v radiánech. V08/0.jpg odpovídá položce 1 v menu. Zdvih je parametr flight, podesta je hodnota deck.|
|[voditka-ort.geojson](voditka-ort.geojson) a [voditka.csv](voditka.csv)|14 ručně odečtených orientačních linií. Uzavřený průběh je pomůcka k obkreslení, ne hotová kolize. U CSV jsou dvojice X,Z oddělené lomítkem.|
|[overit.py](overit.py) a [projekce.cpp](projekce.cpp)|Reprodukce shody vrstev, poloh stojanů, chyb výšky, uliční statistiky, projekce a odhadu střech. Nesestavuje HTML a neprovádí subjektivní hodnocení.|

CSV je UTF-8 s BOM, oddělovač středník a desetinná tečka. Prázdné pole není nula. Kladné ID patří RÚIAN, záporné je lokální konvence pro OSM way. Nezaměnit vrstvu domu s vrstvou uliční osy.

## Ověřené rozměry v projektových datech

| Objekt | ID | Obal m | Osa | Plocha m² | Co zachovat a kde je nejistota |
|---|---|---:|---:|---:|---|
|Stanice|14544679|23,14 × 13,42|90,1°|292,6|Jižní předsazení středního pole zhruba 1,26 m. Směr hřebene v modelu odpovídá, výška a průčelí potřebují kolmý záběr.|
|Západní soused|−367956645|17,36 × 10,12|91,0°|175,7|V ORT je delší střešní stopa ve směru sever–jih než v OSM. Prověřit přesah, výšku i spáru. Neprotahovat základ podle stínu.|
|Náměstí sever|27498506|21,74 × 15,07|53,7°|274,0|Podloubí leží na konkrétní kratší hraně 936,98/965,15 až 930,49/956,28. Délka tří modelových polí 10,992 m je téměř totožná s hranou.|
|Náměstí východ|26715023|24,26 × 17,55|126,8°|286,5|Pracovat po křídlech, ověřit severní odstup.|
|Náměstí jih|26715031|60,15 × 29,81|126,8°|865,5|Obal zahrnuje i nezastavěný kout. Vést hřebeny zvlášť, sklon nerotovat jako jediný celek.|
|Obchod|14545101|40,89 × 37,69|145,2°|804,7|Herní lišta výlohy má kolem 14,7 m. Natočení −0,677 rad vychází v půdorysu přibližně na 51,2°, shodně s místní šikmou hranou. Chybná je hlavně horní hmota.|
|Obecní dům|14548020|38,70 × 29,25|61,6°|615,7|Složený objekt s průchodem. Ověřit napojení dvorní a uliční výšky.|
|Sokolovna|14544661|43,20 × 21,78|48,0°|692,9|Ověřit postranní světlý trakt a nízký sklon.|
|ZŠ|14545942|72,11 × 59,92|55,4°|2172,9|Obal celého souboru, nevyrábět kvádr o uvedených rozměrech.|
|MŠ|14546574|76,52 × 21,79|105,6°|1052,9|Vstupní plot je u západního konce, střed obalu je přes 45 m od branky. Podlaží nelze bez další kontroly aplikovat na všechna křídla.|
|Průmyslová|14547031|12,43 × 11,26|137,7°|128,4|Nejmenší vzdálenost k ose hry 29,96 m, k RÚIAN 30,76 m. Vazba na vjezd zůstává otevřená.|
|Hala s věžičkou|14544644|47,86 × 15,81|91,4°|680,0|Směr modelových vrstevnic přibližně 91°. Ověřit rozmístění plechů a napojení, zachovat orientaci.|

## Ověření a limity výpočtu

**Střechy a objemy.** Rozbalení všech jemných bloků chunks přes batches, ne hrubé LOD. Hodnoty vrcholů jsou X = 600 + u16/128, Y = −45 + u16/512, Z = 718 + u16/128. Celkem 1 296 730 indexovaných trojúhelníků. V rastru zvítězí nejvyšší interpolovaný povrch. Barevná vrstva ukazuje základní barvu bez textur shaderu, světla a dynamických objektů. Šedá vrstva simuluje šikmé světlo z lokálního sklonu. Rastr neobsahuje později přidané prvky z centre.js, streets.js, procedurální okolí ani kabiny. Nepřítomnost takového prvku v projekci sama o sobě není závada. Doplňkové pohledy používají kopii HTML s dočasným nastavením kamery, WebGL v Chromiu se softwarovým vykreslením a profilem Ultra Low. Vzdálená mlha nebo konec vykreslování nedokazují chybějící stavbu.

Z 163 obrysů přiřazených generátorem do jádra bylo možné plně vzorkovat 139 v oblasti X 653–1056 a Z 734–1216. U 121 z nich jde o RÚIAN. Vnitřek zmenšený o 0,35 m dává percentily nejvyšších povrchů Bpv a podíl vyšší než medián terénu na hranici plus 2 m. Hranice pro ruční revizi byla méně než 55 %. Všechny výsledky jsou u doplňků OSM. Strom, přístřešek, zastaralý výřez nebo jiný systém vykreslení mohou výsledek zkreslit.

Pro určení směru měřím centrální diferenci na 0,5 m ve vnitřku odsazeném 1 m. Vodorovná část má velikost gradientu pod 0,07. Pro střešní směry beru gradient 0,13 až 1,6 a azimut lokálních vrstevnic modulo 180° po stupních. Směr vrstevnice je u dvou podélných ploch vodítkem hřebene. Není zárukou jediného skutečného hřebene. Obchod má 99,8 % nízkého sklonu a P10, P50 i P90 rovny 430,24 m Bpv. U jižního domu náměstí je plochých 42,1 % a nejčastější směr je 90° oproti 126,8° hlavního křídla. Na severu vychází 18,6 %, na východě 9,0 % a v obou případech dominuje 90°. To podporuje revizi střešních rovin, nikoli posun budov.

**Šablony.** Z 1 338 obrysů je 959 RÚIAN a 379 doplňků OSM. Mimo jádro využívá 1 081 základní paletu, 93 světlou a jeden specializaci MŠ. To je klasifikace funkce house podle středu obálky a prvního vrcholu, nikoli důkaz, že je každý dům vždy celý vidět. Mimo jádro má 399 budov neznámou podlažnost, ve hře obvykle nahrazenou jedním patrem. U 145 objektů je první hrana kratší než 2,1 m. Smyčka ji přeskočí, a protože běžné dveře připadají výhradně na první hranu, nevzniknou v této šabloně vůbec. U ostatních mohou směřovat do dvora. Osy oken jsou dány dělením délky 3,34 m nebo u MŠ 1,92 m. Římsa je vypočtený průměr výšek vrcholů včetně uzavíracího bodu plus 0,43 + 2,94 × počet pater. Rozsah vstupního terénu přesahuje 1,5 m u 136 vnějších obrysů, včetně chybného K10.

Střech je podle větvení kódu 396 jednoduchých sedlových, 770 podle nejdelší hrany a 9 plochých. To není soupis reálných střech. Pro první průchod připravit tabulku po ID s čelní hranou, normalizovanou polohou vstupu 0–1, typem jednotlivých střech, azimutem hřebene, soklem, římsou, patry po křídlech, členěním oken a důkazem pro každou výjimku. U sousedních domů odstranit okna na společné stěně. ID použít místo pořadí vrcholů. Začít u 14546574, 14547031, 93906404 a domů u 52. Přednost mají doložené čelní pohledy a nároží.

**Síť.** U každé úřední linie po ořezu na 2016 × 2016 m vzorkuji po metru od začátku v pořadí částí, bez zahrnutí koncového bodu. Měřím vzdálenost k nejbližšímu segmentu mimo paths a rail. Nejde o Hausdorffovu vzdálenost ani ověření povoleného směru jízdy. Druhá metrika pokrývá všechny linie stejného přesného názvu včetně pojmenovaných pěších cest. Proto může jmenná shoda na náměstí překročit shodu vozovek. Rozpor psaní K cihelně a K Cihelně sám není chybou geometrie. Šířka a strana chodníku jsou samostatná otázka.

**Průniky.** Pro segmenty se středem mimo jádro jsem vytvořil pravoúhlé pásy podle drawWays, sjednotil po názvu a typu a protnul s obrysy. Poloviční šířky jsou 3,13 m pro tertiary, 1,89 pro service, 1,68 pro track, 5,4 pro motorway, jinak místní hodnoty či základ 2,52. Chodník široký 1,45 m je vpravo ve směru dat u Průmyslové a K Pískovně, na opačné straně u Hrdinů, Revoluční a Rudé armády. V modelu se vybírá podle pořadí uzlů. Převrácení pořadí může změnit stranu. Plochy jsou půdorysné aproximace, bez přesahů 3,5 cm a dílčího ořezu na hraně jádra. Práh 0,25 m². U 3 242 obálek vygenerovaných verges po dlaždicích vyšlo 17 překryvů nad 0,05 m² s těmito pásy. Nejde o plnou kontrolu všech kolizí ani o počet nezávislých vad. Prvním krokem je vynechat vjezdy a spojit oblouky, ne plošně posunout domy.

**Hrdinů a voda.** Průsečíky kolejí s osou (1273,48 / 878,58) a (1272,64 / 883,53) dělí asi 5,02 m. Pevná skříň severu je 0,61 m uvnitř vozovky měřeno do jejího středu. Jižní je středem 0,55 m za krajem. Test v načtené hře v obou středech vrátil passable = true a blocked = false. Kontrola se týká statických objektů, pohyblivá auta mohou chůzi blokovat zvlášť. U branky MŠ na 1402,90 / 1019,35 je blocked = true, což je slučitelné se zavřenou brankou. U vody 24 jsem zachytil 14 934 emitovaných vrcholů včetně opakování z terrainTile pro příslušné dlaždice. Rozpětí 1,95 m je ve vlastní geometrii před animací hladiny. Výšku budoucí hladiny nelze spolehlivě vybrat jen průměrem okrajů.

**Výšková rozhraní.** Funkce passable kontroluje nejbližší vzorek. centreHeight interpoluje čtyři. Hodnota −32768 v int16 představuje mezeru. Poslední řádek má 839 neplatných z 853, na Z 734 je jich 351. Na souřadnicích K11 vychází změna o 7,12 m na 0,26 m délky. Jde o výpočet kamery a terénu, nikoli prokázanou sedmimetrovou díru ve vykresleném asfaltu. Opravit kontrolu sousedů, na chybějících místech použít DMR a vytvořit regresní test pro oba směry. U K10 uzavírací vrchol váží chybný vzorek dvakrát.

## Reprodukce na Linuxu

V kořeni uvedené revize s Pythonem 3.10+, NumPy, Shapely 2 a g++ spusťte následující příkaz. Skript lokálně sestaví pomocnou projekci a čte data bez spouštění HTML.

```sh
python docs/v081-audit/overit.py /cesta/Strancice_V08.zip
```

Očekávané závěrečné počty jsou 163, 139, 18 a 145. Ověření porovnává archiv s právě dostupným checkoutem. Pro test nového generátoru po změnách je nutné znovu exportovat verzi a přizpůsobit očekávaný formát. Kontrola nevyžaduje soukromé soubory s fotografiemi. Původ, licence, omezení a zkratky jsou v [hlavní zprávě](README.md).
