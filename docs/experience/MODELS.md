# Modely, animace a zvuk

| Složka | Provedení |
|---|---|
| Lípa | Původní kompaktní hatchback o délce karoserie 4,34 m a šířce 1,78 m. Průřezy karoserie formují blatníky a střechu. Přední dveře mají oddělené plechy a skla. Kola reagují na řízení, trup na podélný a příčný přenos zatížení. Sedačky, kapota, volant a ručičky přístrojů jsou součástí 3D modelu. Použitelné zrcátko používá odraz prostředí. |
| Autobus | Původní městský model sleduje velikost a obslužný profil dosavadního autobusu. Má průhledná okna, dvoukřídlé posuvné dveře, schody, sedadla, madla, stanoviště řidiče a značku Strančice. Kamera má podlahu, uličku, sedadlo i prostor dveří ve vlastních souřadnicích autobusu. |
| CityElefant | Převzatý vnější model a jeho 26,4m rozteč vozů, podvozky, sběrač, pohon i barevné provedení. Nové detaily a zábradlí jsou v původním obrysu interiéru. Kamera na schodišti sleduje nástup, rameno a výstup do uličky. Přechod do sedu doladí výšku očí, interiér zobrazuje artikulované cestující. |
| Postavy | Původní varianty obličeje, účesů, proporcí a barev textilu. Pohyb blízkých postav vychází z ušlé vzdálenosti. Zatížená noha se opírá ve fázi kroku, dvoučlánková inverzní kinematika stanovuje polohu kolene. Trup a paže plynule reagují na krok a ustálení. Vzdálené postavy používají původní zjednodušenou geometrii. |
| Materiály a zvuk | Sdílený WebGL 2 shader pracuje s drsností laku, textilu a skla s využitím stávajícího osvětlení a odrazů. Vnější provoz používá HRTF a útlum se vzdáleností. Motor reaguje na otáčky a zátěž, pneumatiky na rychlost, povrch a prokluz. V kabinách je utlumené počasí. Elektrický pohon, kolejový valivý hluk, dveře a kroky používají syntézu. |

Renderer načítá nový detail v pěti vzdálenostech podle profilu. Společné části kol, končetin a karoserie používají instancing. Hra využívá původní kolizní podklad, v interiérech doplněný omezením uličky, sedadel a dveří.

Omezení této sestavy zahrnují segmentové proporční postavy, jednoduchý výraz obličeje, výškový přechod při sedání a omezený repertoár animací. Nákup a manipulace se zbožím používají interakci v první osobě. Pohled do zrcátka používá odraz okolního prostředí bez samostatné kamery. Vzhled autobusu je původní herní návrh bez předlohy konkrétního výrobního typu.

Nová geometrie, procedurální materiály a zvukové úpravy vznikly přímo pro tento projekt. Balíček neobsahuje samostatně licencované nové modely, nahrávky, fotografie ani videa. Převzaté mapové vrstvy, původní podklady a jejich atribuce zůstávají uvedené v [THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md). ČD 471 zde označuje typ jednotky.
