# Strančice Online V0.8.3

**[Aktuální sjednocená verze s kontrolou nástupišť, průjezdnosti a výkonu](accuracy/README.md)**

## Původní větev 1a80fa4

Offline webová hra pro Chrome a Edge s WebGL 2. Mapa má 2 016 × 2 016 m. Větev `codex/v083-realistic-world-railway` navazuje na V0.8.2 z `d318261`, používá audit `39e68e3` a části projektu CityElefant z `f596a5b`. Kód sestavení je v `2192936`. Hlavní větev, zdrojové větve ostatních autorů a projekt Unreal zůstaly beze změny.

[Postup sestavení](../../Tools/Blender/Playable/v083/README.md) · [92 karet](stav.csv) · [Tratě](koleje.csv) · [Jízdy autem](jizdy.json) · [Protokol](zkousky.txt) · [Výkon](vykon.txt)

## Jak vyzkoušet vlak

1. Otevři Strancice_V083.html, spusť hru a stiskni J. Scénář vrátí soupravu do Strančic. E u otevřených dveří umožní nastoupit i vystoupit. Návrat do stanice probíhá automaticky.
2. Jdi klávesou W do oddílu. C u sedadla přepíná sezení. Na konci vozu u schodiště přejdeš pomocí Q mezi patry. Do dalšího vozu se přechází spodem.
3. G zkrátí pobyt, N přepíná zvuk. F3 ukazuje FPS, čas přípravy snímku, počet polí, část paměti a počet instancí. Vlak zastavuje u stejného nástupiště při návratu od východu i západu. Stanoviště slouží k prohlídce.
4. M otevře mapu. U výtahu stiskni V. Na volné silnici T přistaví auto, WASD ovládá pohyb, mezerník brzdí a E po zastavení umožní vystoupit. V nabídce je celkem 73 míst.

![Pohled na čelo soupravy](po/celo.jpg)

## Co bylo změněno

**Železnice.** Geometrie vychází z 25 prvků railway=rail v projektovém výřezu OSM. Třináct prvků disused není zahrnuto do aktivního svršku. Deset navazujících os měří dohromady 7 145,03 m v půdorysu, včetně paralelních kolejí. Provozní dráha S9 měří 2 231,17 m mezi hranicemi mapy, obrat nastává 44 m od obou konců. Střed každého vozu vychází z jeho dvou opěrných bodů, podvozky mají vlastní polohu. Na hranicích souprava zastaví, změní směr a vrátí se do stanice. Simulace používá jedinou třívozovou jednotku.

Rozchod 1 435 mm se měří mezi vnitřními hranami 70mm hlav kolejnic. Osová vzdálenost je 1 505 mm. Společné tečny vedou výhybky, hlavní profily a polohu vlaku. Hnědé patky a stojiny doplňuje šedé zrno kameniva, šikmá ramena, postranní žlaby a v blízkém detailu 10 879 pražců s nominálním krokem 0,60 m. Na odbočkách se vypouštějí duplicitní pražce. Zjednodušené výhybky mají pevnou polohu. Žlaby jsou vizuální a nepočítají odtok vody.

Kontaktní drát je 5,817 m nad hlavou koleje podle vrcholu zdviženého sběrače modelu. Jeho skutečná poloha, rozteč stožárů, výškový profil a světlosti jsou odhady. V Hrdinů je návrhová hrana kolejnice asi 8 mm nad vozovkou. Při příjezdu se zapínají světla, zvuk a závory. Na východě je pod kolejemi samostatná cesta. Západní silniční most je zachován. Dvě mostovky D1 nad příjezdem ke Kunické jsou pohledový model. Hratelná je dolní silnice, přejezd autem po horních mostovkách zatím chybí.

**CityElefant.** Použita byla geometrie unit471.json převedená v jiné větvi z modelu [Rail Island](https://factory.railisland.com/model/proc-vehicle-cd-471/). Podle popisu dodavatele je model CC0. Původní ZIP s GLB nebyl v této relaci přímo přístupný. Délka tří modulů po 26,4 m je 79,2 m. Nejvyšší bod skříně řídicího vozu je 4,6355 m. Největší šířka přes detaily motorového vozu je 3,09 m. Nátěr, osvětlení, otáčení kol, sedačky, informační prvky, průchody a ovládání dveří vycházejí z převzatých modulů. Nástupní výška 0,55 m, schody, vybavení i rozmístění cestujících jsou zjednodušené. Čas 09:56 je údaj scénáře, provoz nepoužívá živý jízdní řád.

**Silnice a život v obci.** Plynulá interpolace B-spline používá původní 2m uzly terénu, vazbu na most a zvláštní retardér. Vykreslení aproximuje spojitou funkci trojúhelníky. Kolem náměstí se doplnily chybějící obslužné a dlážděné plochy. Na devíti problémových polích se upravilo podloží a u Kunické se zjemnila triangulace. Vedle stávajícího okruhu existuje devět krátkých tras včetně autobusu a dalších šest tras pro chodce, z toho tři na nástupištích. Pohyb se aktivuje podle vzdálenosti. Vozidla sledují osy, vyčkávají před překážkami a reagují na přejezd. Na koncích se po krátké pauze obracejí. Chybí plná simulace předností, zastávek a přestupů. Parkování zůstalo z předchozí verze.

**Architektura a ploty.** U Sokolovny přibylo členění střechy se sníženým bočním pásem. U školy se oddělily plochy fotovoltaiky a okraje jednotlivých střech. U obecního domu byly doplněny svody a detaily střechy. Jde o interpretace půdorysů a ortofota centra, bez přímého ověření fasád. Další místa včetně MŠ, návsi a Dolejšáku vycházejí především z předchozího modelu.

Celkem 2 090 polí v 17 ulicích představuje přibližně 4 307 m uličních hran. Deset typů zahrnuje dřevo, pletivo, kov, beton, gabion, zídky, zeleň, obě orientace lamel a kombinované díly. Kolize a model vycházejí ze stejných položek. Generování vynechává veřejné plochy, průjezdy, objekty, široké mezery u projekcí domů a prostor železnice. Návrh využívá instancing, samostatné sklony a zapuštěnou základnu. Polohy vjezdů jsou pouze odvozené. Skutečná vrata, branky, otevřené předzahrádky, boční a zadní hranice dosud nejsou jednotlivě doložené.

## Důkazy a hranice hodnocení

Archiv s fotografiemi překročil přenosový limit 32 MiB. Nebylo možné prohlédnout 421 fotografií ani 18 kontaktních archů. V této iteraci nebyly analyzovány nové panoramatické snímky Street View. Projektový soubor RÚIAN obsahuje budovy, obec a uliční osy. Přístup k parcelní službě ČÚZK byl blokován při spojení HTTP 403. Všechna nová oplocení jsou odhady, včetně pokračování za viditelnou částí. Geometrická bezkoliznost neprokazuje existenci plotu. Soukromé snímky ani videa nejsou v balíčku.

Mapa obsahuje všech 76 úseků a 16 kontrolních karet. Uvádí 14 místních zásahů, 37 karet s odhadovaným oplocením v okruhu 40 m, 34 převzatých stavů a 7 položek bez jisté polohy. Šest původních neurčených úseků zůstalo bez nové identifikace. Sedmou kartou je samostatně vedená lesní stezka 60. Skóre 1–10 zůstává historickým odhadem V0.8. Galerie má 28 dvojic z totožných kamer ve V0.8.2 a V0.8.3. Poloha pohyblivých objektů závisí na okamžiku vykreslení. Osm dalších snímků s rozhraním je v adresáři provoz.

## Měření a testy

| Změna sklonu v procentních bodech | V0.8.2 | V0.8.3 |
|---|---:|---:|
| Medián | 0,0390 | 0,0329 |
| Průměr | 0,1057 | 0,0572 |
| 95. percentil | 0,4244 | 0,1980 |
| 99. percentil | 0,9137 | 0,3976 |
| Maximum | 6,2470 | 1,6433 |

Porovnání vychází z 30 783 stejných bodů na osách komunikací, krok na obě strany je 0,5 m. Změna sklonu je absolutní hodnota druhé diference výšky dělené krokem, násobená stem. Zvlášť je vedeno [237 doplněných bodů](mimo_vzorek.csv) na náměstí, v Pod Lipami a na obslužných větvích. Jsou průchozí a největší výškový krok zde činí 2,76 cm. Na všech 31 020 bodech vyšlo maximum kroku 12,07 cm. [Tabulka největších odchylek](profily.csv) zahrnuje i servisní trasu, kde se několik konkrétních bodů zhoršilo.

- Řízená simulace použila nezměněný automobil, 22 tras a dohromady 1 862,8 m na každou verzi. Všechny trasy dojel stejný automatický řidič. Na všech klesl kvadratický průměr změn sklonu měřených pod vozidlem. Běhy používají funkce fyziky přímo z HTML a neobsahují dynamický provoz. Středová stopa sama o sobě nezaručuje průjezdnost celé šířky.
- Test generátoru vykreslil do měřicího rozhraní 703 851 ploch povrchů v 1 559 polích. V 477 868 vzorcích asfaltu činil medián odchylky geometrie od interpolace 0,33 mm, 99. percentil 8,70 mm a maximum 38,82 mm. Po úpravě devíti polí klesl počet vzorků s terénem více než 2 mm nad asfaltem z 560 na 0. Kontrola prorůstání vyhodnocuje středy trojúhelníků mimo jádro a západní most. Jemnější lokální přesahy mohou zůstat. Samostatná kontrola nenašla plošný překryv 1 338 půdorysů ani 2 090 nových plotových polí s vrstvami cest 0 až 7. Mezi kontrolovanými ploty a půdorysy také nebyl průnik. Kontrola nepokrývá ručně vložené starší dekorace.
- V 28 596 příčných řezech vyšel nominální rozchod. Druhá kontrola změřila skutečné hrany 4 412 hlav kolejnic v generátoru před uložením do GPU. V 21 251 řezech mimo jádro a zvláštní křížení se kontroloval terén v pěti příčných polohách. Žádný z těchto vzorků nevystoupil výš než 25 cm pod hlavou koleje. Kontrola neměří spáry mezi jednotlivými kameny. Největší podélný sklon obou hlavních kolejí je 11,50 ‰, západní průmyslová vlečka dosahuje 39,27 ‰ a vyžaduje geodetické ověření.
- Ve čtyřech bězích po 465 simulovaných sekundách při 20, 30, 60 a proměnlivém časovém kroku proběhly vždy dva obraty a dvě zastavení ve stanici. Rychlost byla nejvýše 63 km/h, zrychlení 0,78 m/s², brzdění 0,88 m/s². Test ověřil zavření dveří za pohybu, závory v obou směrech a shodu polohy podvozků s vypočtenou drahou. Jde o shodu matematických modelů, skutečnou trať by muselo potvrdit výškové zaměření.
- Chromium s Playwrightem ověřilo chůzi, myš, výběr cíle, přistavení auta, kameru, rozjezd, brzdu, výstup, výtah oběma směry, nástup, sezení, patro, přechod do vozu 471 a odjezd. Během výtahu bylo kreslení vzorkováno. V dalším běhu se čas mezi snímky posouval po 25 ms přímo přes řadič vlaku. Ověřen návrat a výstup, pořízeny záběry zavřených závor. Jde o automatizované ovládání hry, bez ručního hraní. Záběry z interiéru a vstupní test vznikly během vývoje před posledními lokálními úpravami terénu. Soubor pro distribuci byl zvlášť spuštěn bez zásahu do HTML.
- V závěrečném měření na softwarovém SwiftShaderu zaznamenal profil Ultra Low u nástupiště přibližně 1,13 FPS. Okno 15 intervalů je krátké a sdílený procesor současně zpracovával další kontroly. Intel HD 4600 nebyla k dispozici. Cíl 60 FPS zůstává neověřený.

![Závory při průjezdu S9](provoz/zavory.jpg)

## Priorita dalších úprav

1. Doložit provozní výšky troleje, hrany nástupišť, přesnou trasu vlečky a výhybky. Prověřit výstrahu u vozidla, které už stojí uvnitř přejezdu. Doplnit aktivní přestavování výhybek.
2. Dořešit samostatnou jízdní vrstvu D1. Zkontrolovat především servisní napojení u X 264,63 a Z 1833,95, kde přetrvává největší měřená změna sklonu. V centru zkontrolovat překryvy původní dlažby.
3. Podložit vjezdy a typy plotů jednotlivými zdroji, doplnit branky a opravit prokazatelně otevřené parcely. Následně ověřit členění MŠ, průmyslových hal a souvislých front obytných ulic.
4. Změřit skutečný výkon na Intel HD 4600, zejména ve stanici a při jízdě uvnitř vlaku. Oddělit vykreslování interiéru a vzdálených částí soupravy podle viditelnosti.

## Původ dat

© ČÚZK a Zeměměřický úřad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © přispěvatelé [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Dřívější reference centra Palickapa, Wikimedia Commons, CC BY 4.0. Zpracování zahrnuje změnu souřadnic, generalizaci, odvozené profily a stylizaci.

SHA-256 herního HTML `fa220a00fee1406b77243ef2193dfb2ab60116be799219e67a27eab26bbddf3d`.
