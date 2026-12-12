# Strančice Open World V0.4.2

Větev `work/environment-expansion` vychází z `work/visual-quality` na `8857fcdde646d1e857df37bab84dd3d6cdd74ac2`. Tento balík obsahuje vizuální zdroje pro UE 5.7. Herní implementace, kostra vozidla, fyzika a stávající kolizní podklady se převezmou ze základní větve.

## Souřadnice a import

- Světový počátek je `E=475997 m`, `N=5533933 m` v EPSG:25833, `Z=425 m Bpv` v EPSG:8357. V UE platí `X=100*(E−475997)`, `Y=100*(5533933−N)`, `Z=100*(Bpv−425)`. Blender používá metry, jeho lokální Y ukazuje opačným směrem než UE. Pozice v `*_ue_cm` jsou už převedené.
- Importuj FBX jako **Static Mesh**, se změnou měřítka `1`, rotací importu `(0,0,0)`, zapnutou konverzí scény a jejích jednotek. Zachovej vlastní normály, dopočítej tangenty v MikkTSpace, použij `Combine Meshes` pro jeden celek v rámci daného FBX. Ulož bez automatického vytváření materiálů a kolizí. Vypni dodatečné přepnutí přední osy a ověř jednu známou obálku a orientaci v mapě před dávkovým importem. [Nastavení FBX v UE 5.7](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/FbxStaticMeshImportData?application_version=5.7)
- Jako samostatnou polohu instance používej `anchor_ue_cm`, `pivot_ue_cm` nebo `position_ue_cm` z katalogu podle typu. Osazení ve sbírkových `.blend` souborech slouží náhledům. FBX jednotlivých modulů vychází z jejich lokálního počátku. `placements.geojson` je v EPSG:25833 v metrech a při importu se řídí polem `properties.kind`. Pracovní geometrie rail má úmyslně nevyplněné absolutní Z.
- Materiálům přiřaď nové mapy podle názvu slotu a [katalogu textur](Assets/Source/Environment/Materials/materials.json). `Color` importuj v sRGB, `Roughness` lineárně, `NormalGL` jako Normalmap s vypnutým sRGB a jednou převrať zelený kanál při převodu OpenGL → DirectX. Materiálové uzly Blenderu se do FBX nepřenášejí. Rozložení UV odpovídá opakování přibližně 3 m (asfalt a beton), 2,25 m (štěrk) a 1 m (kůra). `RepairDark`, `RepairFaded` a značení používají společné asfaltové mapy s vlastním přebarvením nebo příměsí. [Import textur v UE 5.7](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-import-reference-in-unreal-engine?application_version=5.7)

## Osazení

| Část | Soubory a integrace |
|---|---|
| Silnice | `Infrastructure/Centre_Road_Visual.fbx` v `[90000,92400,-1200]` cm jako samostatná vizuální vrstva, `NoCollision`. Poloha značení je vyhodnocená podle trojúhelníků zdrojového povrchu. Poklopy a mříže instancuj z `road_accessory_instances` podle polohy, `yaw_ue_deg` a normály. Výměnu původního asfaltového materiálu prováděj na stávajícím povrchu. Původní síť a kolize řídí jízdu. |
| Stanice | `Infrastructure/Station_Track.fbx` a `Station_Platform.fbx` sdílejí XY `[90000,86300]` cm. `-1526,05 cm` je zástupná výška sestavy v náhledech, dopočtená z terénu. `station_candidates` obsahuje pracovní umístění přístupů, lávky, přístřešku a vybavení. Geometrii nástupiště pro průchod nebo fyziku lze převzít po zaměření hran, kolejí a schodišť. |
| Domy | Každý `Residential/House_<id_RÚIAN>_<typ>.fbx` má identitu a kotvu v `asset_catalog.json`. Přiřaď jej jako vzhled ke shodnému ID v `building_shells.json` a odděl viditelnost původního pláště od jeho jednoduché kolize. Půdorysy jsou naměřené podklady, osazení oken, výšky a tvary střech jsou kvalifikované odhady. |
| Vegetace | Importuj `Vegetation/*_LOD0.fbx` jako výchozí mesh a `*_LOD1.fbx` ručně jako první LOD. Listové a jehličnaté materiály musí být **Two Sided**. Použij HISM nebo PCG. Nejdřív umísti existující bod OSM, druh stromu zůstává neznámý. Kandidátní zeleň z GeoJSON použij až po kontrole průchodu, ploch a pohledů. Na ostatních plochách používej variace měřítka a natočení uvedené v katalogu. |
| Lípa 1.6 | `Vehicles/Lipa_16_Cabin/` připoj k `chassis` stávajícího `../Lipa_16/SK_Lipa_16.fbx`. Vyměň jen materiálový slot `GlassDark` na exteriéru za tenké průhledné sklo podle `DriverGlass` ze zdrojového `.blend`. Čtyři výplně dveří a volant mají samostatné lokální pivoty. Kamera řidiče je `[5.5,-36.5,120.4]` cm vůči podvozku s pohledem do `+X`. |
| Vltava | Importuj `Vehicles/EMU_Vltava/` jako čelní vůz s počátkem ve výšce temene kolejnice, rozchod `143,5 cm`. `pivot_ue_cm` skládá skříň, dva podvozky, čtyři dvojkolí a čtyři díly dveří. Ve zdroji je pantograf ve sklopeném stavu. Pohyb a příslušné animace čekají na implementaci. |
| Audio | `Audio/audio.json` uvádí knihovní WAV, kanály, délku, zdroj, původ a smyčky. Pro smyčky použij klasický Sound Wave a scénový podkres. Mono sekvence kroků, dveří a železničního průjezdu jsou vhodné pro prostorový zvuk. Dveřní nahrávka zahrnuje otevření i zavření, konkrétní události vyber ve zvukovém editoru. |

Všechny relativní cesty v tabulce uvnitř balíku vycházejí z `Assets/Source/Environment`. U staveb, kolejí, nástupišť a opěrných stěn ověř Nanite po importu v cílové scéně. Pro průhledné prvky použij oddělené části či sloty podle chování zvoleného materiálu. U stromů začni uvedenými LOD. Žádné exportované komponenty nejsou gameplay kolize. Před případnou výměnou kolizí je ověř v izolované mapě.

## Ověření a reprodukce

```bash
python Tools/Unreal/prepare_world.py --output Saved/EnvironmentCodexGeo
python Tools/Blender/Environment/prepare_geo.py --codex-geo Saved/EnvironmentCodexGeo --plan Saved/environment_plan.json
python Tools/Blender/Environment/verify_geo.py --base . --codex-geo Saved/EnvironmentCodexGeo --plan Saved/environment_plan.json
blender -b --python-exit-code 1 --python Tools/Blender/Environment/build_environment.py -- --plan Saved/environment_plan.json
blender -b --python-exit-code 1 --python Tools/Blender/Environment/verify_exports.py
blender -b --python-exit-code 1 --python Tools/Blender/Environment/render_environment.py -- --plan Saved/environment_plan.json --out Saved/EnvironmentPreviews --case Pedestrian Driver Station Station_Concourse Aerial cabin train flora
python Tools/Blender/Environment/verify_media.py
```

GIS část používá balíčky uložené v `Geo/Processed`, Shapely 2.1 s GEOS 3.10+ pro omezenou triangulaci a stejné závislosti NumPy/GDAL jako `prepare_world.py`. Blender 4.3.2 načítá komponenty z `Tools/Blender/Visual` a sdílené projektové textury z `Assets/Source/Materials`. Získání a převod veřejných podkladů je volitelné pro běžný import, dodané soubory už jsou v repozitáři. Reprodukční skript `prepare_media.py --cache Saved/EnvironmentMedia` vyžaduje NumPy, Pillow, FFmpeg a dostupnost veřejných zdrojů. Ověření WAV dále používá FFprobe.

Kontrolní přehled je v [testovací zprávě](TEST_REPORT.md). K hotovým podkladům patří [zdroje a licence](Geo/Environment/sources.json), [katalog aktiv](ASSET_MANIFEST.md) a [rendery Blenderu](Geo/Environment/Previews/).

Potvrzené jsou geografické půdorysy, osy kolejí a kontrola návaznosti silničních povrchů. Detail ulic zůstává místy pracovní, včetně přesných rozměrů dlažby, značení, odhadované zeleně a části soukromých fasád. Čeká zaměření železnice, bezbariérových přístupů a přilehlých konstrukcí, širší zástavba, rigovaná lidská postava a její retargeting. Chybí samostatné jízdní smyčky pneumatik a nové vrstvy motoru. Import, shaderové nastavení a FPS ověř v UE 5.7 na Windows.
