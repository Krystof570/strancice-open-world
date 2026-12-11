# Předání vizuálních podkladů do Unreal Engine 5.7

Balík vychází z commitu 9dbf688b580c413e93741620a409b538e38f4c18 na codex/first-playable. Přidává editovatelné modely a média. Referenční data a zdrojové soubory hry zůstávají ve stejné revizi geodat a mechanik. Stav jednotlivých prvků evidují strojové manifesty a [původní zadání](WORK_REQUESTS.md).

## Budovy a původ

| Objekt | Složka | Doklad a omezení |
|---|---|---|
| Nádraží | [Station](Assets/Source/Landmarks/Station) | Půdorys RÚIAN 14544679, uliční a nástupištní pohledy z roku 2015. Rozlišené fasády, omítka a kamenické ostění, štíty a přístřešky. Výšky říms, hřebene a prahů jsou proporční odhady. |
| Sokolovna | [14544661](Assets/Source/Landmarks/14544661) | Průčelí, schodiště, dlouhá boční okna a nízká korunní římsa podle snímků z roku 2026. Schody s madly jsou oddělené. |
| Obecní dům | [14548020](Assets/Source/Landmarks/14548020) | Polygonální tašková věž, střešní okna, prosklené dřevěné stěny a zavětrování podle obrazových podkladů z let 2015 a 2026. Proporce vedlejších křídel jsou odvozené. |
| ZŠ Emila Kolbena | [14545942](Assets/Source/Landmarks/14545942) | Starší křídlo a ploché střechy přístaveb, pásy fotovoltaiky podle ortofota. Fasády a rozmístění jednotlivých oken částečně odvozené. |
| Tři bloky náměstí | [Sever](Assets/Source/Landmarks/27498506), [východ](Assets/Source/Landmarks/26715023), [jih](Assets/Source/Landmarks/26715031) | Arkády, balkony, parapety, omítky a zaoblené štíty podle veřejných pohledů z roku 2026. Přiřazení jednotlivých os oken zůstává pracovní. |

Každý asset má .blend, FBX a asset.json s RÚIAN ID, osami, metrickými rozměry, přesností podkladů a anchor_ue_cm. Geo/References/Facade obsahuje sedm inventářů snímků a footprints.json s neměněnými polygony v lokálních metrech. Geo/References/Street/camera_stations.geojson je projektovaný GeoJSON v EPSG:25833 s výslovně uvedeným CRS. Souřadnice pocházejí z metadat Commons nebo z vizuálního odhadu. Pro webové nástroje s požadavkem na RFC 7946 nejprve reprojektuj do EPSG:4326. Fotografie jsou odkazované s autorem a licencí. Herní textury neobsahují jejich pixely. Stěny jsou v měřítku 1:1, ale užití odhadů výšek je uvedené u každé budovy.

## Import do kontrolní kopie úrovně

1. Stávající Landscape a střednice ponech ve stejných souřadnicích. Založ kontrolní kopii L_Strancice_GeoTest. Použij složku pro vizuální import, například /Game/Strancice/Visual/Landmarks. Soubory umísťuj jednotlivě podle hodnot anchor_ue_cm, s rotací 0 a aktorovým měřítkem 1. Detaily a přílohy sdílejí pivot hlavního modelu.
2. U statických FBX ověř metrický převod legacy importu z Codexu. Blender Z vede nahoru, X na východ, Y na sever. UE Z vede nahoru, X na východ, Y na jih. V projektu jsou jednotky UE centimetrové. V asset.json jsou blender_bounds_m, numericky ověřené po zpětném importu v Blenderu. Porovnej rozsah v UE podle X = 100 × X_blender, Y = −100 × Y_blender, Z = 100 × Z_blender. Přičti actor anchor až při kontrole ve světě. Schodiště, kola a modulární díly si zachovají nezávislé pivoty.
3. Pro souběžný náhled zhotov inventář pozadí bez sedmi nahrazovaných objektů. Původní pláště jsou v některých skupinách společně s jinými domy. Pro oddělené vizuální vyzkoušení nech současné herní kolize a vypni vykreslení původních skupin, které nahrazuješ. Když importuješ všech 164 přepočtených plášťů, skryj vykreslení všech původních plášťů. Nové exporty nemají měnit stav gameplay kolizí. K dispozici je filtr, který vynechá pouze příslušná RÚIAN ID a zachová 164 ostatních.
4. Výstupy CollisionGuide slouží jako samostatná kontrolní obálka. Její obvodové stěny jsou hrubé, nepřebírají se automaticky pro průchod nebo fyziku. Výšku vstupních prahů ověř přes terén. Schodiště, přístřešky a nivelety nástupišť prověř odděleně podle skutečného zaměření.
5. Textury pro Color importuj jako sRGB. Roughness nastav lineárně, NormalGL nastav jako normal map s obráceným zeleným kanálem pro DirectX v UE. Pro Barevnost použij barevné varianty ze SWATCHES v Tools/Blender/Visual/mesh.py. Mapované metrické UV už používají periodu 2,00 m u omítky, 3,20 m u střešní krytiny a 2,05 m u dlažby. Listy importuj jako Masked, Two Sided Foliage s alpha maskou; lehký WPO vítr vyžaduje editorové nastavení. Dostupná LOD0 a LOD1 přiřaď po importu pro každou variantu stromu.
6. Přidej mobiliář podle katalogových pivotů u země. Polohy ověř referenčními pohledy. Stromy načti z [poloh](Geo/References/Vegetation/positions.geojson). Jeden kmen je bod OSM, zbývající polohy jsou odhady středu viditelné koruny. Rozměry jsou v metrech a druhy neurčené. Uvedené Bpv báze odpovídají výškopisu.

    python Tools/Blender/Visual/stage_background.py --output /tmp/strancice-visual/building_shells.json
    blender -b --python-exit-code 1 --python Tools/Blender/export_shells.py -- --shells /tmp/strancice-visual/building_shells.json --output /tmp/strancice-visual/background

Cesty v ukázce jsou pro shell Linuxu. Ve Windows použij zapisovatelnou dočasnou cestu v PowerShellu. Výstup patří do kontrolní úrovně, kde lze nejdřív porovnat vizuální zarovnání.

## Vůz Lípa 1.6

[Editovatelný vůz, skeletal FBX a metadata](Assets/Source/Vehicles/Lipa_16) používají stejný kořen chassis, čtyři názvy a osy kol jako prototyp na codex/first-playable. Rozvor je 2,58 m, oba rozchody 1,58 m, poloměr 0,324 m, šířka pneumatiky 0,212 m a referenční hmotnost ve stávající konfiguraci 1 230 kg. Složka obsahuje lokální kotevní body i očekávané převody do UE.

Importuj do nové složky /Game/Strancice/Visual/Vehicles jako samostatný Skeletal Mesh. Nejdřív prověř Skeleton Tree a referenční body kostí, potom Physics Asset a čtyři dosedy. V dočasné testovací úrovni zkontroluj rotaci kol, propružení, přední zatáčení a průchodnost podběhů. Nastavení jízdní fyziky, GetMesh ani soft reference stávajícího vozu se v této iteraci neměnily. Exteriérové tmavé zasklení je určené pro pohled zvenku. Interiér není součástí tohoto assetu.

## Zvuky

[Manifest](Assets/Source/Audio/audio.json) popisuje 16sekundový stereo denní podkres pro obec a čtyři varianty kroků pro asfalt i štěrk. Soubory jsou PCM WAV 48 kHz/24 bit. Podkres míchej jako stereo smyčku bez bodové attenuace. Kroky mají mono a předpokládanou referenční vzdálenost 0,3–1,5 m. Tři předlohy jsou skutečné CC0 nahrávky. Podkres pochází z evropského venkova mimo Strančice, vstupem byly veřejné HQ MP3 náhledy. Interpretační srovnání v úrovni a mix v UE čekají.

## Reprodukce

Z kořene repozitáře. Stávající zpracované geosoubory zůstávají vstupem. Použij Python s GDAL, SciPy, NumPy a Pillow, Blender 4.3.2 a FFmpeg.

    python Tools/Blender/Visual/geo_inputs.py
    python Tools/Blender/Visual/references.py
    python Tools/Blender/Visual/prepare_materials.py
    python Tools/Blender/Visual/prepare_audio.py --cache /tmp/strancice-visual/audio/
    blender -b --python-exit-code 1 --python Tools/Blender/Visual/build_assets.py
    blender -b --python-exit-code 1 --python Tools/Blender/Visual/verify_assets.py
    python Tools/Blender/Visual/verify_delivery.py

Při otevření .blend přesuň celou strukturu Assets/Source pohromadě. Materiály se načítají relativními cestami. Hodnoty podkladů, kvalita a neověřené kroky jsou v [testovací zprávě](TEST_REPORT.md).

Konkrétní binární soubory tohoto snímku jsou verzované přímo v Gitu, protože pro tuto pracovní větev byl dostupný ověřený přenos GitHub objektů bez LFS přihlašování. Assets/Source/.gitattributes přepisuje filtr jen pro výslovně vyjmenované soubory. Pravidla repozitáře pro nové velké podklady a Unreal balíčky tím zůstávají použitelná.
