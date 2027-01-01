# Zpráva o testování

## Hráč a vozidla

Praktické jízdy a regresní zkoušky jsou zaznamenány v [protokolu Hráč a vozidla](docs/experience/TESTS.md). Ověření V0.9.5 používá jeho kód nad náhradními podklady a zdokumentovanými modely střech.

## Život v obci · hratelnost

Chromium prošlo jízdou autem k prodejně, nákupem, konzumací, placeným úklidem a opakovaným načtením. Opakovaná zkouška dokončila 19 cyklů v obou interiérech. Prošly také grafické profily, automatické ukládání a migrace V094. [Protokoly](docs/gameplay/TESTS.md)

## V0.9.4 · performance a stabilita

Ověřeno pět profilů, fullscreen, velikost okna, šest načtení uložené hry, Pointer Lock a záložní ovládání, 22 tras auta a S9. Opakované načítání sektorů prošlo 31 cykly a 217 kontrolami WebGL v Chromiu se SwiftShader. [Metodika a benchmark](docs/performance/README.md)

## V0.9.4 · webová hra

V Chromiu prošlo 79 voleb, nákupy, konzumace, zavřený obchod, kontrola prostředků, uložení a načtení, starý formát a rozjezd S9. Logika prodeje prošla 20 160 minutovými případy. Stejná geografie a kolizní mřížka jako V093. [Podklady a omezení](docs/v094/README.md)

## V0.9.3 · webová hra

Prošlo 441 sektorů, 196 362 porovnání výšek, 22 tras auta, 77 míst, čtyři výtahy, šest dveří S9, oba obraty a pět profilů v Chromiu. Zůstává 27 upozornění na původních pěších osách. Srovnání zahrnuje 20 dvojic herních snímků ze tří verzí. [Podklady a omezení](docs/v093/README.md)

## V0.9.2 · webová hra

Prošly výtahy, 77 stanovišť, 29 střech proti RÚIAN, 22 tras a kontrola 441 sektorů. Doporučené pěší obchůzky jsou vedené odděleně od zdrojových os. [Podklady a omezení](docs/v092/README.md)

## V0.9.1 · webová hra

Prošlo 22 tras, jízda S9 oběma směry, šest dveří, pět profilů a geometrický audit 441 sektorů. Na původních pěších osách zůstává 29 upozornění. [Podklady a omezení](docs/v091/README.md)

## V0.8.6 · povrchy a průchodnost

Celomapová kontrola rozlišuje přesnost polygonů, shodu výšky s rendererem, výškové vrstvy a pozorování z párových záběrů. Zkoušky vozidel, vlaků a výtahů jsou v [protokolu V0.8.6](docs/v086/testy.md). Snímky a automatizace prohlížeče používají softwarový SwiftShader. Výkon na fyzických grafických kartách zůstává k ověření.

## V0.8.5 · model a hratelnost

Automat prověřil 441 sektorů. Prošlo 22 zkušebních jízd autem, čtyři simulace vlakového jízdního řádu, šest dveří v praktickém průchodu a obě směrové jízdy s výstupem po návratu. V testovaném 3D obrysu skříní po opravách 0 zásahů v obou LOD. [Zkoušky a limity](docs/v085/testy.md).

## V0.8.4 · vizuální modernizace

Kontrolní součty původních dat, srovnání 22 jízd autem a 4 časových režimů vlaku, zkouška ovládání v Chromium a průběh opravy historie RGB jsou v [protokolu](docs/v084/testy.md). Snímky pro porovnání pocházejí z vykreslování hry. Sondy Three.js a Babylon.js mají samostatnou složku. Výkon herní grafické karty se z těchto zkoušek nedá vyvodit.

## V0.8.3 · společná webová sestava

Chrome s vypnutou sítí na Intel HD 4600. Ověřen nástup i výstup všemi šesti dveřmi, schody, sedadlo, přechod mezi vozy, výstraha a dva návraty do stanice. Test ride.cjs zrychluje časový průběh jízdy pomocí násobných kroků. Kontrola průjezdného obdélníku 4,46 × 2,08 m v audit.cjs našla v pásu dále než 4 m od hranice 16 nevyhovujících vzorků ve V082 a nulu po úpravě. Samostatně zůstává 126 okrajových vzorků. Výsledek platí pro statické kolize podél os bez ostatních vozidel.
[Výsledky sjednocené sestavy](docs/v083/accuracy/README.md) zahrnují 22 tras ve fyzice hry a řízenou jízdu přes přejezd po nepovedeném rozjezdu. Low v šesti scénách dosáhlo průměrně 38,4 FPS při rozlišení 752 × 423. Zkouška všech čtyř výtahů a dvojího načtení 73 výchozích míst trvala 122 s.

## V0.8.3 · web

22 simulovaných jízd auta, 31 020 bodů os, 28 596 řezů tratě, čtyři běhy vlakového řadiče a prohlížečové testy WebGL. Kontroly středů trojúhelníků mimo jádro nezachytí každou vizuální kolizi. Měření na SwiftShaderu neověřuje Intel HD 4600. [Výsledky, původ a omezení](docs/v083/README.md)

## V0.8.2 · web

[Protokol a vymezení testů](docs/v082/README.md) · [Jízdy obou verzí](docs/v082/jizdy.json) · [Zbylé nerovnosti](docs/v082/profily.csv)

- Fyzika vozidla dokončila 22 z 22 tras. V části Revoluční předchozí verzi zastavila kolize. Na 30 783 společných vzorcích os je nula neprůchozích bodů a nula půlmetrových úseků s výškovým rozdílem přes 18 cm. Maximum rozdílu sklonu se zmenšilo, průměr i medián se mírně zvýšily.
- Kontrola indexů a prostorových mezí obou LOD, 3 522 dílčích kroků na schodištích a lávce, osm jízd výtahů a 726 vzorků chodníků prošlo. Plošné testy dekódovaných povrchů proti 1 338 obrysům a 3 141 generovaným kolizím oplocení vyšly bez průniku.
- Chromium s WebGL 2 běželo offline přes odpověď z lokální paměti. Chůze, myš, mapa, volba cíle, nástup a výstup, změna kamery a brzda byly prověřeny. První zkouška výtahu překročila časový limit softwarového WebGL. Následně prošla zkouška s omezeným vykreslováním i závěrečný běh nezměněného HTML bez omezení snímků. Kabina dokončila jízdu nahoru přes klávesu V i dolů přes tlačítko. Bez chyb JS a WebGL. Výkon na uživatelově zařízení zůstává neověřený.
- Offline mapa a porovnávací galerie prošly zkouškou filtru, přepínačů, výběru záběrů a posuvníku včetně mobilní šířky 390 px. K dispozici je 28 dvojic záběrů s pevnou kamerou.

## Samostatná větev auditu V0.8

[Technická kontrola V0.8](docs/v081-audit/technika.md) porovnala herní HTML s moduly větve, 1 338 obrysy a 3 927 segmenty. Zpracováno 1 296 730 trojúhelníků jemné sítě a 19 651 vzorků os. Reprodukční skript otestován na původním ZIPu. V Chromiu zkontrolovány doplňkové pohledy WebGL a samostatný atlas v šířkách 1 400 a 390 px včetně filtru, hledání, galerie a srovnání. Bez ověření soukromých snímků, aktuálních panoramat, nového sestavení hry nebo Unreal Enginu.

## V0.8.1 · web

V režimu Low na Intel HD Graphics 4600 v Chromu s ANGLE, okno 1366 × 768, interní obraz 752 × 423, bez automatického přepínání. Každý pohled po zahřátí 120 intervalů animace s otáčením kamerou. S9 měřeno před konečnou korekcí pružných přechodů. Stabilních 60 FPS nedosaženo.

| FPS | V0.8 | V0.8.1 mapa | V0.8.1 S9 |
|---|---:|---:|---:|
| Náměstí |31,7|27,8|27,9|
| Nástupiště |34,3|29,3|25,7|
| MŠ |49,3|50,4|49,9|
| Přejezd |50,4|53,3|52,2|
| K Pískovně |58,1|49,0|50,2|
| Průmyslová |58,1|52,9|54,8|

- Test mapy před integrací vlaku zahrnul 3 522 kroků, čtyři schodiště, osm jízd výtahy, kontrolu myši, hladin detailu, rozsahu mapy a 62 herních kamer. Ve verzi S9 prošla chůze, pohyb NPC a auta, výběr cíle na mapě i výtah nahoru a dolů.
- 20 automaticky řízených úseků na 18 ulicích, celkem 1 755 m. Všechny dojety v obou verzích. Průměr dvaceti RMS změn sklonu po přibližně 0,5 m klesl z 0,3607 na 0,0804 procentního bodu. V Chromu navíc 12 krátkých jízd se zastavením a výstupem. Zbývají nerovnosti mimo osy, například maximální příčný sklon v testu Březové byl 5,82 %.
- S9 v Chromu absolvovala nástup a výstup, sezení, obě patra, chůzi všemi třemi vozy, zamítnutí výstupu v pohybu, obrat, návrat, výstup a samostatný průjezd kolem pozorovatele u závor. Kontrola JavaScriptu a WebGL bez chyb. Zapnutí a ztlumení zvukového systému ověřeno programově, bez poslechového srovnání.
- Simulace 20, 30, 60 a proměnlivého počtu kroků za sekundu. 40 propojených hran, 455,59 m od zastavení k obratu, nulová mezera v předávacím bodě kamery, návrat na výchozí polohu. Test kontroluje také dveře a spuštěné závory. Neověřuje geodetickou přesnost kolejí.

Příkazy jsou v [návodu V0.8.1](Tools/Blender/Playable/v081/README.md).

## V0.8 · web · 29. 12. 2026

Výsledky patří k místnímu sestavení Strancice_V08.html. Spuštěno bez sítě přes file v Chromu. Větví je codex/v08-real-world-overhaul. Spouštěcí postup je v Tools/Blender/Playable/v08/README.md.

### Funkčnost

- Výpočet navigace prošel 3 522 dílčích kroků přes lávku, čtyři schodiště oběma směry a jejich výstupy. Ověřeno osm jízd výtahů včetně zavřených dveří za pohybu, podlaží a výstupu. Jsou to zkoušky navigace a stavu kabiny, nikoli fyzické zaměření šachet.
- V Chromu prošla jízda prvním výtahem nahoru klávesou V a dolů tlačítkem. Ověřeno nastoupení a jízda autem, pohyb NPC aut i chodců, chůze mimo původní centrum, přesun k MŠ a výběr Průmyslové na mapě kliknutím. Nulová chyba WebGL a bez zachycené chyby JavaScriptu v závěrečném scénáři. Poloha byla ověřena na celé mapě, poloha středu minimapy používá stejné lokální metry. Každý pixel minimapy se nekontroloval.
- Ověřen zámek ukazatele, otočení vlevo a vpravo, pohled vzhůru, uvolnění přes Esc, uložení citlivosti, rozhlížení při jízdě a návrat kamery. Test používá skutečný zámek a simulované posuny myši.
- Ověřena výška terénu po 8 m na 63 504 bodech, hranice, kolize půdorysu MŠ, 16 přidaných vnějších a místních výchozích bodů a rozsahy indexů i ořezových těles obou úrovní detailu centra. Součet nekomprimovaných bloků centra pro obě úrovně klesl z 66 700 770 na 40 304 734 B. Jde o součet dat modelů, nikoli spotřebu celé aplikace.
- V sérii kontrol načteno 42 pohledů V0.8, po posledním zásahu znovu pořízeno 11 z nich. Dále 3 snímky z funkčního testu. Pro 16 pohledů existuje skutečný snímek staršího modelu ve stejné kameře. U čtyř doplněných míst v centru se ve staré verzi rozšířil seznam kamer. Mimo původní hranici chybí protějšek. Pohledy se srovnávají podle lokality, skutečné fotografie nemají zaměřenou pozici kamery.

### Výkon

Intel HD Graphics 4600, ANGLE D3D11, Chrome bez viditelného okna, profil Low, automatická změna vypnutá. Hodnotou je průměrná frekvence 120 intervalů requestAnimationFrame při změnách pohledu po načtení scény. Zátěž počítače a velikost okna ovlivňují výsledky. Údaj není měřením dlouhé jízdy ani garantovaným FPS.

V okně 1 366 × 768 se scéna V0.8 vykreslovala do 752 × 423. Průměrná frekvence a 95. percentil délky snímku v posledním běhu byly následující.

|Pohled|Snímky/s|P95 v ms|
|---|---:|---:|
|Náměstí|27,8|50,1|
|Nástupiště 1|34,5|33,4|
|MŠ|46,8|33,4|
|Přejezd|44,2|33,4|
|K Pískovně|50,7|33,4|

V samostatném srovnání v menším okně i scéně 752 × 423 (proměnná MATCH=1) vyšla V0.7.7.1 na náměstí 39,8 a na nástupišti 44,7 snímku/s. V0.8 dosáhla 43,4 a 48,7 snímku/s. Starší verze hlásila při přepnutí místa chybu WebGL 1282, V0.8 v tomto testu žádnou. Rozdíl z jediného krátkého běhu nedokládá trvalé zrychlení. Stabilních 60 FPS není ověřeno.

### Zbývající rizika

Není prověřen každý metr chodníků, všechny kolize s mobiliářem, spoje obou terénních mřížek, všechna křížení ani dlouhodobá jízda a úniky paměti. Doprava NPC zůstává na původním okruhu. Závory jsou statické. Voda kopíruje podklad. Některé chodníky, stromy, ploty, výlohy a šířky jsou vizuální odhady. Chybí měřené GPS trasy. Herní mapa vychází z projektových geodat. Změny nebyly testovány v Unreal Enginu.

## V0.7.6 · 26. 12. 2026

[Postup, provedené testy a omezení V0.7.6](Geo/Photo/README.md) zahrnují zpětný import 28 souborů, testy výškové vrstvy, kontrolu průchodu, starší scény a Chromium. Výsledky platí pro Blender a webovou procházku. Kontrola v Unreal Enginu zbývá.

## Paralelní vývoj · webová procházka

Plná procházka byla znovu sestavena v Blenderu 4.3.2. Prošly kontroly webové geometrie a překážek, přenositelné testy s GIS a automatizace Chromium v desktopovém i mobilním rozměru. Podrobné výsledky, omezení UE a reprodukci uvádí [předání paralelního vývoje](docs/PARALLEL_DEVELOPMENT_STATUS.md).

## V0.7.5 · 18. 12. 2026

| Kontrola | Výsledek |
|---|---|
| Opětovné sestavení centra | Po rozdělení společného kódu vznikla shodná evidence geometrie, rostlin a původních objektů. |
| Přenosná scéna | Uložena a znovu otevřena v Blenderu 4.3.2. Celkem 11 530 objektů, 40 vložených obrazových zdrojů, sedm chybějících normálových map má neutrální náhradu. |
| [Kontrola původních objektů](Geo/School/check.json) | Po dočasném zpřístupnění 84 skrytých originálů shodný otisk 2 984 sledovaných objektů včetně transformací, souřadnic vrcholů a indexů. |
| [Škola](Geo/School/plan.json) | Tři díly půdorysu 2 172,8 m², bez změny sjednoceného obrysu v toleranci 0,00001 m². Všech 133 nových rostlin sedí na modelu terénu s odchylkou nejvýše 0,015 mm. |
| Pěší cesta | 146 vzorků středem přístupové cesty. Povrch dlažby 24,75 až 34,13 mm nad spodním modelem. Po posunu kamery mimo živý plot je pohled volný. |
| [Materiály a geometrie](Geo/School/interchange.json) | 16 FBX a 16 GLB prošlo nezávislým importem. Ověřen SHA-256, počty trojúhelníků, názvy materiálů, UV vrstva a meze. Největší rozdíl mezí 0,0038 mm. Jedna kopie geometrie obou oblastí má 251 102 trojúhelníků. |
| [Kontrola před importem](Tools/Unreal/test_landmark_review.py) | 9 testů prošlo. Obě úrovně vegetace mají 12 modelů, 18 skupin a 404 instancí. Záporné případy zahrnují poškozený obsah, chybnou kotvu, kolize, chybějící formát i nesprávnou cílovou úroveň. |
| [Srovnávací galerie](Geo/School/renders.json) | Osm dvojic centra a šest školy, 1280 × 720, 32 vzorků Cycles. Shodná metadata uvnitř dvojic, rozdílné obrazy. Všech 28 snímků se načetlo bez sítě. |
| [Pohyb po mapě](Geo/School/walk_check.json) | V rozbalených datech HTML má všech deset výchozích bodů společnou oblast dostupnou chůzí po mřížce. Volných 2 361 vzorků ve třech liniích přes branku, pět zablokovaných míst na přilehlém plotě a volných 151 vzorků na ose mostku. Ověřených 40 metrů přímo od školního pohledu. |
| [Úsporný režim](Geo/School/README.md) | Na náměstí při okně 1120 × 660 se plocha obrazu změnila na 840 × 495 a stínová mapa z 2048 × 2048 na 1024 × 1024. Hlavní vykreslovací průchod zpracoval 252 563 místo 296 530 trojúhelníků včetně pozadí. Počty neudávají snímkovou frekvenci. |
| [WebGL a dotyk](Tools/Blender/Walk/test_walk.cjs) | V headless Chromium prošly prohlídka i galerie na šířkách 1120 a 375 bodů. Ověřeno deset stanovišť, ovládání klávesnicí, tažení, nadhled, dotyková páčka, změna výšky dvěma prsty a návrat. Dále přepnutí úsporného režimu tam i zpět na obou šířkách a na počítači průchod brankou klávesami Shift a W měřený z pozice kamery předané grafickému programu. |

Hodnoty v milimetrech měří vnitřní shodu souborů a modelu. Nevypovídají o přesnosti skutečných staveb. Testy proběhly v Blenderu, Pythonu a Chromium se softwarovým vykreslováním. Chybí fyzický telefon, test na slabém počítači, výkon ve hře, herní kolize plotů a schodišť v UE, jízda u nádraží a školy, kompilace UE 5.9.0 a Win64 sestavení. Nebyl spuštěn celý řetězec z nového prázdného klonu. Sestavení navázalo na existující scénu V0.7.5.

## V0.7.5 · výsledky k 14. 12. 2026

Základem kontroly je V0.7 se stejnou sadou podkladů. Číselné výsledky platí pro geometrii z Blenderu 4.3.2 na Linuxu. [Reprodukce a rozsah](DIGITAL_TWIN_HANDOFF.md)

| Měření na otevřených scénách | V0.7 | V0.7.5 |
|---|---:|---:|
| Terén zasahující nad hladinu nebo blíže než 5 mm pod ni, osm ploch, 36 063 vzorků | 2 671 | 0 |
| Z toho Pivovarský rybník, 8 935 vzorků | 498 | 0 |
| Chybějící viditelný asfalt v okolí mostku, pět podélných profilů po 173 vzorcích | 346 | 0 |
| Chybějící povrch na 432 kontrolních bodech osy úseku Pivovarské | 7 | 0 |

[Kontrola povrchů](Geo/DigitalTwin/scene_check.json) používá svislé paprsky proti trojúhelníkům v obou souborech. Maximální rozdíl sousedních výšek v měřených profilech mostku je po úpravě 7,13 mm. Výsledek platí pro uvedené vzorky. Neprokazuje bezpečnou průjezdnost ani souvislou kolizi. Otisk polohy, souřadnic vrcholů a indexů 2 931 chráněných sítí budov a komunikací se nezměnil. V [sestavení](Geo/DigitalTwin/build.json) jsou zvlášť zaznamenané změny osmi dlaždic terénu, 88 odstraněných ploch značení a změny materiálů.

| Další kontrola | Výsledek |
|---|---|
| [Editovatelná vrstva a exporty](Geo/DigitalTwin/roundtrip.json) | Po složení a kontrole SHA-256 se otevřelo 1 090 objektů. Po prvním pokusu s neshodami počtu trojúhelníků se upravila triangulace a odstraňování duplicit. Všech 54 FBX a 12 GLB pak prošlo načtením, kontrolou UV, přítomnosti materiálů, počtu sítí a trojúhelníků. Největší odchylka mezí 0,0305 mm. |
| [Kontrolní kamery](Geo/DigitalTwin/renders.json) | 17 párů 1 152 × 648 px s totožnými záznamy nastavení v páru. Devět párů po 36 vzorcích a osm po 24. Cycles bez odšumění. Sedm starších normálových map má v obou verzích neutrální náhradu. Rozdíl pixelů sám o sobě nedokazuje zlepšení. |
| Opakované sestavení | V oddělené pracovní kopii se po přidání povinného souboru DATA_SOURCES.md složily tři rozdělené zdroje, obě verze mapy a přenosná scéna. Všech šest JSON reportů ve složce Geo/DigitalTwin, přehled ulic a HTML galerie se shodují po bajtech. |
| Přenosná scéna a prohlížeč | Po uložení se scéna znovu otevřela s 10 946 objekty, 40 zabalenými texturami a aktivní kamerou u rybníka. Skript galerie prošel kontrolou přepínání 17 pohledů a 34 vložených JPEG v simulovaném rozhraní Node.js. Vizuální chování na různých zařízeních zůstává neověřené. |
| [Plán editorového importu](Tools/Tests/test_digital_twin_preview.py) | Tři testy prošly mimo editor. Dvě úrovně porostu, stejné souřadnice, úhly a měřítka 1 014 instancí, 85 dávek a 30 statických skupin. Ověřeno odmítnutí poškozených vstupů a volání pro vypnutí kolizí na náhradním rozhraní. |
| Odhad složitosti zeleně | LOD0 má před vyřazením vzdálených a neviditelných instancí celkem 13 896 752 trojúhelníků. LOD1 má 2 817 290. Údaj nezahrnuje okolní mapu a neměří FPS. |
| Simulace a obsah | Dvě nativní sady pravidel C++ s UBSan, 15 scénářů bez chyb. Prošly dvě cílené kontroly míst, startů a školních cílů. Kompletní sadu obsahu blokovala dostupnost velkého staršího modelu poškození. |
| Trasy | Prošlo sestavení kontrolního okruhu 493,65 m, tři testy tras živého světa, dva testy silniční sítě a kontrola uložené návaznosti autobusu a železniční trasy. |

**Otevřené kontroly v Unreal Engine 5.9.0** zahrnují import FBX do skutečného editoru, shodu materiálových slotů, výšky a kolize u školy a mostku, viditelnost vodních ploch, průjezd vozidel, opakovaný import, HLOD, oba grafické profily a sestavení Win64. Herní smyčka, interiéry a uložené pozice nebyly ověřeny v běžící hře.

## V0.6.1 · Integrační audit

Větev začala na vzdáleném `138586c` z původního `e64706d` se zdroji Worku `60db676`. Porovnání potvrdilo shodu převzatých podkladů se zdrojovou větví Worku. Integrace používá stávající dopravní simulátor Codexu. Cloud je Linux x86_64 s 5 vCPU, 33 GiB RAM a 59 GiB volného disku. K dispozici byl Blender 4.3.2, Python, GNU C++ a přenosný PowerShell. Unreal Engine 5.9.0, dostupné GPU a Windows toolchain chybějí.

| Provedená kontrola | Výsledek |
|---|---|
| Katalog Worku | 284 existujících odkazů. Všech 27 WAV má očekávaný otisk, PCM16 a 48 kHz. Sedm je označeno jako smyčka. |
| Auta a kolizní podklady | Čerstvý Blender reimport všech 18 připravených LOD šesti vozů. V každém zachováno 13 kostí, 12 unikátních morphů, neutrální geometrie a odezva na váhy 0,35, 0,70 a 1,00. Připraveny dvě konvexní obálky pro každý vůz. Osa kostí v připravených FBX odpovídá původní orientaci pro Chaos. |
| Postavy a animace | Znovu načteno 33 LOD postav a devět animací ze souborů připravených pro import. Ověřena shodná klidová kostra a 23 kostí, měřítka, zdrojová výška chodidel a délky klipů. Dosednutí bot při pohybu, ruce u rekvizit a poloha pánve při nastupování vyžadují UE. |
| Budovy a doprava | Šest kotev fasád přesně odpovídá stávajícím RÚIAN identitám. Připraveno deset fasádních modulů. Blender ověřil pivoty obou jízdních kol a povrch na obou pozicích u stojanu, pivoty dveří a geometrii podlah pro nástup do Pomezí a Vltavy i sestavení tří vozů. |
| Regrese V0.6 a V0.5 | Patnáct referenčních scénářů, tři testy obsahu života, tři testy GIS a samostatné C++ testy životních pravidel a dopravní simulace pod UBSan prošly. |
| Skripty | Změněný Python se přeložil a oba Windows skripty prošly PowerShell parserem. Samostatný C# test pravidel modulu s náhradami UBT typů zkontroloval 28 stagingových cest. |

### Kontroly pro první skutečné sestavení

1. Zkompiluj editorový a herní cíl přes `-CompileOnly`. Projdi lehké centrum, ověř chůzi, nastupování, jízdu Lípy a kontrolu profilu Ultra Low.
2. Připrav plnou mapu s `-PrepareOnly -RunAutomation`. Vyhodnoť editorový test `Strancice.Editor.CompleteIntegration` a chyby importu. V PIE zkontroluj všech šest vozů, vizuální a fyzické poškození při přepnutí LOD, dveře, výhled řidiče, kolize a odstup vozidla od okolí. Po přepnutí a načtení jednoho vozu se nesmí změnit stav jiného.
3. Projdi všechny tři životní scénáře. U studenta ověř pokoj, dveře, školu, BALA, návrat, telefon a opakované načtení. U dospělého zkontroluj byt a směnu. U Free Life ověř oba starty. Zkontroluj také dosednutí fasád, pohyb chodců, nové zvuky a oba typy kol.
4. U nádraží ověř prohlídku Pomezí a všech tří vozů Vltavy, dveře, podlahy a návrat ven. Zvuky odjezdu autobusu a průjezdu vlaku jsou v bance pro budoucí spoje.
5. Zabal a spusť Win64 po rozbalení mimo pracovní kopii. Změř FPS a využití RAM a VRAM na všech pěti profilech na stejné trase.

Editorové testy, ověření skutečných kolizí a hratelnosti, Win64 EXE a měření výkonu v této relaci neproběhly. [Postup sestavení](BUILD_WINDOWS.md) · [Herní průchod](LIFE_SIMULATION.md)

## 13. prosince 2026 · Integrace života V0.6

Kontrola proběhla v Linux cloudu s 5 vCPU Intel Xeon Platinum 8573C, 33 GiB RAM a 59 GiB volného prostoru. Instanci chybělo dostupné GPU, UE 5.9.0, editor, Unreal Build Tool, Visual Studio, MSVC a Windows SDK. Uživatelský počítač v relaci nebyl přístupný. K dispozici byly Blender 4.3.2, Python 3.12.14 a 3.13.5, Git 2.56.1, Git LFS 3.6.1 a PowerShell 7 z dřívějšího pracovního adresáře.

| Provedená kontrola | Výsledek |
|---|---|
| Sloučení | Výchozí `dccd8c7` a dodávka `9762a54` jsou předky pracovní větve. Vzdálené větve Claude, Work a V0.5 byly zkontrolovány. Push mířil pouze do `codex/v06-life-simulation`. |
| `Tools/LifeSim/run_scenarios.py` | 15 scénářů, 0 chyb. Jednodenní referenční průchod ukončil školu, nákup v BALA a návrat domů s 296 Kč. Prošly návrat po půlnoci, opakovaný náraz na nulové zdraví dílu a jízda bez pokuty při chybějící detekci. Scénář veřejné dopravy zkouší konfiguraci a cenu jízdenky v Pythonu. |
| Blender a `test_life_content.py` | Dva exporty vytvořily stejný soubor `assets.json`. Druhý export a tři nezávislé vstupní kontroly prošly pro sedm místností, osm dveří, 33 modulů a 63 umístění výbavy náměstí. Kontroly pokryly 67 míst, přepočet 118 kotev, pět startů a názvy 12 morphů ve zdroji. |
| `LifeRules` a `LivingSimulation` | Oba samostatné C++ testy prošly s `-Wall -Wextra -Werror -pedantic` a UBSan. Pokryly čas, otevírací dobu, nárazy, ceny oprav, přechody počasí, pěší síť, reakce dopravy a shodný přehratelný průběh. |
| GIS dopravy | Ověřeno 493,65 m okruhu, osm pruhů, 340 pěších uzlů, pět propojených přechodů a jeden parkovací příjezd. Prošly všechny tři testy `test_living_world_routes.py`. |
| Skripty | Prošel Python překlad změněných skriptů a PowerShell parser obou Windows skriptů. Pravidla modulu byla samostatně zkompilována v C# s náhradami typů UBT a vyhodnotila 28 závislostí pro staging. |

Zbývá kompilace obou cílů v UE 5.9.0, import, editorové automatizační testy, ověření hry po zabalení, kolize a grafika v praxi, uložení a následné načtení, kontrola morphů a měření výkonu. Win64 EXE nevzniklo. [Průchod V0.6](LIFE_SIMULATION.md) · [Příkazy sestavení](BUILD_WINDOWS.md)

## V0.4 · Integrační větev

Kontrola proběhla na Debianu 13 x86-64 s Blenderem 4.3.2, Pythonem 3.12.14 a 3.13.5, GDAL a PowerShellem 7.5.4. UE 5.7, Unreal Editor, UBT, UAT, MSVC, Windows SDK ani grafické zařízení `/dev/dri` v instanci nebyly dostupné.

| Provedená kontrola | Výsledek |
|---|---|
| Původ zdrojů | `8857fcdde646d1e857df37bab84dd3d6cdd74ac2` obsahuje základ `9dbf688` z `codex/first-playable`. Zdrojové binární soubory dodávky byly načtené jako skutečná data. |
| Souborové modely | Blender otevřel všech **37** ověřovaných FBX Worku včetně exteriérů, příloh, obou dvojic stromových LOD a Lípy 1.6. Sedm obvodů se vešlo do tolerance 2 mm vůči půdorysům datové dodávky. Ověřeno pojmenování pěti kostí, osy, dosedy a izolovaná rotace předního levého kola v Blenderu. |
| Zachované pláště | Filtrace odstranila jen sedm RÚIAN ID. Blender znovu načetl 164 zbývajících plášťů v 16 FBX, GLB a zdrojové Blender scéně. Největší rozdíl obálky ve FBX byl 0,0168 cm. |
| Souřadnice | Všech sedm kotev a osm poloh stromů prošlo přepočtem v toleranci 0,2 cm. Jeden strom je mapovaný bod kmene, sedm poloh vychází z korun. Přepočet ověřuje soubory a transformaci souřadnic. |
| Mobiliář | Prošly čtyři polohy mimo půdorysy budov a jízdní povrch v plošné kontrole. Jeden bod lavičky pochází z OSM, tři referenční polohy a natočení jsou odhady. |
| Zvuk a materiály | 11 PBR PNG kanálů, listový RGBA atlas a 9 WAV PCM24/48 kHz prošly kontrolou. Příprava dočasných PCM16 zachovala vzorkovací frekvenci, počty kanálů a délky. Stereo smyčka má 16 s a rozdíl krajních vzorků PCM16 je nejvýše dva kódy. |
| Příprava a opakovatelnost | PowerShell a Python prošly syntaktickou kontrolou. Dvě čisté přípravy poskytly shodný soubor `visual_import.json`, filtrovaný seznam plášťů a všech devět WAV mezisouborů. Linuxová kontrola PowerShellu skončila očekávanou chybou požadovaného prostředí. |

### Napojení staveb na terén

Z hodnot `anchor_ue_cm` byl odečten bilineárně interpolovaný terén R16 přímo v XY pivotu. Rozdíl kladný směrem nahoru. Pomocný údaj minima srovnává dolní mez modelu s terénem v pivotu, takže neměří spáru po celé fasádě.

| Budova | Pivot nad R16 v cm | Dolní mez modelu vůči R16 v pivotu v cm |
|---|---:|---:|
| Sokolovna | −85,9 | −277,9 |
| ZŠ Emila Kolbena | +32,1 | −287,9 |
| Obecní dům | +27,4 | −152,6 |
| Náměstí, východní blok | +5,2 | −174,8 |
| Náměstí, jižní blok | +95,9 | −84,1 |
| Náměstí, severní blok | −35,9 | −215,9 |
| Nádraží | +26,2 | −45,8 |

Kontrola prahů, přístřešků, schodů, výškových skoků a částečně zahloubených stěn se provádí v UE z pohledu hráče. Ukotvení se automaticky neposouvá.

### Kontroly V0.4 čekající na Unreal a Windows

| Kontrola | Stav |
|---|---|
| C++ kompilace, dávkový import, opakovaný import bez duplicit a vizuální zarovnání budov a komunikací | Neprovedeno. Skript spouští kontrolu mapy a kontrolu assetů. |
| Vizuální ověření Nanite, Lumen, VSM, denní expozice, PBR, střídání stromových LOD a větru | Neprovedeno. Vyzkoušet všechny čtyři profily ze stejné kamery. |
| Průchod z náměstí k nádraží, přepínání kamer, kolize a soulad starých kolizí s novými fasádami | Neprovedeno. Ověřit zejména arkády, vstupy, sokolovnu a schodiště. |
| Lípa 1.6, nastupování, zkušební jízda, brzdy, zatáčení, otáčení kol, odpružení a vystoupení | Neprovedeno. Kontrola kostí v Blenderu je uvedená výše. |
| Poslech stereo smyčky, změna povrchu při chůzi a prostorové podání mono kroků | Neprovedeno. Při poslechu porovnat zpevněný povrch s terénem. Štěrkové kroky jsou dočasnou náhradou pro ostatní povrchy. |
| FPS a frametime, skutečné herní screenshoty a hratelnost Windows EXE | Neprovedeno. Distribuční balík zatím nevznikl. |

V běžící hře pro srovnání použij `stat fps` a `stat unit`, zaznamenej profil grafiky, rozlišení, CPU/GPU a stejný pohyb hráče od náměstí k nádraží. Pořiď herní snímky náměstí, sokolovny, přístupu k nádraží a auta ve třetí osobě. [Postup sestavení a spuštění](BUILD_WINDOWS.md)

## Archiv výsledků V0.3 a podkladů Worku

11. prosince 2026 · větev `codex/first-playable`. Testovací prostředí Debian 13 Linux x86_64, Python 3.13.5, GDAL 3.10.3, Blender 4.3.2, GNU g++ 14.2.0. Instance měla 7,5 GiB volného disku a 9,7 GiB RAM. K dispozici chyběly UE 5.7, UnrealEditor, UnrealEditor-Cmd, Unreal Build Tool, Automation Tool, Visual Studio, Windows SDK a grafické zařízení `/dev/dri`.

## Provedené kontroly dat

| Kontrola | Výsledek |
|---|---|
| Geografický snapshot | Prošlo `/usr/bin/python3 Tools/GIS/verify.py`. Oba rastry a jejich pozice odpovídají manifestu. |
| Široký terén | 1009 × 1009, 2 m krok, 381,077–470,481 m Bpv, EPSG:25833. |
| Terén centra | 505 × 505, krok 0,99206349 m, 407,633–450,220 m Bpv. Zdroj byl převzorkován z 2 m kroku. |
| Kódování pro Unreal | 16bitový odstínový PNG a little-endian R16 mají stejné vzorky. Největší numerická chyba převodu výšky je 0,977 mm. |
| GeoPackage a polohopis | Dvě databáze prošly SQLite integrity check a kontrolou platné neprázdné geometrie. Tři cílové ulice, koleje a nádražní bod jsou přítomny. |
| Stavební objekty a síť | Podklady obsahují 959 stavebních objektů v širším výřezu a 195 zasahujících do detailu. OSM obsahuje 57 silničních, 52 pěších a 10 kolejových objektů zasahujících do detailu. Kontrola prošla pro 384 terénních profilů. |
| Ortofoto | Ověřená transformace a orientace, 2 000 × 2 000 px a 0,25 m na pixel. Původní vizuální kontrola Worku pokryla trať, Revoluční, Sokolskou a obrysy. |
| 3D export a import zpět | Prošlo `blender -b --python-exit-code 1 --python Tools/Blender/verify_exports.py`. Všech 19 FBX se otevřelo v čistých scénách s největší odchylkou obálky proti manifestu 0,0168 cm. Prošla metrická UV, vnější orientace, kontrola materiálových slotů a 171 uzavřených plášťů se střechami vůči ploše půdorysů. |
| Textury | Načteno a ověřeno 6 JPEG 1 024² pro 2 materiály. |
| Prototyp auta | Blender 4.3.2 potvrdil export i zpětné načtení skeletálního FBX o rozměrech 4,2765 × 2,000 × 1,444 m, 5 352 vrcholech a osmi materiálových slotech. Prošly UV, plná váha jedné kosti pro každý vrchol a centra všech kol. Syntetický WAV má 2,0 s, mono PCM 16 bit a 44,1 kHz. Import a jízdní fyzika v Unreal čekají na ověření. |
| Zdrojová síť komunikací | Prošlo `Tools/Unreal/prepare_world.py`. Okruh z 8 OSM linií měří 493,65 m, největší vzorkovaný sklon je 16,79 % a nejmenší vzdálenost střednice od půdorysu 4,59 m. Výstup má 100 spline záznamů, 6 umístění a 8 vyloučených cest. Dva čisté běhy vytvořily bajtově shodné importní mezisoubory. |
| Silniční dlaždice | Blender 4.3.2 exportoval a zpětně načetl 54 FBX. U všech je jedna UV vrstva. Kontrola normál směřujících nahoru prošla na 107 830 horních plochách. Největší rozdíl obálky vůči importnímu manifestu je 0,006173 cm. Vygenerovaný povrch pokrývá celou střednici zkušebního okruhu a žádná uzávěra ji nekříží. |
| Skript sestavení | PowerShell 7.5.4 provedl syntaktickou kontrolu a ověřil, že skript na Linuxu skončí s hláškou o požadovaném Windows x64, UE 5.7 a C++ toolchainu. Ověřena dostupnost všech tří verzovaných balíčků pro Python 3.12 na Windows x64. |

Snapshot obsahuje zdroje změřené v předchozí iteraci Worku, včetně DMR 5G, DMP 1G, RÚIAN VFR, OSM a ortofota. Kontrolní součty zdrojů jsou v [manifestu](Geo/Processed/geodata_manifest.json).

## Číselné kontroly zdrojového terénu

Sever je první řádek R16. Krajní vzorky centra pokrývají přesně 50 000 cm v obou osách. Následující hodnoty pocházejí ze zdrojového R16 a mají sloužit k porovnání s pozdějším měřením Landscape v UE.

| Kontrolní bod | X v cm | Y v cm | Z ze vzorku centra v cm | Široký − detail v cm |
|---|---:|---:|---:|---:|
| Severozápadní vrchol | 65 300 | 79 300 | +0,977 | |
| Severovýchodní vrchol | 115 300 | 79 300 | −1 263,867 | |
| Jihozápadní vrchol | 65 300 | 129 300 | +582,031 | |
| Jihovýchodní vrchol | 115 300 | 129 300 | +2 504,883 | |
| Střed výřezu | 90 300 | 104 300 | −859,961 | |
| Náměstí Emila Kolbena | 93 700 | 96 800 | −1 143,945 | +0,391 |
| Nádražní bod OSM 24589182 | 90 190 | 86 580 | −1 537,695 | +1,172 |
| Těžiště sokolovny RÚIAN 14544661 | 83 933,54 | 93 558,74 | −960,352 | +0,195 |

U kontrolních bodů se čte nejbližší terénní vrchol. Rozdíl mezi dvěma rastry se počítá z nejbližšího vzorku každého výřezu. Hodnoty v bodě sokolovny zachycují úroveň terénu. Postup pro ověření os, měřítka a překryvu je v [předání](HANDOFF.md).

Druhá nezávislá kontrola pracovala s bilineární interpolací v nepřepočítaných pozicích. Detail vůči širokému výřezu se lišil u nádražního bodu OSM o −0,872 cm při (90 191,50, 86 584,65), u náměstí o −0,917 cm a u sokolovny o +0,061 cm. Mapování ortofota dává NW (0,0), střed (0,5; 0,5) a SE (1,1) v normalizovaných UV. Půdorysy sokolovny OSM a RÚIAN se překrývají z 54,7 % podle IoU a těžiště se liší o 3,23 m. Plášť používá půdorys RÚIAN o ploše 692,86 m². Hranice obálky sokolovny ve strojovém manifestu mají proti transformované obálce GPKG největší odchylku 0,0483 cm v důsledku exportního zaokrouhlení. Konflikt podkladů je důvod k vizuálnímu ověření na aktuálních veřejných snímcích.

## Kontroly v Unreal a balíku Windows

| Kontrola | Stav | Doklad k převzetí |
|---|---|---|
| Kompilace cíle editoru a hry | Neprovedeno | Výstup UBT, přesné verze UE a toolchainu |
| Interaktivní start editoru a podpora pluginů | Neprovedeno | Načtená úroveň, log a dostupná diagnostika projektu |
| Import Landscape, souřadnice, orientace a výšky | Neprovedeno | Log pro oba výřezy, rohy a tři body, kontrolní překryv s ortofotem |
| Import FBX, normály, UV, materiály, Nanite a opakovaný import | Neprovedeno | Log pro 19 FBX a druhý průchod, porovnání počtů aktorů, vizuální kontrola |
| Kolize budov a volné mezery | Neprovedeno | Průchod u stěn a průjezd volnými mezerami, kontrola stopy kolize v editoru |
| Sjízdnost a pěší přístup | Neprovedeno | Projet každý spoj ve zkušebním okruhu, vrátit se pěšky, ověřit uzavřené nebo prototypové úseky |
| Pohyb, sprint, skok, kamery a návrat po propadnutí | Neprovedeno | Pěší zkouška v obou pohledech včetně zdi, svažitého povrchu a obnovy pozice |
| Nastoupení, jízda a vystoupení | Neprovedeno | Test brzd, zpátečky, ruční brzdy a odpružení. Nastoupit a vystoupit na rovině, u zdi a poblíž překážky. |
| Menu, pauza, minimapa, tachometr a nastavení | Neprovedeno | Ve hře ověř LMB a klávesy, pozici na mapě, režimy kvality, hlasitost a remap po restartu |
| Automatické testy Unreal | Neprovedeno | Výsledek testů nastavení vstupu, minimapy, postavy a mapy. Mapový test kontroluje Landscape, povrch okruhu, spawny, kolizi sokolovny a komponenty auta. |
| Stabilita a výkon | Neprovedeno | Model CPU/GPU, RAM/VRAM, rozlišení, profil grafiky, FPS a frame time, vytížení stínů a materiálů, počet objektů, doba načtení |
| Letecký pohled, ulice, kamera hráče, jízda a propracovaný detail | Neprovedeno | Skutečné snímky z editoru nebo běžící hry |
| Win64 Development export a start mimo editor | Neprovedeno | Log UAT, distribuční ZIP, běh EXE, správná mapa, funkční ovládání a zkouška jízdy |

Postup sestavení je v [návodu pro Windows](BUILD_WINDOWS.md).

## Kontrola work/visual-quality

Ověřeno v Blenderu 4.3.2 na Linuxu. Testovaný vstup mechanik a geodat je commit 9dbf688b580c413e93741620a409b538e38f4c18.

| Kontrola | Výsledek |
|---|---|
| Sedm exteriérů v 1:1 | Všechny vrcholy obvodových stěn po reimportu FBX odpovídají lokálnímu půdorysu RÚIAN v toleranci 2 mm. Jde o shodu souborů, ne přesnost zaměření reality. Převody anchor_ue_cm odpovídají UTM a Bpv vstupům. |
| Blender a FBX | Otevřeny zdrojové .blend a zpětně načteno 37 FBX. U výstupů s porovnávanými hranicemi je tolerance 2 mm. Kontroly zahrnuly UV, nenulové plochy, normály, samostatné modely přístřešků, vstupu sokolovny a kolizní obálky. |
| Nádraží a průčelí | Strana k ulici a ke kolejím posouzena proti samostatným pohledům. Dva přístřešky mají vlastní soubory. Geometrické detaily podle snímků z roku 2015 nejsou potvrzené pro všechny následné úpravy. |
| Vegetace a vybavení | Dvojice LOD na každém stromu. LOD1 mají méně než 65 % počtu trojúhelníků LOD0. Geometrie mobiliáře prošla stejnou kontrolou jednotek a UV. Mapové pozice mají nejistotu a pocházejí z jednoho bodu OSM a ze sedmi viditelných korun na ortofotu. |
| Lípa 1.6 | Reimport zachoval 5 kostí, hierarchii, osy kol a rigidní váhy vrcholů. Středy se shodují v toleranci 1 mm, pneumatiky odpovídají 0,324 m poloměru a 0,212 m šířky. Rotace levého předního kola v Blenderu nepohnula vrcholy karoserie ani jiných kol. |
| PBR | Ověřeno 11 PNG kanálů a 1 RGBA listový atlas. Tři sady 2048², autolak 1024², alfa 1024². Všechny relativní obrazové cesty ve zdrojových .blend jsou platné. |
| Zvuk | FFprobe ověřil 9 WAV PCM, 48 kHz/24 bit a počet kanálů. Smyčka má 16 s, stereo a numericky zkontrolovaný spoj, kroky jsou samostatné mono výřezy. |
| Kontrolní render | Pokryto devět Blender pohledů. Render využívá neutrální studiové prostředí. |
| Stávající pláště | Filtrace odstranila jen sedm RÚIAN ID s vizuální náhradou a zachovala dalších 164. Výchozí seznam a hráčská kolize se neupravují. |
| Unreal | Ověření editorového importu, výsledného osvětlení, gameplay kolizí a zavěšení v Chaos Vehicles čeká na běžící UE 5.7. |

[Předání modelů a postup reprodukce](VISUAL_HANDOFF.md)

## Rozšíření prostředí V0.4.2

Vstupem je `8857fcdde646d1e857df37bab84dd3d6cdd74ac2`. Kontroly používají Blender 4.3.2, nezávislý GIS skript nad daty projektu a FFprobe. Přehledy jsou v [Geo/Environment](Geo/Environment/).

| Kontrola | Výsledek |
|---|---|
| Editovatelné soubory a FBX | Otevřeno 8 zdrojů `.blend` a zpětně načteno 76 FBX do čistých scén. Ověřené metrické jednotky, UV, relativní cesty, nenulové plochy, normály, sloty a geometrické obálky. Maximální rozdíl obálky byl 0,0123 mm. [Blender audit](Geo/Environment/blender_audit.json) |
| Silnice | 2 245 trojúhelníků značení, oprav a trhlin přeměřeno přímo proti rovinám původního TIN. Největší numerický rozdíl 0,0012 mm. Chodník, sjezdy a travní pásy jsou ořezány vůči původnímu povrchu. Okruh zůstal dlouhý 493,65 m s největším vzorkovaným sklonem 16,79 %. |
| Půdorysy a koleje | U 12 domů jsou skutečné vrcholy fasád z FBX do 0,004 mm od exportních půdorysů. Ty se od geometrie GPKG RÚIAN liší nejvýše o 0,61 mm kvůli zaokrouhlení. Vyhodnoceno pět půdorysných os a dva polygony nástupišť. Absolutní výška železničních prvků zůstává prázdná. [GIS audit](Geo/Environment/geo_audit.json) |
| Vozidla | Ověřené samostatné části a jejich lokální obálky. Kabina obsahuje zachovaný zdrojový materiál tenkého skla a deklarovanou kotvu kamery. Vlak má dva podvozky, čtyři dvojkolí a čtyři díly dveří. Tyto nové díly jsou statické komponenty. |
| Vegetace | LOD1 stromů má 22,7–25,5 % trojúhelníků LOD0. LOD0 jednotlivých stromů má přibližně 25–57 tisíc trojúhelníků. Liší se siluetou, větvením a tvarem listů. Materiály listů při převzetí zapni jako oboustranné. |
| PNG a audio | 12 PNG v rozlišení 2 048², osm PCM24 WAV ve 48 kHz, celkem 93,45 s. Zjištěná maximální amplituda zvuku je 0,67 FS, skok na spoji tří smyček pod 0,00023 FS. [Kontrola médií](Geo/Environment/media_audit.json) |
| Referenční a obrazová kontrola | Dva protilehlé snímky železnice a samostatná fotografie nadchodu z roku 2026 sloužily k porovnání hran, vodicích pásů, kolejových rozestupů a vzhledu přístupů. Starší uliční fotografie a ortofoto sloužily k orientaci. Po prvních náhledech proběhla úprava koruny stromů, scény v měřítku ulice a kontroly tenkého skla. [Rendery](Geo/Environment/Previews/) |
| UE 5.7 a výkon | V aktuálním prostředí není editor ani cílový Windows build. Stav importu, výsledná průhlednost materiálu v UE, chování kolizí a propustnost zůstávají k ověření. |

Součet prověřených exportů činí asi 700 550 trojúhelníků včetně všech LOD a samostatně použitelných modulů, z toho tratě 162 216, nástupiště 45 032 a 12 domů 89 476. Součet neodpovídá počtu trojúhelníků renderovaných v jednom záběru. Pokud bude potřeba snížit počet sekcí domů, začni sloučením ověřených instancí sdílených neprůhledných materiálů. Čtyři nové 2K sady při plných mipmapách odhadem využijí 53,3 MiB VRAM podle `4 × 2048² × (1 + 1 + 0,5) × 4/3` pro BC7 Color, BC5 Normal a BC4 Roughness. Odhad nezahrnuje starší textury, materiálová přepojení, GPU struktury Nanite a režii enginu.

Největší soubor má 10 159 853 B. Nové zdrojové soubory mají výjimku z děděných pravidel LFS přes vlastní `.gitattributes`. Leží pod limitem 100 MiB na soubor pro běžný GitHub a převzetí těchto nových souborů nespotřebovává LFS kvótu. [Limit GitHubu](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## 12. prosince 2026 — V0.4.2 v Linux cloudu

| Kontrola | Výsledek |
|---|---|
| GIS a georeference | PASS. R16 detail 505², široký výřez 1009², kontrolní body v Bpv, 384 profilů, dva GeoPackage. |
| Zdrojový jízdní okruh | PASS. Vygenerovaný okruh 493,65 m, 54 ploch a 100 spline záznamů, max. sklon 16,79 %, min. odstup střednice od budovy 4,59 m. Praktická jízda neprovedena. |
| Vazba vrstev V0.4.2 | PASS. 2 245 road-overlay trojúhelníků proti nezávislé ploše, maximální odchylka výšky 0,0011 mm. Dvanáct půdorysů proti RÚIAN, nejhorší odchylka 0,606 mm. Pět kolejových tras; absolutní výška obou nástupišť zůstává pracovní. |
| Blender a média | PASS. Osm zdrojových .blend, 76 čerstvých reimportů FBX a nejhorší rozdíl obálky 0,01224 mm. Ověřeno 12 PNG, osm PCM24 WAV a osm existujících náhledů podkladů. |
| Staging | PASS. Pozadí 152 plášťů, 12 unikátních náhrad, 53 světových instancí, šest dílů kabiny, osm připravených PCM16 zvuků. Dvě přípravy vytvořily shodné výstupy. Převod řádků vstupu LF/CRLF zachoval otisk silničního podkladu a záměrně nesouladný otisk import zastavil. Blender vyexportoval 152 plášťů v 16 skupinách se shodnými ID, 54 dlaždic povrchu i prototyp vozidla. |
| Kontrola jižního bloku | Pivot +95,9 cm proti R16. Vzorkování obvodu po 0,25 m dalo nejmenší krytí dolní roviny základu terénem +10,2 cm. Skutečný kontakt fasády v editoru čeká na vizuální kontrolu. |
| PowerShell a projekt | PASS. Syntaktická kontrola PowerShell 7.6.8, očekávaný blok při spuštění ve Windows-nekompatibilním prostředí, platná syntaxe Pythonu a JSON s asociací 5.9. |
| Kompilace a UE runtime | Neprovedeno. Bez UE 5.9.0, UnrealEditor, UBT, UAT, MSVC a Windows SDK. Kompatibilita C++ a pluginů v 5.9.0, Landscape commandlet, Interchange/legacy FBX, oba importy, PIE, Chaos Vehicles, Enhanced Input, World Partition, PCG, Nanite a Lumen čekají na ověření. |
| Praktická kontrola a Win64 | Neprovedeno. FPS, frame time, RAM a VRAM nebyly měřeny. Snímky z UE, distribuční složka ani Win64 EXE nevznikly. |
## V0.4.3 · work/complete-world · 12. prosince 2026

Ověřeno na Linuxu x86_64 s Blenderem 4.3.2, Pythonem 3.12 a Shapely 2.1.2. Windows, Unreal Editor a Unreal Build Tool v této relaci nebyly k dispozici.

| Kontrola | Výsledek |
|---|---|
| Geografický plán a měřítko | 959 identit RÚIAN po přípravě a 959 po novém otevření souboru. Původní CRS, Bpv a počátek byly potvrzeny. U půdorysů nebyl zjištěn průnik nad 0,04 m². [GIS audit](Geo/CompleteWorld/geo_audit.json) |
| Šev terénu | 2 658 společných vrcholů terénních dlaždic, největší rozdíl 0 m. [Audit souboru](Geo/CompleteWorld/reopen_audit.json) |
| Povrchy | 6 573 vzorků středů polygonů asfaltu, dlažby, chodníků, náměstí, štěrku a kolejí. Nejnižší změřený odstup vzorku asfaltu od terénu po korekci je 0,033 m. Kontrola pokrývá vybrané vzorky. |
| Fasády a vozidla | Geografické kotvy původních detailů byly zachovány. Dům RÚIAN 14545101 má doplněných 54 segmentů soklu, nejvyšší záplata 0,69 m. Čtyři svislé paprsky u kol Lípy protly povrch a dva u Vltavy protly běhouny kolejí. [Audit sestavení](Geo/CompleteWorld/blender_audit.json) |
| Vizuální doplnění | 362 kandidátů korun z ortofota ČÚZK a 63 ploch hran vozovek a chodníků dotažených k terénu. Tentýž audit byl zopakován po úpravách. |
| Stávající příprava trasy | Znovu prošel zdrojový `prepare_world.py`. Výstup má 54 mesh dlaždic a kontrolní trasu 493,65 m. Jízda ve hře nebyla součástí tohoto testu. |
| Balení | Nativní scéna má 34 929 410 B, je uložená ve dvanácti částech a po rekonstrukci se shodla po bajtech. Kontrolní SHA-256 je v [manifestu](Geo/CompleteWorld/Scene/manifest.json). |
| FBX a WAV | Blender znovu načetl tři statické FBX náměstí s rozdílem obálek nejvýše 0,00001 m a hráče s 23 kostmi, 1 450 váženými vrcholy a výškou 1,78 m. Ohnutí levého lokte modelu pohnulo 120 váženými vrcholy. Všech osm WAV prošlo kontrolou formátu pomocí FFprobe a numerickou kontrolou spoje smyček. |
| Finální rendery | Blender Cycles vykreslil pět pojmenovaných kamer v rozlišení 1 296 × 810. Galerie pokrývá chodce, kabinu, nádraží, centrum shora a celý široký výřez. Náhrady sedmi normal map použité pouze v náhledech uvádí [předání](Geo/CompleteWorld/README.md). [Rendery](Geo/CompleteWorld/Previews) |
| UE 5.9.0 a Win64 | Stav je připravený zdrojový profil a výstupy pro import. Kompilace, kompatibilita v editoru, retarget, skutečný průchod, jízda a výkon nebyly ověřeny. |

## 12. prosince 2026 — integrace Codexu V0.4.3

| Kontrola | Výsledek |
|---|---|
| Otevření a georeference Blenderu | PASS. Rekonstrukce 34 929 410 B ze 12 částí s kontrolou SHA-256. Čerstvý audit ověřil 2 658 společných terénních vrcholů. |
| Dlaždice a umístění | PASS. 235 exportovaných položek včetně 16 terénních dlaždic a tří FBX náměstí. Evidováno 959 identit RÚIAN a 5 985 vegetačních transformací ve 438 skupinách a 14 šablonách. Kolejové a vodní vrstvy mají v manifestu vypnuté kolize. |
| FBX a materiály | PASS. 24 čerstvých kontrolních reimportů v Blenderu, včetně tří FBX náměstí, všech 14 vegetačních šablon a jednoho reprezentanta z ostatních vrstev. Největší rozdíl lokální obálky 0,012 cm. Pro terén ověřena vrcholová barva. V klonu dostupných 23 odkazovaných původních textur, z nich sedm normal map. |
| Hráč a zvuk | PASS mimo UE. Po čerstvém Blender FBX importu shodné názvy a rodiče všech 23 kostí. Připraveno deset retargetovacích řetězců. Osm PCM16 výstupů má mono, 48 kHz a 115 200 vzorků. |
| Nástroje pro Windows | PASS syntax PowerShell a očekávaná platformní ochrana obou skriptů na Linuxu. Ověřen JSON projektu a deklarace pluginů. Předpoklady pro runner zkontrolovány v dokumentaci GitHubu, runner nebyl registrován ani spuštěn. |
| UE 5.9.0, výkon a hra | Neprovedeno. Chybí UE 5.9.0 a Windows toolchain. World Partition za běhu, shoda kolizí, UE FBX a IK Rig, audio mix, DX11/12, Low/Ultra a fyzika při jízdě čekají na Windows. EXE ani benchmark nevznikly. |

## 13. prosince 2026 — pilot NPC a dopravy V0.5

| Kontrola | Výsledek |
|---|---|
| GIS | PASS. Tři testy nad verzovanými daty. Ověřená reprodukovatelnost, návaznost osmi úseků, bezpečnost 90cm pásu po obou stranách osy vůči překážkám ve zdrojové geometrii, jeden příjezd na parkoviště a dostupnost všech tří harmonogramů. Pěší graf má 340 uzlů a pět připojených přechodů. |
| Nativní C++17 | PASS. Testovací scénář pokrývá obousměrné pěší plánování, nepřipojený cíl, čekání do času odchodu, přednost chodce při překročení vozovky, reakci auta na překážku, stání a opuštění parkoviště, deaktivaci mimo dosah a deterministické přehrání 900 kroků. Finální běh prošel s UBSan. |
| Unreal Engine 5.9.0 a Win64 | Neprovedeno. Bez dostupného editoru, UBT a Windows toolchainu. Tvarová reprezentace, relativní výšky, chování při skutečné hře a balení JSON čekají na cílový stroj. |

## Dodávka Clauda — převzaté výsledky


| Kontrola | Nástroj | Výsledek |
|---|---|---|
| Databáze míst: ID, JSON/GeoJSON, transformace, budovy, herní mapa, zdroje, časy, kotvy | `validate_locations.py` | 1542 kontrol, 0 chyb |
| HTML mapa: načtení, hledání, detail, šířky 1200 a 390 px | Playwright/Chromium (jednorázově) | bez chyb v konzoli |
| 33 modulů a 7 interiérů: nové načtení GLB, rozměry, vložené textury, překryvy nábytku, dosažitelnost interakcí | `Tools/Interiors/verify.py` | 0 chyb (první běh našel 2 vadné dispozice, opraveno) |
| Spawny: povrch a volný prostor proti vizuální scéně | `spawns.py` | 5 bodů; bezpečnost kolizí čeká na engine |
| Poškození: kostra, rozměry, kola, nulové výchozí váhy, posun morphů | `build_damage.py` | 0 chyb |
| Konfigurace: odkazy a 11 scénářů | `run_scenarios.py` | 0 chyb |

### Interiéry

| Interiér | Trojúhelníky | Interakce | Průchozí plocha m² | GLB |
|---|---|---|---|---|
| grocery | 10352 | 22 | 79.5 | 507 kB |
| classroom | 2960 | 30 | 32.2 | 385 kB |
| waiting_room | 1412 | 13 | 34.1 | 390 kB |
| student_home | 3248 | 24 | 38.9 | 596 kB |
| adult_flat | 2072 | 17 | 24.2 | 510 kB |
| workplace | 2280 | 14 | 28.0 | 399 kB |
| garage | 2996 | 10 | 62.0 | 402 kB |

Scénáře ověřuje referenční interpret v Pythonu; chování herního kódu tím ověřeno není.
Import do Blenderu je ověřen přes `bpy` (glTF importér), import do Unreal Engine ověřen není.

## Původní audit souběžné integrace Worku

| Kontrola | Skutečný výsledek |
|---|---|
| Vozidla | Zpětný import 18 FBX v Blenderu 4.3.2 potvrdil souřadnice a orientaci 13 kostí, geometrii všech LOD a všech dvanáct morphů v každém LOD. |
| Postavy a animace | 33 FBX má shodné klidové transformace a hierarchii. Devět animačních FBX se zpětně načetlo s očekávanými kostmi a délkami. |
| Doprava a svět | Otevřeno 210 vycentrovaných FBX dílů autobusu a dvojice železničních vozů s kontrolou pivotů podle manifestů. Svázáno šest existujících kotev fasád a vzorkována zem pod oběma koly. |
| Zvuk | U všech 27 WAV souhlasí SHA-256, PCM16 a 48 kHz. Importní skript při běhu v UE navíc vyžaduje odpovídající kanály. |
| Původní simulace | Prošlo 15 datových scénářů a oba C++ testy zkompilované pomocí g++ s `-Wall -Wextra -Werror -pedantic`. Prošly tři GIS testy stávajícího okruhu, parkování a pěší sítě. |
| Původní interiéry | Obnoven export 7 místností, 8 samostatných dveří, 33 modulů a 63 umístění výbavy náměstí. Souběžný běh narazil na chybějící lokální kopii `SK_Lipa_16_Damage.glb`. Při ověření sjednocené větve byl zdroj dostupný a prošly všechny tři testy obsahu. |
| Zdrojové skripty | Prošla syntaktická kontrola Pythonu a kontrola katalogu Worku. Kompletní geografická scéna se obnovila z verzovaných dílů s ověřeným SHA-256. |
| UE 5.9.0 a Win64 | Kompilace, automatizace editoru, cook a první spuštění čekají na Windows. [Reprodukce a průchod](INTEGRATION_V061.md) |

## V0.7 · výchozí záznam vizuálního auditu

- Blender 4.3.2 vytvořil osm snímků výchozího světa. Metadata ukládají kameru a SHA-256 pro 2 984 původních georeferencovaných meshů.
- Zdrojová sada procedurálních povrchů vytvořila 21 PNG v rozlišení 768 × 768.
- Unreal Editor a Windows sestavení v této iteraci zatím neověřeny.

## V0.7 · fasády

- V čisté scéně Blenderu 4.3.2 proběhl reimport všech 100 FBX ze 50 dlaždic. Souhlasí počty trojúhelníků, počty meshů, materiálové sloty a přítomnost UV.
- LOD0 celé sady má 1 152 260 trojúhelníků. LOD1 má 417 276. U 19 hustších dlaždic je druhá úroveň zjednodušená, zbývající už mají úspornou variantu v obou souborech.
- Binární zdroj `Streetscape.blend` byl obnoven z dílů s kontrolou SHA-256. Výpis reimportů obsahuje `Geo/RealisticWorld/facades_roundtrip.json`.

## V0.7 · veřejný prostor

- V čistém Blenderu 4.3.2 proběhl reimport 20 FBX a 7 GLB. Souhlasí počty trojúhelníků a meshů. Ověřena přítomnost materiálových slotů a UV. Výpis obsahuje `Geo/RealisticWorld/public_roundtrip.json`.
- Pozemní mobiliář byl odfiltrován proti existujícím zpevněným silnicím, kolejišti a u větších prvků také proti chodníkům. Poklopy jsou samostatná povrchová grafika na stávajícím asfaltu bez kolize.
- Blenderová vizualizace nenahrazuje test průjezdnosti v UE. Původní trasy a geodata zůstaly v tomto milníku beze změny.

## V0.8.4A · Samostatná architektura

V offline hře prošlo 22 simulovaných jízd, čtyři výtahy oběma směry, přejezd Hrdinů a obraty vlaku na obou koncích mapy. Ze 67 výškových upozornění zbývá 53, z toho čtyři vyžadují bližší kontrolu v centru. [Podrobné výsledky a limity](docs/v084-architecture/README.md)

## V0.9 RC · Sjednocený svět

Regrese webové V0.9 RC potvrdila 22 jízd, čtyři výtahy, pěší pohyb, mapu, pět profilů a železniční provoz v obou směrech. Po sloučení V0.8.5 prošla znovu regrese. Kontrola průjezdného obrysu ve dvou LOD nenašla žádný průnik skříní. Terénní ověření 29 nálezů a měření na výkonnější kartě zůstávají otevřené. [Předání V0.9 RC](docs/v09/README.md)
