# Předání pro Codex

Větev work/geodata-foundation obsahuje skutečný terén, vektory a referenční ortofoto Strančic. První výstup v UE má být kontrolní úroveň centra 500 × 500 m. Po ověření měřítka vytvoř sjízdný okruh přes Revoluční, Sokolskou a okolí náměstí s pěším přístupem k nádraží. Hlavní podmínka je správné prostorové zarovnání, podle kterého se budou stavět další části.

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

## První import v UE 5.7

1. V ověřené instalaci založ C++ projekt Windows pod Unreal/StranciceOpenWorld.uproject, pomocí C++ šablony s World Partition nebo vytvořením úrovně Open World. Ulož zvláštní level s názvem L_Strancice_GeoTest. Odstraň výchozí demo Landscape ze stejné testovací úrovně, aby její výsledky odrážely importovaný terén. Povol Python Editor Script Plugin pro import plášťů.
2. V Landscape > Manage > New > Import from File vyber Centrum_500m_UE16.png. Nastav čísla z tabulky, Rotation = 0 a Flip Y Axis vypnutý pro první pokus. Vyber jediný čtverec pro daný level. Široký výřez otestuj v oddělené úrovni, protože plochy centra a širokého území se překrývají.
3. Prověř význam pivotu podle skutečně vytvořených komponent v editoru. Pro import okolo středu použij souřadnice středu z tabulky. Pokud editor kotví import podle prvního vrcholu, použij severozápadní souřadnice. Ověř severozápadní a jihovýchodní rohy před ukládáním. Pro centrum je jihovýchodní roh (115 300, 129 300).
4. V Output Log spusť Python příkaz py s absolutní cestou k Tools/Unreal/import_shells.py. Skript před vložením ověřuje bounds každé skupiny s tolerancí 3 cm, pracuje se složkou /Game/Strancice/Geo/BuildingShells a vyhledává své existující aktory. Export je cílený na legacy FBX import a skupiny se kombinují po souborech. Případná chyba os, jednotek nebo importéru se projeví jako chybová hláška s očekávanými a zjištěnými hodnotami. Pro launchery se skladem mimo standardní složku použij proměnnou STRANCICE_GENERATED_ASSETS s absolutní cestou.
5. Ověř měřítko před přidáním hráče. Stanice OSM 24589182 je poblíž (90 190, 86 580) cm s DMR cca 409,62 m Bpv, tedy Z −1 538 cm. Kontrolní bod uvnitř náměstí je (93 700, 96 800) cm s DMR cca 413,56 m Bpv, tedy Z −1 144 cm. Třetí kontrolu udělej překryvem obrysu sokolovny s ortofotem podle RÚIAN 14544661. Mapa je zobrazená severem nahoru. Dokumentace importu v Epic. [Landscape guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine?application_version=5.7) · [import výškových map](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-and-exporting-landscape-heightmaps-in-unreal-engine?application_version=5.7).
6. Přidej přejezdové spline a pěší hrany z profilů. Body points_cm jsou seřazené podle původní čáry, přibližně po 4 m. OSM vlastnosti bridge, tunnel, layer, oneway, access, surface, maxspeed, width a lanes zůstávají u konkrétních tras, pokud byly ve zdroji. Větvící body porovnej se zdrojovou topologií. Niveleta v souboru je vzorkovaný terén pod osou, proto výšky mostů, schodů a podchodů zpracuj podle referencí.
7. Pro ověřené budovy přidej zvláštní kolize a fasádní model. Pláště jsou půdorysné prototypy a editorový skript je vkládá s vypnutou kolizí. Vytvoř fyzikální kolize a test rampy až po kalibraci povrchů. U materiálů použij sRGB pro Color, režim Normal Map pro NormalDX a lineární Roughness. Asfalt a omítka jsou výchozí PBR sady.
8. Ověř průchod hráče od náměstí k nádraží, přepnutí kamery a jeden okruh autem. Teprve podle výsledku rozšiřuj detaily, HLOD, Nanite, Lumen a PCG.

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

Vydej commit s projektovým souborem, testovací úrovní, logem editorového importu, porovnáním kontrolních bodů a alespoň jedním screenshotem. Uveď skutečnou verzi UE a spot kontrolu os FBX. První Windows balík publikuj až po ověření průchodu úrovní a startu mimo editor. Chybějící údaje a přesnost plášťů jsou popsané v [DATA_SOURCES.md](DATA_SOURCES.md) a [ASSET_MANIFEST.md](ASSET_MANIFEST.md).
