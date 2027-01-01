# Stav projektu

## Hráč a vozidla

Větev `codex/realistic-player-vehicles` přidává řízení a kabinu Lípy, pohyb i sezení v autobusu, úpravy interiéru CityElefantu, artikulované postavy a nastavitelnou kameru. Vychází z `3eeac3a`. Sestavení používá shodný svět, mřížku kolizí a formát uložení. [Předání](docs/experience/README.md)

## Život v obci · hratelnost

Větev codex/advanced-gameplay přidává na V094 Performance hratelné interiéry čekárny a potravin, nákupy, úschovnu, zakázky, cestování autobusem a verzovaný postup. Samostatný adaptér přebírá runtime V095. [Hra a sestavení](docs/gameplay/README.md)

## V0.9.4 · performance a stabilita

Větev codex/performance-stability přidává modulární renderer, nastavení, zotavení po ztrátě WebGL a samostatný offline a webový build nad V0.9.4. [Výstupy a sestavení](docs/performance/README.md)

## V0.9.4 · webová hra

Samostatná V094 na základu 48bb6b5 má dvě prodejny, batoh, sytost, týdenní příspěvek a samostatný klíč uložené hry. Vygeneruj ji skriptem Tools/Blender/Playable/v094/build.py. [Podklady a omezení](docs/v094/README.md)

## V0.9.3 · webová hra

Hratelná V093 navazuje na V092 a integruje vybrané veřejné plochy z 61618e3. Po celé mapě je upraven materiál asfaltu a stromů. Soubor Saved/Review/Strancice_V093.html vzniká pomocí Tools/Blender/Playable/v093/build.py. [Podklady a omezení](docs/v093/README.md)

## V0.9.2 · webová hra

Stabilní webová V0.9.2 ve větvi codex/v092-urban-reconstruction vychází z 23dd04e. [Podklady a omezení](docs/v092/README.md)

## V0.9.1 · webová hra

Stabilní sestavení sjednocuje V0.9 RC 94b4fd4 a V0.8.6 5ea4048. Větev codex/v091-unified-surfaces. [Podklady a omezení](docs/v091/README.md)

## V0.8.6 · codex/v086-surface-accuracy

Samostatný webový build navazuje na V0.8.5 `3c64bb3`. Geografický souřadnicový rámec, obrysy staveb, koleje, vozidla, výtahy a pět grafických profilů jsou dostupné v nové verzi. Samostatná větev architektury dodala podklad pro obvody P+R. Přehled ověření, otevřených míst a sestavení obsahuje [předání V0.8.6](docs/v086/README.md).

## V0.8.5 · codex/v085-world-integrity

Webová verze vychází z grafické V0.8.4. Při kontrole zůstaly zdrojové vrstvy RÚIAN, OSM, trasa S9 a model soupravy shodné. Přehled přístupu ke zdrojům, pokrytí i zbývající nálezy obsahuje [přejímka V0.8.5](docs/v085/testy.md).

## V0.8.4 · webová hra

Vývoj probíhá ve větvi codex/v084-visual-overhaul. Druhý požadovaný název codex/v084-photorealistic-world ukazuje na stejné vydání. Pokračování vychází z codex/v083-world-accuracy, 4d96015. Zdrojové vrstvy mapy i projekt Unreal zůstaly beze změny. [Sestavení a ověření](Tools/Blender/Playable/v084/README.md) · [Ovládání a profily](docs/v084/README.md).

Před rozšířením grafiky doporučujeme proměřit stíny a časovou reprojekci na samostatné GPU, ověřit snímky v dešti z interiéru a získat podklady pro fasády na okrajích. Testovací Cloud používá softwarovou rasterizaci. Soukromé podklady se do výstupů nedostávají.

## V0.8.3 · codex/v083-world-accuracy

Aktuální HTML sestaví Tools/Blender/Playable/v083/build.py ze souboru V082 v Saved/Review. Čte projektová geodata a CC0 geometrii jednotky bez přístupu k soukromým záznamům. Vývojová verze má samostatná nástupiště. Herní osy X a Z jsou metry v lokální soustavě. Profil nástupiště, průběh plotů a výšky střech jsou aproximace. Historické snímky v docs/v083 patří k 1a80fa4.
[Aktuální přehled pro sjednocenou větev](docs/v083/accuracy/README.md) obsahuje mapu 64 polí a postup k ověření hry. Vydání zůstává samostatnou webovou verzí.

## V0.8.3 · web

Pracovní větev codex/v083-realistic-world-railway. Výchozí d318261, model jednotky z f596a5b. Otevřené zůstávají ověření oplocení proti parcelám a snímkům, druhá jízdní vrstva D1, další individuální architektura a hardwarové testy. Jde o webovou větev, stav UE se nemění. [Výsledky, původ a omezení](docs/v083/README.md)

## V0.8.2 · webová hra

Na samostatné větvi `codex/v082-realism-overhaul` je [aktuální stav](docs/v082/README.md) a [přehled 92 položek](docs/v082/stav.csv). Základ tvoří V0.8.1 `9456715` a audit `39e68e3`. Webové sestavení používá vydanou V0.8 jako zdroj indexované geometrie centra. K dispozici je 70 míst a 28 dvojic kontrolních pohledů. Hlavní větev ani samostatná větev V0.8.1 se nemění.

Další práce má začít u Pod Lipami, východního křížení železnice a šířkových poměrů na Kunické. Zbývá terénní kontrola fasád, přednádražního prostoru a 13 neurčitých obrysů OSM. [Sestavení a kontrola](Tools/Blender/Playable/v082/README.md).

## Samostatná větev auditu V0.8

[Nezávislá kontrola V0.8](docs/v081-audit/README.md) vychází z 1360dda. Pracuje s dodanou webovou hrou, ORT a osami projektu. Přímé porovnání 421 soukromých fotografií a nové ověření Street View chybí. Žádné úpravy hry ani souběžné V0.8.1.

## V0.8.1 · web a S9

Větev codex/v081-cityelefant vychází z codex/v081-world-detail (9456715) a zahrnuje i změny komunikací. [Návod, zdroje, ovládání a sestavení](Tools/Blender/Playable/v081/README.md) a [evidence všech úseků](Tools/Blender/Playable/v081/COVERAGE.md). Hratelná verze běží offline v Chromu. Původní mapový a UE projekt zůstává samostatný.

Lokálně sestavené HTML načítá model tří vozů, dovoluje jízdu mezi stanicí a obratem a znovuobnovení nástupu klávesou J. Otevřené body zahrnují výkon centra, přesnou výšku kolejnic v obloucích, uspořádání interiéru a pohyb cestujících. Jízdní řád je předlohou scénáře. Okolní stanice mimo výřez nejsou modelovány.

## V0.8 · web · 29. 12. 2026

[Sestavení a ovládání](Tools/Blender/Playable/v08/README.md) · [Stav 76 úseků](Tools/Blender/Playable/v08/COVERAGE.md)

Na větvi codex/v08-real-world-overhaul navazuje samostatná offline hra na V0.7.7.1. Zachovává webový okruh, NPC, pohled myší a původní jádro. Nabízí 42 pohledů a výtahy u čtyř šachet. Terén pokrývá čtverec o straně 2 016 m. Vnější zástavba vychází z půdorysů a typových pravidel. Ulice, ploty a výšky zůstávají zčásti odhadnuté. Doprava se nadále soustředí na okruh. Tato verze nemění Unreal ani hlavní větev.

Z 76 úseků má 24 dílčí místní zásah a 31 základ mapy. Dalších 15 čeká na detail a 6 nemá spolehlivou lokalizaci. Náměstí je doloženo staršími pohledy. Soukromé materiály zůstávají mimo repozitář. Další krok je ověřit okolí vstupů do stanice a kolize na přechodu mezi dvěma výškovými rastry, poté upravit fasády jednotlivých domů.

## V0.7.6 · 26. 12. 2026

[V0.7.6](Geo/Photo/README.md) upravuje nádraží, nároží náměstí, obecní průchod, křižovatku, hřiště a střechu průmyslového objektu. Procházka zahrnuje lávku, schody a průchod do dvora. Výtahy jsou statické. Unreal zatím nebyl spuštěn.

## Paralelní vývoj · webová procházka

Webový výřez V0.7.5 má mapu s cílem, pauzu a místní uložení. Audit, ověření a navazující kroky jsou v [předání paralelního vývoje](docs/PARALLEL_DEVELOPMENT_STATUS.md).

## V0.7.5 · 18. 12. 2026

Pracovní scéna má 11 530 objektů včetně skrytých verzí. [Nové centrum](Geo/Centre/README.md) a [škola](Geo/School/README.md) navazují na úpravy u rybníka. Výřez pro WebGL obsahuje deset pohledů s volným pohybem a nadhledem. Verze pro Blender zachovává plný rozsah 2 016 × 2 016 m.

Vizuální podklady pokrývají části 4 z 59 evidovaných ulic a náměstí. Ani jedna ulice nemá uzavřenou obousměrnou kontrolu. U ostatních existuje GIS základ. Rozměry fasád, dvory, terénní vazby, přesné výlohy a většina oplocení vyžadují další kontrolu. [Kontrolní import UE](Tools/Unreal/landmark_review.py) je oddělený od hry. Nebyla provedena změna pravidel dopravy ani života.

## V0.7.5 · 14. 12. 2026

Na větvi `work/v075-realistic-digital-twin` je editovatelný svět 2 016 × 2 016 m. Největší změny jsou u Pivovarského rybníka, školy a v části Revoluční. Upravené břehy a mostek prošly geometrickou kontrolou v Blenderu. Katalog má 87 míst a 147 kotev. [Sestavení a exporty](DIGITAL_TWIN_HANDOFF.md) · [17 dvojic renderů](Geo/DigitalTwin/Previews/README.md)

Z 59 ulic ve výřezu mají dvě dílčí kontrolu přímo z panoramat. Úplná vizuální shoda obce zůstává otevřená. Hlavní mezery jsou v jednotlivých průčelích, zahradách, vjezdech a dopravním značení. [Ulice po jedné](STREET_COVERAGE.md) · [Přesnost](REFERENCE_AUDIT.md)

Volitelný náhled umí připravit rozmístění detailů pro import celé mapy. Výchozí režim je vypnutý. Herní kolize, přenos úprav terénu do UE 5.9.0, HLOD a běh na Windows čekají na ověření. [Výsledky](TEST_REPORT.md)

## V0.6.1 · Integrace modelů Worku

Vývoj pokračuje na `codex/v061-complete-integration` s cílovým UE 5.9.0 na Windows. V plné mapě se stávající simulátor provozu připojuje k šesti novým modelům aut a kosterním postavám. U zaparkované Lípy může hráč v telefonu vybrat jeden ze šesti vozů. Převzaté interiéry, stav dílů, řízení, škola, nákupy a životní scénáře používají stávající herní systémy. Nové zdrojové příkazy obsahují dvě jízdní kola a prohlídky stojícího Pomezí a třívozové Vltavy s dveřmi a nástupem. Trasy pravidelných spojů a skutečné výšky nástupišť čekají na ověření. [Ovládání a rozsah](LIFE_SIMULATION.md)

Blender a datový audit prošly včetně přenastavených automobilových koster, morphů a podlah pro nástup do prohlídek. Kompilace obou cílů, interakce a fyzika v Unreal Enginu, praktické uložení a načtení, Win64 EXE a měření výkonu zůstávají otevřené. [Testy](TEST_REPORT.md) · [Sestavení](BUILD_WINDOWS.md)

## V0.6 · Simulace života

Aktualizace 13. prosince 2026 · `codex/v06-life-simulation` · cílový Unreal Engine 5.9.0 na Windows.

Plná mapa ve zdrojích spojuje výběr scénáře, sedm fiktivních interiérů, denní režim, inventář, následky a uložení. Studentský průchod spojuje domov, ZŠ Emila Kolbena a Potraviny BALA podle předaných veřejných kotev. Import přebírá 33 modulů, výbavu náměstí a model poškození Lípy. Údaje o místech a scénářích vycházejí ze sloučené dodávky Clauda. Osobní domácnosti jsou fiktivní.

Referenční scénáře, přenositelné C++ testy, GIS a staging v Blenderu prošly. Editor, kolize prahů, průchod hráče, vizuální poškození, výkon a Win64 sestavení čekají na stroj s UE 5.9.0. Autobusy, vlaky, rozšíření ověřené dopravní sítě a mobilní policejní pronásledování zůstávají otevřené. [Průchod a známá omezení](LIFE_SIMULATION.md) · [Testy](TEST_REPORT.md)

## V0.4.3 · Sestavený svět v Blenderu

Aktualizace 12. prosince 2026 · větev `codex/v043-complete-world` · cílový Unreal Engine 5.9.0 na Windows.

Zdrojová integrace vytváří streamovanou mapu `L_Strancice_CompleteWorld`. Lehká distribuce má samostatné centrum `L_Strancice_GeoTest` a spouštěč Ultra Low pro DX11. Kompilace, import v UE, praktické ověření hry a měření grafických profilů zatím čekají na vybavený Windows stroj. [Návod](BUILD_WINDOWS.md) · [Testy](TEST_REPORT.md)

Geografická sestava spojuje 500 m centrum a 2 016 m výřez do jednoho editovatelného Blender souboru s mapovaným terénem, 959 objekty RÚIAN, nádražím, vegetací, mobiliářem, Lípou s kabinou a čelním vozem Vltava. Obsahuje tři FBX náměstí s metrickými kotvami, prototyp hráče a osm syntetických smyček. Blender a GIS kontrola proběhly. Převzetí prostředí a hratelnosti v UE čeká na Windows. Technické detaily, opakování a omezení jsou v [předání](Geo/CompleteWorld/README.md). [Průběh](WORK_PROGRESS.md)

## Historie V0.3–V0.4.2

Aktualizace 11. prosince 2026 · větev `codex/first-playable` · cílový Unreal Engine 5.7.

| Etapa | Stav | Doklad |
|---|---|---|
| V0.0 Technická příprava | Připravená | Pracovní větev, Git ignorování a LFS pravidla, volba UE 5.7, návody a oddělení rolí |
| V0.1 Geografická mapa | Datový základ znovu ověřený mimo UE. Ověření v UE čeká. | 2 016 × 2 016 m, RÚIAN + OSM ve dvou GPKG, exporty 16bit, ortofoto a 384 terénních profilů |
| V0.2 Detailní zóna | Ověřené stavební pláště. Veřejné fasády čekají na reference. | 500 × 500 m, 171 exportovaných plášťů, 3 samostatně exportované veřejné stavby a 2 sady PBR textur |
| V0.3 Hratelný průchod | Zdrojová implementace a příprava map v repozitáři. Hratelný milník čeká na ověření. | Projekt UE 5.7, pipeline pro import, prototyp základní hratelnosti a skript pro win64. Provedené a čekající kontroly v [testovací zprávě](TEST_REPORT.md). |
| V0.4 Vizuální integrace | Automatizace a integrace ve zdrojích, kontrola v UE čeká | Sedm modelů, vegetace, mobiliář, Lípa 1.6, zvuk, srovnávací mapa a dávkové sestavení |
| V0.4.2 Rozšíření prostředí | Dodávka a importní pipeline ve zdrojích, běh v UE čeká | 12 náhrad RÚIAN, rozšířená silnice a stanice, Vltava, kabina Lípy, vegetace a zvuk |
| V0.5–V1.0 | Plánované | Podmínky v [roadmapě](ROADMAP.md) |

První detailní čtverec pokrývá náměstí, nádraží, Sokolskou a centrální část Revoluční. Nádraží má nově dodaný model budovy a dva přístřešky. Výšky nástupišť a lávky čekají na ověření. Další části Revoluční jsou v širším výřezu. Oficiální správní hranice je v RÚIAN vrstvě municipality. Herní čtverec je samostatný návrh.

OSM, RÚIAN, DMR a ortofoto mají společné CRS. Podklady pokrývají reliéf, povrch a polohopis. Fasády, vstupy, přesná šířka běžných vozovek, výšky obrubníků, mostovky, železniční svršek a rozmístění mobiliáře potřebují referenční doplnění. Podmínky převzetí jsou v [zadání pro Work](WORK_REQUESTS.md).

### Dřívější kontrola V0.4 na Linuxu

| Nástroj | Zjištěná dostupnost |
|---|---|
| Systém | Debian 13 Linux x86_64, 6,9 GiB volného disku při kontrole V0.4 a 9,7 GiB RAM. Grafické zařízení `/dev/dri` v instanci chybí. |
| Git, Git LFS | 2.56.1 a 3.6.1. Aktivní kapacita LFS vlastníka nebyla potvrzena. |
| Python, GIS, Blender | Python 3.13.5 s osgeo pro GIS, GDAL 3.10.3, Blender 4.3.2 headless. Geografická a exportní kontrola proběhla. |
| C++ | Dostupný GNU g++ 14.2.0. Clang a nástroje potřebné pro UE nebyly nalezeny. |
| Unreal | Unreal Engine 5.7, UnrealEditor, UnrealEditor-Cmd, Unreal Build Tool a Automation Tool nebyly nalezeny. Kompatibilita pluginů v běžícím editoru čeká na ověření. |
| Windows | Visual Studio 2022 a Windows SDK v instanci chybí. Přenosný PowerShell 7.5.4 ověřil syntaxi skriptu a odmítnutí spuštění buildu na Linuxu. |

První ověření ve vybaveném prostředí začíná vytvořením úrovně, porovnáním kontrolních bodů s podklady a reimportem budov. Herní test následuje po ověření kolizí a napojení silnic. Postup a kritéria pro převzetí balíku jsou v [sestavení Windows](BUILD_WINDOWS.md).

## Vizuální integrace

Větev `codex/visual-integration` vychází přímo z dodávky Worku `8857fcdde646d1e857df37bab84dd3d6cdd74ac2`, jejímž předkem je `codex/first-playable` na `9dbf688`. V balíku je výchozí herní mapa `L_Strancice_VisualTest`. Původní `L_Strancice_GeoTest` je samostatná srovnávací mapa, široký výřez zůstává volitelný.

Zdrojová příprava vizuální mapy pokrývá sedm exteriérů v souřadnicích RÚIAN, tři oddělené přílohy, 164 viditelných plášťů pozadí, osm stromů, čtyři umístění mobiliáře, skeletální exteriér Lípy 1.6 a devět zvuků. Fyziku budov poskytuje původní neviditelná kolizní vrstva. Vůz sdílí původní Physics Asset a konfiguraci Chaos Vehicles. Vizuální převzetí všech prvků čeká na běh UE 5.7.

Převzaté modely a reference jsou v [předání Worku](VISUAL_HANDOFF.md). Změřené odchylky jsou v [testovací zprávě](TEST_REPORT.md) a postup vytvoření mapy a balíku je v [návodu pro Windows](BUILD_WINDOWS.md).
Nádraží, sokolovna a obecní dům mají více fotografických pohledů. Převzaté jsou znaky veřejných fasád a střech, přičemž z fotografií odvozené výšky a rozměry otvorů jsou pracovní proporce. Škola a tři bloky náměstí vyžadují přesnější referenční převzetí některých průčelí. Automobil má hotový exteriér a čtyři rigidně vážená kola podle existující kostry. Geografická a výšková data i mechaniky jsou převzaty ze zdrojové větve. Import assetů do UE, kolize a vizuální kontrola z kamery spojité úrovně jsou další krok [předání](VISUAL_HANDOFF.md).

## V0.4.2 Rozšíření prostředí

Větev `work/environment-expansion` navazuje na `work/visual-quality` (`8857fcd`). Přidává vizuální vrstvy zkušebního okruhu, kolejový svršek a dvě plochy nástupišť, 12 plášťů zástavby na půdorysech RÚIAN, vegetaci, mobiliář, kabinu Lípy a čelní vůz fiktivní jednotky Vltava. Aktiva jsou v metrech a používají stávající geografický počátek a výškový referenční bod. Kolize a herní kód přebírá zdrojová větev.

Blender a geografické kontroly proběhly. Převzetí v UE 5.7, výkon, přesné výšky nástupišť a úplná shoda se současnými uličními fasádami čekají na ověření. [Technické předání V0.4.2](ENVIRONMENT_HANDOFF.md)

### Kontrola prostředí V0.4.2

Běh cloudu měl 5 vCPU Xeon Platinum 8573C, 33 GiB RAM a 60 GiB volného prostoru ve svazku `/workspace`. Zařízení GPU nebylo zpřístupněno. Použity byly Blender 4.3.2, Python 3.12.14 pro staging, systémový Python 3.13.5 s GDAL 3.10.3 pro GIS, Git 2.56.1 a Git LFS 3.6.1. PowerShell 7.6.8 byl spuštěn přenosně z ověřeného balíku Microsoftu. Windows PC, UE 5.9.0, Visual Studio, Windows SDK a skutečné parametry GPU/VRAM čekají na kontrolu v připojeném prostředí.

Zůstávají dvě samostatné detailní mapy. Příprava vizuální mapy nyní čte katalog V0.4.2, odebírá 12 původních viditelných plášťů ze stagingu a používá původní kolizní vrstvu. Původní mapu a fyziku lze dál ověřit odděleně. Sedm nových variant stromů má autorské LOD. Pouze připravené kandidátní výsadby se osazují do úrovně, ostatní varianty zůstávají v knihovně. Pracovní výšky na železnici jsou označené `RailPreviewHeight` a nové železniční podklady nemají herní kolize.

## V0.5 · pilot živého světa

Integrace na větvi `codex/v05-living-world` staví na commitu `11d8ab3`. Přidává pěší trasy v centru a základ silničního provozu na stávajícím okruhu 493,65 m. Ověřen byl GIS a přenositelná C++ simulace. Spuštění v UE 5.9.0 zůstává otevřené. Lehká mapa aktivuje režim na požádání. Veřejná doprava, počasí a denní osvětlení jsou odložené. [Pilot](LIVING_WORLD.md) · [Testy](TEST_REPORT.md)

## V0.8.4A · Samostatná architektura

Architektura ve větvi codex/v084-real-architecture vychází z 4d96015. Generátor pracuje samostatně nebo připraví vstup pro grafiku 4f0e24b. Sloučení větví ještě neproběhlo. [Postup sestavení](Tools/Blender/Playable/v084-architecture/README.md)

## V0.9 RC · Sjednocený svět

Větev codex/v09-unified-world obsahuje společné offline sestavení. Geometrie, počasí, pět grafických profilů a provoz jsou dostupné v jednom souboru. [Předání V0.9 RC](docs/v09/README.md)
