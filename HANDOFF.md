# Předání V0.3

## Aktuální předání V0.7.5

[Sestavení světa, exporty a volitelný import](DIGITAL_TWIN_HANDOFF.md) · [Zdroje a přesnost](REFERENCE_AUDIT.md) · [Kontrola ulic](STREET_COVERAGE.md). Níže jsou zachované dřívější postupy pro předchozí mapy.

## V0.4 na integrační větvi

Integrace používá dvě samostatné mapy centra se stejnou geografií. `L_Strancice_GeoTest` má původní pláště a prototyp. Výchozí `L_Strancice_VisualTest` používá exteriéry Worku se sedmi `anchor_ue_cm`, vykresluje 164 filtrovaných plášťů z odděleného exportu a ponechává kolize původních 19 skupin. Kolizní obálky Worku nejsou součástí herní fyziky. Při kontrole nalož stejnou trasu v obou mapách a srovnej místa, kde se viditelné průčelí, schod nebo přístřešek liší od kolizního povrchu.

Přípravu spouští [Build-Windows.ps1](Tools/Unreal/Build-Windows.ps1). Výškový commandlet používá pro vizuální mapu `-Area=visual`, pro srovnávací `-Area=detail`. Předzpracování zapíše `Unreal/Saved/Strancice/Visual/visual_import.json` s kontrolami souřadnic a kopiemi WAV 16 bit. Skript připraví 16 FBX skupin vizuálního pozadí. Editorový import pod `/Game/Strancice/Visual` kontroluje meze FBX, UV, názvy materiálů, LOD stromů a dosedy kostí auta. Opakování přepisuje generované umístění podle štítku. Obě úrovně mají vlastní aktory.

Použij `-RunAutomation` a přilož logy `Landscape-Visual.log`, `Visual-Import.log` a `Automation/index.json`. Při geometrické prohlídce se zaměř na jižní blok náměstí, sokolovnu a vstupy nádraží. Sleduj také strom u přístupu k nádraží, posed vozu po prvním fyzikálním kroku, animaci všech čtyř kol a okolí průjezdného okruhu. Vybavení s odhadnutými souřadnicemi má štítek `EstimatedFurniture`. Druhy stromů nejsou určeny.

Přesné kroky pro spuštění jsou v [BUILD_WINDOWS.md](BUILD_WINDOWS.md), požadavky dalšího převzetí v [WORK_REQUESTS.md](WORK_REQUESTS.md) a původ vizuální dodávky ve [VISUAL_HANDOFF.md](VISUAL_HANDOFF.md).

## Původní kontrakt geodat a kalibrační mapy

Zdrojová větev `codex/first-playable` vychází z ověřeného geografického základu ve `work/geodata-foundation`, commit `b03b8f271b1ba3ee67cb1ef031171c27d9d127c3`. První kontrolní plocha pokrývá 500 × 500 m. Po vytvoření mapy pokračuj kontrolou prostorového zarovnání, pěšího průchodu a zkušební jízdy. Start a balení popisuje [sestavení Windows](BUILD_WINDOWS.md).

## Vstupy

| Vstup | Cesta |
|---|---|
| Parametry výřezu | Geo/config/aoi.json |
| Přesné transformace, kontrolní součty a zdroje | Geo/Processed/geodata_manifest.json |
| Hlavní a lokální terén | Geo/Processed/Strancice_2016m_UE16.png a Centrum_500m_UE16.png, případně odpovídající R16 |
| Půdorysy, správní hranice, střednice | Geo/Processed/strancice_ruian.gpkg a strancice_osm.gpkg |
| Silnice, pěší trasy a koleje v centimetrech UE | Geo/Processed/surface_alignment_ue_cm.json |
| Pracovní stavební pláště | Assets/Generated/*.fbx, mesh_import.json, Strancice_Centrum.glb a Strancice_Centrum.blend |
| Kontrolní mapa a ortofoto | Geo/References/Strancice_kontrola_mapy.png a Geo/Processed/Centrum_ortofoto_CUZK.tif |
| Testy a reprodukce | Tools/GIS, Tools/Blender a TEST_REPORT.md |

## Souřadnice

Vstupní rovina je ETRS89 / UTM 33N, EPSG:25833, horizontální metry. Výšky jsou Balt po vyrovnání, EPSG:8357. Počátek je severozápadní vzorek širokého výřezu a referenční výška 425 m Bpv.

- UE X = (E − 475 997) × 100
- UE Y = (5 533 933 − N) × 100
- UE Z = (H_Bpv − 425) × 100
- Blender X míří k východu, Blender Y k severu a Blender Z nahoru. Jednotka je metr.
- Řádek nula exportovaných heightmap leží na severu. Z = (vzorek − 32 768) × 25 / 128 cm.
- GeoTIFF má okraj rastru půl vzorku vně rozsahu. Souřadnice níže odpovídají středu krajních pixelů a vrcholům Landscape.

| Pole v Landscape | Široký výřez | Centrum |
|---|---:|---:|
| Rozsah mezi krajními vzorky | 2 016 m | 500 m |
| Výšková mapa | 1009 × 1009 | 505 × 505 |
| Sekce | 63 × 63 quads | 63 × 63 quads |
| Sekcí na komponentu | 2 × 2 | 2 × 2 |
| Počet komponent | 8 × 8 | 4 × 4 |
| Scale X a Y | 200 | 99,2063492063 |
| Scale Z | 25 | 25 |
| Souřadnice severozápadního vzorku v UE cm | (0, 0) | (65 300, 79 300) |
| Souřadnice středu v UE cm | (100 800, 100 800) | (90 300, 104 300) |
| Posun Z | 0 cm | 0 cm |

## Příprava a kontrola v UE 5.7

1. Spusť přípravu z [návodu pro Windows](BUILD_WINDOWS.md). Editorový příkaz `-run=StranciceTerrain -Area=detail` vytváří `/Game/Strancice/Maps/L_Strancice_GeoTest`. Příkaz s `-Area=wide` vytváří vlastní `L_Strancice_WideTest` ze širokého R16. `-VerifyOnly` umožňuje samostatnou kontrolu už uložené mapy.
2. V detailu zaznamenej souřadnice NW (65 300, 79 300), NE (115 300, 79 300), SW (65 300, 129 300), SE (115 300, 129 300) a střed (90 300, 104 300) v UE cm. V logu `LogStranciceTerrain` porovnej rohy a importované 16bitové vzorky se vstupem. Tolerance polohy krajních vrcholů je 0,1 cm. Editorový příkaz očekává 16 kolizních komponent centra a 64 v širokém výřezu. Obě mapy používají World Partition s vypnutým streamingem pro počáteční kontrolu celé plochy. Desetinná čísla a rozlišení patří k vrcholům, takže 505 vrcholů má mezi krajními vzorky 504 intervalů. Sever je směr klesající UE Y. [Technické parametry Landscape](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine?application_version=5.7)
3. Ověř v pohledu shora přiložení náměstí, nádražní oblasti a sokolovny přes kontrolní vizualizaci a ortofoto. Při zkoušce z úrovně ulice zkontroluj okraje kolejí, průběh Revoluční a Sokolské a polohu plášťů. Nádražní bod OSM 24589182 je poblíž (90 190, 86 580) cm. Bod uvnitř náměstí je (93 700, 96 800) cm. Třetí bod porovnej s půdorysem sokolovny RÚIAN 14544661. Ukázkové výšky a skutečně provedené kontroly jsou v [testovací zprávě](TEST_REPORT.md).
4. Vygeneruj pláště a komunikace v detailní mapě podle sestavovacího skriptu. `Tools/Unreal/import_shells.py` pro 19 FBX sleduje podklady v `Assets/Generated/mesh_import.json`, kontroluje osy a hranice s tolerancí 3 cm a používá prostor `/Game/Strancice/Geo/BuildingShells`. Na kolmém řezu a z úrovně ulice ověř vnější stěny, průjezdy mezi skupinami, UV, střešní hrany, normály a použité materiály. Náhradu fasád za referenční geometrii pokrývají [požadavky Work](WORK_REQUESTS.md).
5. U komunikací ověř spojité krytí terénu, kontakt kol na rovině a ve sklonu, hladké vjezdy a volné prostory u budov. Hodnoty `points_cm` vycházejí ze střednic a terénu pod nimi. U mostů, schodů, nástupišť, podchodů a dalších výškově komplikovaných úseků je potřeba výškové ověření z externích podkladů. Do fyzického testu jeď po schválené části s dostupnou trasou pro návrat pěšky.
6. V Play In Editor ověř start, chůzi od náměstí směrem k nádraží, přepnutí pohledu, nastoupení, pomalou zkušební jízdu a bezpečné vystoupení. Postup zopakuj v rozbaleném Windows buildu a doplň [testovací zprávu](TEST_REPORT.md).

## Mikroprůchod a ovládání

Zkoušku pěšky začni na bezpečném místě u náměstí. Pokračuj po veřejné trase směrem k nádraží, přepni kameru, vrať se k vozidlu a ověř celý zkušební průjezd. Směrový okruh vede po střednicích s OSM ID `122861819`, `375925637`, `1525239669`, `171880192`, `706995357`, `375928033`, `375928035` a `129004600`. Zkušební průjezd podle střednic měří 493,65 m, v minimapě je vyznačen tyrkysově. Při ověřování se drž vytyčené trasy a respektuj uzávěry mostu, podchodů, schodů a nestanovených výškových úseků. Vygenerované umístění pokrývá tři hráčské starty, první auto a dva informační body.

| Vstup | Pěšky | Vozidlo |
|---|---|---|
| WASD a myš | Pohyb a rozhled | W plyn, S brzda a zpátečka, A/D řízení, myš rozhled |
| Levý Ctrl, Shift | Přepnutí chůze a běhu, sprint | |
| Mezerník | Skok | Ruční brzda |
| F | Nastoupení | Vystoupení do 4 km/h s volným prostorem |
| V | První nebo třetí osoba | Změna vnějšího pohledu |
| E | Interakce u označeného bodu | |
| M, Esc | Mapa a pauza | Mapa a pauza |

Akce lze měnit v českém nastavení. Myš ovládá rozhled. Esc, Tab a Enter slouží navigaci menu. První vůz používá pracovní model bez kabiny a syntetickou motorovou smyčku. Záznam o převzetí produkční postavy, vozidla a zvuků patří do [inventáře podkladů](ASSET_MANIFEST.md).

## Obnovení dat a 3D exportu

Hotový snapshot je součástí větve. Pro přepočet použij Linux s GDAL 3.10.x a Python prostředí s osgeo, NumPy, SciPy, Pillow a Matplotlib. Ověřeno na systémovém Pythonu. Blender spusť samostatně v dávkovém režimu. Příkazy jsou relativně ke kořeni repozitáře.

    python3 Tools/GIS/download.py
    python3 Tools/GIS/prepare.py
    python3 Tools/GIS/preview.py
    python3 Tools/GIS/verify.py
    blender -b --python-exit-code 1 --python Tools/Blender/export_shells.py
    blender -b --python-exit-code 1 --python Tools/Blender/verify_exports.py

Stahování zachovává už uložené zdrojové soubory v Geo/Raw. Veřejná živá API se mohou měnit a hash nového exportu se proto může lišit od vydaného snapshotu. První spuštění po změně/ukončení DMP 1G může potřebovat dostupnou historickou kopii rastru nebo adaptaci na DMP OK. Přesná URL staršího RÚIAN je v manifestu a v DATA_SOURCES.md. Pro současnou změnovou iteraci vše aktualizuj v jedné GIS větvi se zachováním zakreslení oblasti a testů.

## Předání další iterace

Při ověření ve Windows přilož revizi zdrojů, skutečnou verzi UE, log editorového importu, číselné odchylky kontrolních bodů a snímky z editoru nebo běžící hry. První balík převezmi po úspěšném startu mimo editor a průchodu úrovní. Chybějící reference, fasády a nivelety jsou seřazené v [požadavcích pro Work](WORK_REQUESTS.md).

## Vizuální assety ve work/visual-quality

Pokyny k převzetí sedmi georeferencovaných exteriérů, nádražních přístřešků, vegetace, mobiliáře, textur, vozu Lípa 1.6 a zvuků jsou v [předání vizuálních podkladů](VISUAL_HANDOFF.md). Obsahují nastavení FBX, kotvy v UE cm a postup exportu zbývajících původních plášťů bez duplicit.

## Integrace V0.4.2

Pipeline pro `L_Strancice_VisualTest` navazuje na původní detailní Landscape a vytvoří samostatnou vizuální vrstvu z [dodávky Worku](ENVIRONMENT_HANDOFF.md). Kontrolní mapa `L_Strancice_GeoTest` používá původní pláště i původní vozidlo. Ve vizuální mapě všech 19 původních skupin plášťů zachovává kolizi. Z 171 původních plášťů zůstává viditelných 152, sedm nahrazují dosavadní samostatné exteriéry a 12 katalogové modely V0.4.2. Automatizace používá přesná ID plášťů a aktualizuje generované aktory podle stabilních jmen.

R16 v jižním bloku náměstí (RÚIAN 26715031) dává ve středu pivotu rozdíl +95,9 cm. Vzorky po 0,25 m na prstencích jeho půdorysu jsou nejméně 10,2 cm nad dolní rovinou obálky existujícího základu. Zachovanou kotvu a kontakt skutečné geometrie s terénem ověř v editoru, zejména u dveří a arkád. Z-výšky kolejí, nástupišť, lávky i Vltavy jsou výhradně náhledové.

V vizuální mapě má Lípa připojenou kabinu, čtyři výplně dveří, volant a kameru v podvozkovém bodě `[5,5; −36,5; 120,4]` cm. Klávesa V používá vnější a vnitřní pohled. Fyzika dál používá původní Physics Asset a kontrolu referenčních středů čtyř kol; jejich rozvor je 258 cm. Volant je statický. Podkres `Forest_Wind_Birdsong` se používá ve vizuální mapě, původní kroky zůstávají součástí herní stopy a dalších sedm nových klipů je importováno do zvukové knihovny. Praktický test kamery, skla, kolizí a mixu čeká na běh UE 5.9.0.
