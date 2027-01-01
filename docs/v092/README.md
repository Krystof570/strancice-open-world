# Strančice Online V0.9.2 · Architektura a prostředí

Výchozí sestavení je V0.9.1 z větve `codex/v091-public-spaces` na commitu `2ebdd4f`. Mapa má 2 016 × 2 016 m. Souřadnice X a Z jsou metry od severozápadního rohu. V EPSG:25833 odpovídají vztahům E = 475 997 + X a N = 5 533 933 − Z. V této iteraci přibylo **42 individuálně odvozených střešních a obvodových geometrií** na 4 529,57 m² půdorysů. Dva domy v Ke Školce mají nově fotograficky doložené prvky uliční strany. Stání, vjezdy a nástupy čtyř lokalit doplnily 708,8 m² asfaltu mimo síť V0.9.1.

[Interaktivní mapa](mapa.html) · [Galerie před a po](index.html) · [Evidence staveb](stavby.csv) · [Další potřebné fotografie](fotit.csv)

## Co je doložené

- **Průmyslová a okolí** mají nové sedlové, valbové, pultové a ploché střechy. Sklon a výška každé střechy se odvodily ze vzorků DMP OK uvnitř obrysu RÚIAN. Nejisté modely, například členitá průmyslová hala, zůstaly ve stávající podobě.
- **Bytové a řadové domy nad tratí** mají samostatné výšky střech, souvislé stání a nástupní plochy. Na dvojici střech přibyly panely a u části řady komíny podle detailního ortofota. U 27 úseků původního odvozeného oplocení ortofoto ukázalo průjezd nebo otevřené stání. Jejich herní modely a kolize byly odstraněny.
- **Ke Školce** má dva doplněné uliční pohledy. Osm nových záběrů z původního MP4 0043 v čase 07:36,66 až 07:47,47 pomohlo ověřit rozmístění střešních oken, barvy omítek a dřevěný balkon. Jejich přesné rozměry a poloha rámů zůstávají odhadem.
- **Náměstí a nároží obecního domu** mají na herní mapě dvě ověřené pěší obchůzky. Obě vedení obcházejí stávající překážky na původní ose. Celkem 278 vzorků po 12,5 cm prošlo v ose a ve vzdálenosti 21 cm na obě strany.
- **Vrbová, Sokolská a čtyři lesní úseky** byly porovnány s DMR 5G. Průměrná absolutní odchylka výšky hry od terénu na jednotlivých osách vyšla 0,12 až 0,20 m. Data potvrzují sklon terénu. Přesná niveleta cesty pod porostem nebo vedle opěrné stěny potřebuje záběr či měření z místa. [Výškové porovnání](sklony.csv) · [Pěší obchůzky](pruchody.csv)

Zpracování střech dělí půdorys na roviny podle výškových vzorků a spojuje je s obvodovými stěnami. V evidenci je počet vzorků a 90. percentil jejich odchylky od střechy. Krytina, omítka, sokl, dřevo, kov a sklo mají samostatné metrické materiály z existujícího rendereru. U čtyřiceti staveb zůstávají okna a vstupy bez ověřené fasády schématické. Poloha nepozorovaných okapů, zadních částí a oplocení nebyla určována z jediného vzdušného snímku.

Všechny kontaktní archy 421 fotografií prošly vizuálním výběrem. Místní evidence přiřazuje každý snímek k jeho úseku a u některých fotografií také přímo k RÚIAN. Veřejná galerie obsahuje snímky vykreslené hrou ze stejné kamery. Soukromé fotografie zůstávají v místním katalogu.

![Severní obytná řada ve V0.9.2](po/row.jpg)
![Stání u bytových domů ve V0.9.2](po/blocks.jpg)

## Regrese a výkon

World Integrity Validator prošel všech 441 kontrolních polí. V 2 858 polohách soupravy nebyl nalezen průnik v žádné ze dvou úrovní detailu a všech šest dveří má průchozí nástupy. Ve srovnání s V0.9.1 nepřibyla žádná skupina nálezů. Původních 18 skupin kolizních hlášení a devět výškových upozornění zahrnuje i průměty víceúrovňových konstrukcí. Samostatný test nových střech ověřil orientaci trojúhelníků, pokrytí obrysů i absenci překryvů. [Výstup validatoru](geometrie.txt)

Prošlo 22 simulovaných tras autem se stejnými hodnotami profilu, testovací průjezd v Hrdinů, všech 73 míst dvakrát, cesta CityElefantem v obou směrech a čtyři výtahy nahoru i dolů. Všech pět grafických profilů prošlo v hardwarově akcelerovaném Chromiu, včetně režimů mokra a deště a stínové mapy 4 096 px v Ultra. [Jízdy autem](jizdy.txt) · [Hraní](hrani.txt) · [Simulace vlaku](vlak.txt) · [Profily](profily.txt)

Na Intel HD Graphics 4600, v profilu Medium a při 1 152 × 648 px, vyšel průměr šesti stejných scén na **13,6 FPS pro V0.9.1 a 14,1 FPS pro V0.9.2**. V tomto běhu pět scén zrychlilo a jedna zpomalila. Při prvním měření v Hrdinů vyšlo 15,3 → 11,9 FPS. Při opakování v opačném pořadí vyšlo 16,6 → 15,0 FPS. [Opakovaný test Hrdinů](vykon-hrdinu.txt) Starších 20,8 FPS pochází z jiného běhu.

V nejnáročnější scéně snížení rozlišení na 752 × 423 px zvýšilo V0.9.1 ze 7,3 na 11,7 FPS a V0.9.2 ze 7,9 na 9,9 FPS. Počet volání vykreslení se pohyboval kolem 121. Závislost na rozlišení naznačuje významnou cenu vykreslování pixelů. V0.9.2 vyhledává povrch v menších buňkách dlaždice a vykresluje oblohu až po neprůhledné scéně, aby se některé zakryté pixely nemusely stínovat. Rozlišení, dohled a nastavení jednotlivých profilů jsou shodné s V0.9.1. [Tabulka FPS a časů snímků](fps.csv) · [Hlavní měření](vykon.txt) · [Citlivost na rozlišení](rozliseni.txt)

## Větve a stav rekonstrukce

Zkontrolovány byly větve V0.8.4 pro architekturu a grafiku, World Integrity z V0.8.5, povrchy V0.8.6, sjednocená V0.9 a obě větve V0.9.1. Nová větev vychází přímo ze zadaného V0.9.1. Paralelní rekonstrukce `codex/v092-urban-reconstruction` byla na commitu `bb97e6a`. Jejích 29 ID posloužilo jako kontrola rozsahu, aby se stejný soubor domů nemodeloval dvakrát. Vedení dvou obchůzek z této větve bylo ověřeno na místním sestavení před použitím.

Nedokončené zůstávají přesné uliční fasády většiny nově zaměřených staveb, některé vjezdy a obruby mimo čtyři doložené polygony, členění velkých hal a detaily cest pod korunami stromů. Vyšší grafické profily byly ověřeny v prohlížeči. Výkon na novější grafické kartě se neměřil.

Půdorysy RÚIAN, ortofoto, DMP OK a DMR 5G © ČÚZK. Silnice, pěšiny, koleje a doplňkové budovy © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [Ortofoto](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer) · [DMP OK](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp/ImageServer) · [DMR 5G](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer)
