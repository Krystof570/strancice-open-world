# V0.8.4 · Povrchy a původ dat

## Vstupy sestavení

| Vstup | Původ a použití | Omezení |
|---|---|---|
| terrain.jpg | Vlastní periodické pole 2048 × 2048, generátor materials.py, seed 471071971. R nese víceúrovňový šum, G jemné zrno a B vlákna trávy. | JPEG 4∶4∶4, kvalita 92. Kanály jsou data. Základní barva je v geometrii. |
| stone.jpg | Vlastní pole 2048 × 2048. R obsahuje rozdíl vzdáleností k nejbližším buňkám Voroného diagramu a odstín kamene, G profil překládané krytiny, B vyhlazené vlnění. | Větší zrno při pohledu zblízka využívá posun souřadnic v osmi krocích. |
| Prostorová maska | world.py rasterizuje půdorysy, vodu a pole z vrstvy region sestavy V0.8.3 do PNG 2048 × 2048, 1 pixel/m. | R vzdálenost uvnitř vodní plochy do 12 m od břehu, G měkké okolí zastavěné plochy, B pole. Skutečná hloubka vody není změřená. |
| Barevné hodnoty a původní modely | Zděděné barvy vrcholů, 240 dlaždic středu, 1 338 záznamů půdorysů v regionu, 2 056 panelů oplocení. Jednotka a původní autorská práva viz zdroje V0.8.3. | Některé barvy původního středu mají sloučené materiálové třídy. Výběr druhu střechy je místy heuristický. |
| Mapa okolního světla | WebGL pořizuje za běhu malou sférickou mapu oblohy a zjednodušeného zemského poloprostoru 256 × 128 s mipmapami. | Mapa nezachycuje celou obec. Viditelné předměty se mohou odrazit ve vodě a na mokré komunikaci v High a Ultra. |
| Geografický základ | © ČÚZK a Zeměměřický úřad, © přispěvatelé OpenStreetMap. Původ vrstev v Geo/Processed/geodata_manifest.json, odkazy ve hře a v projektu. | Odvozené podklady zachovávají původní licenční režim. Při distribuci respektujte podmínky [OSM](https://www.openstreetmap.org/copyright) a zdrojové licence projektu. |

Všechny nové povrchové mapy vznikají lokálně. Do hry ani do galerie nebyly přidány pixely uživatelských fotografií, videí, panoramat ani ortofota. Server v tomto prostředí odmítl přístup k ambientCG, Poly Haven a odkazovaným snímkům Wikimedia Commons. Proto se nepoužívají žádné nové externí fotografické textury. Popisy pohledů z Geo/References/Facade a docs/v083/accuracy poskytují kontext, bez nové fotogrammetrie.

## Katalog vykreslování

Čísla odpovídají značce kind ve vrcholech hlavního programu. Souřadnice jsou v metrech, svislá osa je Y. Vyšší profily míchají kolmou projekci na tři roviny a čtyři posunuté varianty vzorkování. Textury se filtrují pomocí mipmap a dostupné anizotropie.

| Skupina | Kde a jak ji zkontrolovat | Realizace a meze |
|---|---|---|
| 0 stavební povrchy | Úřad, škola, prodejna | Jemné zrno, stečeniny, členění krytiny podle normály a barvy, u chladných střešních tónů falcy. Klasifikace plechu je odhad. |
| 1 půda a pole | Jihozápad, okraj U Parku | Tráva, drobná vlákna, pole a méně syté odstíny u zdí. Tráva je povrchový detail. |
| 2, 7 sklo | Výlohy, lávka, výtah | Fresnelovo zesílení odrazu pod ostrým úhlem, procedurální stínění a večerní emise. Propustnost přístřešku se řeší maskou. Bez skutečných soukromých interiérů. |
| 3 voda | Osm vodních polygonů | Dvě vrstvy vln v čase, barva podle vzdálenosti od břehu, světlo oblohy, SSR. Základní plocha zůstává beze změny. |
| 4, 22, 39 asfalt | Hrdinů, Průmyslová, D1 | Světlejší a tmavší podklad, opravy, vlasové trhliny a procedurální kruhové kryty. Povrchové značky jsou ilustrativní. Nejde o inventář kanalizace. |
| 5, 23, 25, 27, 40 chodníky | Náměstí, náves, nástupiště | Přibližně 26 × 13 cm u obdélníkové dlažby, samostatné vějíře kostek, betonové plochy a okraje. |
| 6, 36 listy | Les, náměstí, živé ploty | Členěné trsy a průřezy v koruně, průsvit v protisvětle a vítr. 51 961 doplňkových pozic vychází z vrcholů korun v původních datech. Počet pozic není počtem stromů. |
| 9 vozidlo, 37 a 38 světla | Jízda po setmění | Světla a zadní svítilny podle původních barev modelu, orientovaný světelný kužel hráčova auta. Světelné kužely všech NPC se nepočítají. |
| 24, 30, 34, 35 oplocení | U Parku, řadové domy, veřejný prostor | Kresba dřeva, drátěná maska, kůra, beton a sokly. Gabiony používají třídu 29, živé ploty třídu 6. Pletivo je maskované, bez samostatných drátů v prostoru. |
| 26, 29, 41 štěrk, násep, nezpevněné cesty | Železnice a cesty | Odlišný kontrast a výška zrna, místní změny barvy a drsnosti. Štěrk má typicky kolem 5 cm na buňku. |
| 28 zdivo | Komíny a základy | Vázané spáry s roztečí cca 26 × 8 cm. |
| 31 světla | Večer u přechodu a nádraží | Emisní kryt a omezená sada nejbližších zdrojů osvětlujících povrchy. Celkem 724 bodů včetně nádražních. Rozmístění doplňkových lamp je odhad z uliční sítě, bez nových kolizních překážek. |
| 32 a 33 kov, pražce | Celá železnice | Lesk ocelové hlavy, odlišná barva dříku, patky, vedení a zaprášené pražce. Kov používá vlastní odrazivost a drsnost. |
| Samostatný shader CityElefantu | Spoj, nástup a pohled z vlaku | Lak a lesk, směrové odlesky, čelní světla, sklo, omezení ztmavení interiéru. Zjednodušené světlo, bez úplného modelu GGX na celém vozidle. |

## Změny architektury

* Na jižním průčelí 26715031 pokračují obrysy čtyř stávajících štítů a jejich oken. Přibyly parapety, středové stojky a ukončení střech.
* Nad třemi oblouky 27498506 jsou upravené římsy, patky a vrcholy oblouků. Podloubí zůstává průchozí.
* Podél přístřešku 14545101 jsou doplněné patky a lem přední hrany. Rozměry vycházejí z existujícího členění v herním modelu.
* U průběžně generovaných domů se podle vzdálenosti doplňují lemy oken, parapety, úchyty okapů, sokly a stín pod střechou.

Nové profily a detaily jsou modelářské odhady. Půdorysy, identifikátory a výškové základy se nezměnily. Budovy v celém regionu používají nové povrchy, individuální modelování se v této verzi soustředí na tři výše uvedené objekty.
© ČÚZK a Zeměměřický úřad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © přispěvatelé [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Dřívější reference centra Palickapa, Wikimedia Commons, CC BY 4.0. Zpracování zahrnuje změnu souřadnic, generalizaci, odvozené profily a stylizaci.
