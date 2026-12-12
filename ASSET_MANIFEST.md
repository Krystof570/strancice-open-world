# Inventář podkladů

| Výstup | Umístění | Původ a stav |
|---|---|---|
| Terén širokého výřezu + centra | Geo/Processed/*_Bpv.tif, *_UE16.png, *_UE16.r16 | DMR 5G, CC BY 4.0. Dva samostatné velikostní výřezy ze stejného zdroje |
| Geometrie a reference | Geo/Processed/*.gpkg, aoi_*.geojson, Centrum_ortofoto_CUZK.tif | RÚIAN ČÚZK, OSM a Ortofoto ČR. Licence v [přehledu](THIRD_PARTY_LICENSES.md) |
| Křivky pro silnice, cesty a koleje | Geo/Processed/surface_alignment_ue_cm.json | 384 profilů v UE centimetrech. Výška je DMR 5G pod osou. Atributy vrstvy, mostu a tunelu zachovány, vlastní vzdušné i podzemní nivelety potřebují doplnit. |
| Inventář plášťů | Geo/Processed/building_shells.json | 171 samostatných objektů, jejich půdorysy, odhady a metody. RÚIAN a DMR/DMP, CC BY 4.0. Přehled případů bez potvrzené výšky je přímo ve strojových datech. |
| Sokolovna | Assets/Generated/Sokolovna.fbx | A, individuální půdorys RÚIAN, ověření proti OSM a ortofotu. DMP–DMR odhad 8,282 m a odhad povrchu střechy. Barva a fasádní detaily jsou pracovní. |
| Obecní úřad, pošta a knihovna | Assets/Generated/Obecni_Urad.fbx | A, společný skutečný půdorys. DMP–DMR odhad 8,361 m a odhad povrchu střechy. Fasáda čeká na podklady z ulice. |
| ZŠ Emila Kolbena | Assets/Generated/ZS_Emila_Kolbena.fbx | A, potvrzený půdorys. Výška 12,55 m je odvozena podlažním odhadem. DMP nestačil spolehlivě pokrýt současný objekt. |
| Ostatní budovy centra | Assets/Generated/Centrum_*.fbx | B, 16 prostorových FBX skupin a individuální pláště, kódy podlaží, materiálová ID, UV. Barvy v exportu jsou pracovní odstíny. |
| Editovatelná scéna a otevřený formát | Assets/Generated/Strancice_Centrum.blend, Strancice_Centrum.glb | 171 plášťů o metrické velikosti, individuálně editovatelných v Blenderu |
| Asfalt 012 a Omítka 001 | Assets/Materials/*/*_1K-JPG_*.jpg | ambientCG, CC0. Originální Color, NormalDX a Roughness v 1 024². Vstupy pro materiály silnic a budov. Barevnost plášťů vychází z pracovních odstínů. |
| Kontrolní mapa | Geo/References/Strancice_kontrola_mapy.png | DMR, RÚIAN, OSM a ortofoto s atribucí. Technické srovnání. |

| Detailní a široká úroveň | Unreal/Source/StranciceOpenWorldEditor | Editorový příkaz generuje dva samostatné Landscape z R16. Editorové výstupy vzniknou při lokální přípravě. |
| Hranice, povrchy komunikací a síť | Tools/Unreal/prepare_world.py, Tools/Blender/export_road_meshes.py | Generace z OSM, DMR a ořezu plášťů RÚIAN. Rozlišuje skutečnou střednici a odhad šířky či výšky povrchu. |
| Minimapa | Tools/Unreal/prepare_world.py | Sever nahoře, detail 500 × 500 m. Zdrojová kresba využívá geodata se zachováním atribuce. |
| Pracovní materiál terénu centra | Tools/Unreal/dress_terrain.py | Makrostruktura z ortofota se správnou georeferencí. Jemné barevné, drsnostní a normálové složky se generují v 256² a opakují každé 2 m. Ortofoto 2 000² se převzorkuje do 2 048² pro mipmapy. Ortofoto obsahuje střechy a zachycené stíny. |
| Prototyp osobního automobilu | Tools/Blender/export_prototype_vehicle.py | Originální fiktivní hatchback 4,28 m se skeletálním exportem. Jeden kořen podvozku a čtyři kosti kol. |
| Šablona auta | `/Game/Strancice/Vehicles/BP_StrancicePrototype` | Dávkově vytvořený Blueprint odvozený od C++ podvozku. Slouží jako editovatelná šablona pro první osobní auto. |
| Smyčka prototypového motoru | Tools/Blender/export_prototype_vehicle.py | Vlastní syntéza WAV, mono 44,1 kHz, základ 900 ot./min. Import a zvuk ve hře čekají na ověření. |
| Pracovní postava | Unreal/Source/StranciceOpenWorld | Článkovaný model z interních geometrických tvarů UE s procedurálním pohybem. Vlastní rig a finální animace čekají na podklady. |

Kategorie C zůstává dostupná jako půdorysy v širší oblasti. Reprezentativní fasády, věrný exteriér nádraží, vegetace a veřejné prvky ve výšce očí mají podmínky převzetí v [zadání pro Work](WORK_REQUESTS.md). Platnost kolizí a správné rozměry importu potvrď na skutečné mapě podle [testovací zprávy](TEST_REPORT.md).

## Přidané vizuální podklady

| Podklad | Umístění | Pracovní stav |
|---|---|---|
| 7 veřejně viditelných exteriérů | [Landmarks](Assets/Source/Landmarks/) | Jednotlivé .blend, FBX a kotvy v cm. Půdorysy RÚIAN jsou doložené, výšky a jednotlivé prvky mají metodu v asset.json. |
| Referenční pohledy z ulice | [Facade](Geo/References/Facade/) a [Street](Geo/References/Street/) | CC BY 4.0 kamera, její odhadovaná orientace, evidence a přípustné zdrojové odkazy |
| 8 architektonických modulů | [Architecture](Assets/Source/Architecture/) | Editovatelná složka Blender kolekcí, jednotlivá FBX, katalog a montážní pivot |
| 6 kusů veřejného mobiliáře | [Furniture](Assets/Source/Furniture/) | Lavička, betonový květináč, kuželová lampa, sloupek, stojan a odpadkový koš. Některé další detaily a umístění čekají na potvrzení. |
| 2 listnaté stromy a tráva | [Vegetation](Assets/Source/Vegetation/) | Pata kmene, dvě LOD na strom, UV listového atlasu, 8 mapových kotev |
| 3 sady materiálů + list a lak | [Materials](Assets/Source/Materials/) | 2K omítka, střešní krytina a dlažba. K tomu originální 1K listový atlas s alfou a autolak. |
| Lípa 1.6 | [Lipa_16](Assets/Source/Vehicles/Lipa_16) | Fiktivní vůz, editovatelný exteriér, skeletal FBX se stejnou kostrou kol jako prototyp, geometricky ověřený v Blenderu |
| Podkres a kroky | [Audio](Assets/Source/Audio/) | Stereo smyčka a osm mono kroků, PCM WAV 48 kHz/24 bit, ze skutečných CC0 nahrávek |

Konkrétní původ, datum pořízení, autorství, licence, změny a odhady jsou vedle assetu v JSON. [Technické převzetí](VISUAL_HANDOFF.md)

## Rozšíření prostředí V0.4.2

| Výstup | Umístění | Vlastnosti |
|---|---|---|
| Silnice, koleje a nástupiště | [Infrastructure](Assets/Source/Environment/Infrastructure/) | Tři georeferencované scény .blend a FBX. Vozovkové vrstvy sedí na původním TIN, nástupiště mají doložený půdorys a pracovní relativní výšku. |
| Silniční a obecní moduly | [Infrastructure/Kit](Assets/Source/Environment/Infrastructure/Kit/) | 23 samostatných FBX a editovatelná montáž včetně zastávky, vybavení nástupišť, lávky, sloupů, osvětlení, značek, kanalizace a opěrné zdi. Katalog uvádí rozměry, pivoty a materiály. |
| Okolní zástavba | [Residential](Assets/Source/Environment/Residential/) | 12 různých typologií a 12 skutečných půdorysů. Okna, dveře, ostění, střecha a odvodnění jsou editovatelná geometrie. |
| Dřeviny a podrost | [Vegetation](Assets/Source/Environment/Vegetation/) | Sedm modelů stromů po dvou LOD, sedm modelů podrostu a povrchových detailů. |
| Vozy a kabina | [Vehicles](Assets/Source/Environment/Vehicles/) | Kabina Lípy, čtyři výplně dveří, volant, řidičova kotva, zdrojový shader tenkého skla. Čelní vůz Vltava s oddělenými podvozky, dvojkolími a dveřmi. |
| Fotomateriály | [Materials](Assets/Source/Environment/Materials/) | Čtyři sady 2K PNG CC0, každá obsahuje sRGB Color, lineární Roughness a NormalGL. Další povrchy používají starší materiály nebo vlastní shaderové konstanty. |
| Zvukové podklady | [Audio](Assets/Source/Environment/Audio/) | PCM WAV, 48 kHz, 24 bitů. Skutečné obecné nahrávky s evidencí autora, licence, místa, délky a zamýšleného použití. |
| Kotvy, zdroje, kontroly a rendery | [Geo/Environment](Geo/Environment/) | GeoJSON v EPSG:25833, katalog licencí a shrnutí automatických kontrol. Pohledy chodce, řidiče, z dronu a studiové záběry. |

Původní kolekce `Assets/Source/Furniture` obsahuje veřejné prvky, které lze použít společně s novými moduly. [Podmínky importu](ENVIRONMENT_HANDOFF.md)

## V0.4.3 · Complete World

- [Scéna, skripty a metadata](Geo/CompleteWorld/README.md) spojují stávající geografii s 19 náhradami detailních fasád. Odvozené pláště a dlažba používají RÚIAN a ortofoto ČÚZK. Původní editovatelné modely mají vlastní licence a katalogy v této kapitole.
- [Tři statické FBX](Geo/CompleteWorld/SquareFBX/placement.json) obsahují sever, východ a jih náměstí s původní metrickou kotvou a vizuálním doplněním. Zachovávají vizuální referenční status staveb z V0.4.1.
- [Rig hráče](Geo/CompleteWorld/Player/rig.json) a [osm WAV Lípy](Geo/CompleteWorld/LipaAudio/audio.json) jsou originální prototypy projektu bez externích vzorků. Retarget, zvukové míchání a herní nasazení čekají na ověření.
