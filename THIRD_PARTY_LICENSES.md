# Licence

- **DMR 5G, DMP 1G a Ortofoto ČR** © Zeměměřický úřad / ČÚZK, CC BY 4.0. Úpravy jsou výřez, reprojekce a převzorkování v rovině, odvození a enkódování výšek, modelování plášťů a kontrolní vizualizace. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [zásady služeb](https://geoportal.cuzk.gov.cz/Dokumenty/Podminky.pdf).
- **RÚIAN VFR** © Český úřad zeměměřický a katastrální, CC BY 4.0. Úpravy zahrnují výběr vrstev, ořez, transformaci a odvozenou geometrii plášťů. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [ČÚZK VFR](https://cuzk.gov.cz/vfr).
- **OpenStreetMap** © OpenStreetMap contributors, ODbL 1.0. Geodatabáze strancice_osm.gpkg a upravené prostorové linie surface_alignment_ue_cm.json zachovávají ODbL pro část odvozenou z OSM. Výškové hodnoty z ČÚZK mají současně CC BY 4.0. Při veřejném vydání uveď zdroje viditelně a podle použité kombinace a typu výstupu zkontroluj dostupnost podkladové OSM odvozené databáze. [ODbL 1.0](https://www.openstreetmap.org/copyright) · [atribuční zásady OSMF](https://osmfoundation.org/wiki/Attribution_Guidelines) · [produced work](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Produced_Work_-_Guideline).
- **ambientCG** Asphalt012 a Plaster001 pod CC0 1.0. Převzaté jsou tři neupravené JPG kanály z každé původní 1K sady. [Asphalt012](https://ambientcg.com/view?id=Asphalt012) · [Plaster001](https://ambientcg.com/view?id=Plaster001) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- **Vývojové nástroje** GDAL/OGR, NumPy, SciPy, Pillow, Matplotlib, Shapely, Blender a případně QGIS jsou samostatně instalované závislosti. Unreal Editor, BasicShapes a základní font enginu podléhají podmínkám Epic Games. [Podmínky Epic Games](https://www.unrealengine.com/eula/unreal).
- **Odvozená minimapa, povrchy a herní terén** mají autory stejných použitých datových vrstev jako zdroje uvedené výše. Ortofoto terénu je výřez a rasterizace pro vizuální materiál. Ve hře zachovej atribuci ČÚZK a OSM u minimapy a v menu.
- **Prototyp vozidla a motorová smyčka** vznikají v původním týmovém generátoru bez převzatého modelu nebo nahrávky. [Generátor](Tools/Blender/export_prototype_vehicle.py)

Atribuci zachovej v ukázkách, popisu geodat a herních poděkováních. Před veřejným vydáním hotové mapy zkontroluj konkrétní kombinaci databází a herních assetů.

## Vizuální podklady

- Fotografie Strančic z Wikimedia Commons od ŠJů a Palickap pod CC BY 4.0 jsou jednotlivě uvedené u budov. Slouží jako reference pro vlastní modelování. Pixely zdrojových snímků nejsou použité v texturách a fotky se do projektu nekopírují. [Jednotlivé záznamy](Geo/References/Facade/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- ambientCG Plaster001, RoofingTiles008 a PavingStones129 pod CC0 1.0. Z 2K zdrojových JPEG byly vytvořené PNG kanály. Konverze a verze v [materiálovém manifestu](Assets/Source/Materials/materials.json). [ambientCG](https://ambientcg.com/) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- Freesound 627062 od KaleidacousticsAudio, 856942 od artemditkovsky a 521588 od Fission9 pod CC0 1.0. Převzaty veřejné HQ MP3 náhledy, upravených devět PCM WAV eviduje [zvukový manifest](Assets/Source/Audio/audio.json). [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- Veřejné materiály školy a stavební firmy slouží k doložení historie a hmoty přístavby. Evidují se odkazy, bez redistribuce grafické předlohy. [Původ podkladů školy](Geo/References/Facade/14545942/references.json)

- **Vizuální integrace V0.4** zachovává atribuci souborů z vizuální dodávky. Ukázkový stereo podkres je nahrávka z Vielsalm v Belgii. Výstupní PCM16 se připravuje z verzovaného PCM24. Poloha mapované lavičky pochází z OSM, tři ostatní polohy jsou odhady na základě veřejných referencí. [Zvukový manifest](Assets/Source/Audio/audio.json) · [Mobiliář a zdrojové odkazy](Geo/References/Street/furniture_positions.json)

## Obyvatelé v dodávce Worku

Nativní zdroje, oděvy a animace byly vytvořeny pro tento projekt. Anatomie, UV, proporční tvary a výchozí váhy využívají základní umělecká data MakeHuman pod CC0 1.0 z revize `a8bc2d54ff0ac92e78ff71431b1023eda42bf482`. [Původ a otisky](Assets/Source/LivingWorld/People/source.json)
