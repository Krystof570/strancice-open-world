# Strančice 1:1 · V0.4.3

Jeden editovatelný svět Blenderu obsahuje centrum 500 × 500 m uvnitř výřezu 2 016 × 2 016 m. Původní Blender scény, herní zdroje, geodata a importní kotvy zůstávají v repozitáři. Výsledný .blend obsahuje lokální objekty, kolekce a sdílené modely vegetace. PBR mapy odkazují na existující soubory v `Assets/Source`.

## Otevření

Spusť z kořene klonu větve `work/complete-world`:

```powershell
python Tools/Blender/CompleteWorld/package_scene.py
```

Otevři `Geo/CompleteWorld/Strancice_Complete_World.blend` v Blenderu 4.3.2 nebo novějším. Skript ověří každý z dvanácti dílů i SHA-256 složeného souboru. Kvůli relativním texturám ponech scénu v této složce. V panelu kolekcí lze samostatně skrýt terén, komunikace, nádraží, budovy, mobiliář, vegetaci a vozidla. Modely stromů sdílejí geometrii. Pro jedinečné úpravy instance použij v Blenderu **Make Instances Real**. Kamery se jmenují Pedestrian, Driver, Station, Aerial a World. [Galerie renderů](Previews)

## Rozsah a původ

| Vrstva | Podklady a přesnost |
|---|---|
| Terén | Výškové mapy ČÚZK DMP 1G a DMR 5G z existujícího snapshotu. Krok sestavy přibližně 1,98 m v centru a maximálně 8 m v okolí. Dvacetimetrový přechod uvnitř centra srovnává rozdíl dvou rastrů. |
| Zástavba | 959 identit z RÚIAN. Sedm veřejných modelů a dvanáct detailních domů z V0.4.2. Vnější pláště mají mapovaný půdorys a odvozenou výšku, typ střechy a fasádu. Dlažba náměstí je přibližná obkresba z ortofota ČÚZK. |
| Komunikace a nádraží | OSM a původní silniční detaily V0.4.2. Kolejový svršek, dvě nástupiště, lávka, přístřešky a vybavení z existujících editovatelných modelů. Nivelety nástupišť, mostů a podchodů vyžadují zaměření. Vynechané úseky s mimoúrovňovým nebo omezeným přístupem uvádí GIS audit. |
| Zeleň | OSM body a plochy lesa a sadů, odhady poloh z ortofota a původní druhové šablony. V centru se z barevné a stínové struktury ortofota odvodilo 362 kandidátů korun. Prostorová maska vyřazuje kandidáty v komunikacích, na půdorysech a u kolejí. Druhy stromů a jednotlivé kmeny u odhadů vyžadují kontrolu na místě. |
| Vozidla | Původní Lípa 1.6 s kabinou a rigem kola, Vltava stojí na modelované koleji. Hráč sleduje samostatný skelet. Osm smyček Lípy je původní syntetický prototyp. |

Horizontální CRS je EPSG:25833 s výškou Bpv EPSG:8357. Počátek je E 475 997 m, N 5 533 933 m, H 425 m. Blender X je východ, Y sever, Z vzhůru. UE se stejným počátkem má osu Y obráceně a používá centimetry. Odkazy na zdroje, verze, licence a atribuci jsou v [DATA_SOURCES.md](../../DATA_SOURCES.md), [geodatovém manifestu](../Processed/geodata_manifest.json), [podkladech V0.4.2](../Environment/sources.json) a [THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md). Data ČÚZK jsou CC BY 4.0 a mapové vrstvy © OpenStreetMap contributors pod ODbL 1.0.

## Reprodukce a ověření

Použij Python s NumPy, SciPy, Pillow a Shapely 2.1 s GEOS 3.10+ a Blender 4.3.2. Hotový snapshot je součástí tohoto adresáře.

```powershell
python Tools/Blender/CompleteWorld/prepare_scene.py
blender -b --python-exit-code 1 --python Tools/Blender/CompleteWorld/assemble_scene.py
blender -b Geo/CompleteWorld/Strancice_Complete_World.blend --python-exit-code 1 --python Tools/Blender/CompleteWorld/review_scene.py -- --out Geo/CompleteWorld --audit
blender -b Geo/CompleteWorld/Strancice_Complete_World.blend --python-exit-code 1 --python Tools/Blender/CompleteWorld/review_scene.py -- --out Geo/CompleteWorld/Previews --samples 48 --scale 90 --render Pedestrian Driver Station Aerial World
blender -b Geo/CompleteWorld/Strancice_Complete_World.blend --python-exit-code 1 --python Tools/Blender/CompleteWorld/export_review_fbx.py -- --out Geo/CompleteWorld/SquareFBX
blender -b --python-exit-code 1 --python Tools/Blender/CompleteWorld/player_rig.py -- --out Geo/CompleteWorld/Player
python Tools/Blender/CompleteWorld/vehicle_audio.py --out Geo/CompleteWorld/LipaAudio
```

U distribuovaných renderů bylo lokálně přístupných 16 původních barevných a drsnostních textur. Sedm normal map se v tomto prostředí nahradilo reprodukovaným náhledem odvozeným z odpovídajících map drsnosti. Blender soubor používá odkazy na původní normal mapy ze standardního klonu a žádné náhradní mapy se neukládají do repozitáře.

## Předání do UE 5.9.0

Pro kontrolu importuj tři objekty z `SquareFBX` do složky pro vizuální kopii úrovně. Každý FBX má lokální pivot a samostatnou metrickou kotvu v [placement.json](SquareFBX/placement.json). Přiřaď materiály ze stávajícího projektu. Vizuální modely nepřebírají kolize, jízdní nastavení a logiku původní úrovně. V návaznosti na existující projekt nejdřív porovnej pozice s R16 Landscape a prověř skryté náhradní pláště, kolize a sjízdnost.

Player FBX je samostatný prototyp pro retarget v IK Rig. WAV lze samostatně importovat jako Sound Waves. Pro UE jsou připravené soubory, kotvy a vstupní skript. Kompilace, import, profil výkonu a balení hry na Windows čekají na kontrolu.

## Integrace ve větvi Codexu

Plný Windows automat rekonstruuje ověřený Blender soubor vedle geodat, exportuje lokální FBX a v `Unreal/Saved/Strancice/CompleteWorld/world.json` eviduje pivota a vrstvy. Přehled zachovává samostatný plochý index 959 RÚIAN identit a sestavuje geometrii do buněk po 128 m. Terén používá původních 16 navazujících dlaždic Blenderu včetně vrcholové barvy landcoveru, protože nahrazení jediným širokým rastrem by změnilo výšky a šev centra. Pro náhradu náměstí se používají tři přiložené FBX místo stejné viditelné geometrie ze sjednoceného souboru. Původní skupiny detailních kolizních plášťů zůstávají samostatné a neviditelné. Kolize terénu, drapovaných komunikací a odlehlých plášťů se připravují z příslušných vrstev. Koleje, nástupiště, lávka, Vltava, voda a vizuální FBX náměstí se umisťují bez nových kolizí.

Ve široké mapě se vegetace sestavuje ze 14 šablon do 438 hierarchických instancovaných skupin. Pro jednotlivé buňky zůstává zachováno 5 985 lokálních transformací. World Partition se zapne v samostatném kroku po uložení importu. Odlehčené centrum vynechává kompletní mapu i její vizuální aktiva. [Návod pro Windows](../../BUILD_WINDOWS.md)

Rig hráče používá 23 kostí. Příprava uloží deset řetězců, kořen retargetingu `pelvis` a při dostupném editorovém API připraví `IK_Strancice_Player`. V IK Retargeteru přiřaď řetězce ke zvolenému zdrojovému IK Rigu a zkontroluj referenční pózu, lokální směr +X, kontakt chodidel, krok a rotaci páteře. Dodávka neobsahuje ověřené herní animační klipy. Až budou připravené ověřené animace, ulož Animation Blueprint jako `/Game/Strancice/CompleteWorld/Player/ABP_StrancicePlayer` a zopakuj import. Bez něj se hráč dál zobrazuje původní procedurální postavou.

Ve široké mapě se osm smyček Lípy ukládá jako mono PCM16 Sound Waves. Čtyři venkovní vrstvy pracují s otáčkami, kabinová podle kamery a tři druhy pneumatik podle rychlosti a označení povrchu. Mokrá vrstva vyžaduje povrch s tagem `StranciceSurface.Wet`. Scéna žádný nepotvrzený mokrý povrch automaticky neoznačuje. Všech osm smyček je syntetických. Ovládání, Physics Asset a geometrie kol zůstávají ze stávající herní implementace.
