# Předání – větev `claude/real-strancice`

Výchozí commit: `11d8ab3` (`codex/v043-complete-world`). Do jiných větví se nezasahovalo.

## Co kde je

| Oblast | Soubory |
|---|---|
| Skutečná místa (P0) | `Geo/RealLocations/{locations,businesses,public_services,location_sources}.json`, `locations.geojson`, `anchors.json`, `LOCATION_MANIFEST.md` |
| Mapa v prohlížeči | `Geo/RealLocations/Strancice_mapa_mist.html` (offline) |
| Spawny | `Geo/RealLocations/spawn_points.json`, `Previews/` |
| Interiéry | `Assets/StranciceLife/{Modules,Interiors,Textures,Previews}` |
| Náměstí E. Kolbena | `Assets/StranciceLife/Namesti/`, `Tools/Visual/VISUAL_REVIEW.md` |
| Poškození Lípy | `Assets/StranciceLife/Damage/` (GLB + FBX s morph targety, `damage.json`) |
| Simulace života | `Data/LifeSim/*.json`, interpret `Tools/LifeSim/run_scenarios.py` |

## Reprodukce (Python 3.13)

```
pip install bpy shapely pyproj pyogrio geopandas rasterio numpy pillow playwright
python Tools/RealLocations/build_locations.py
python Tools/RealLocations/build_map.py
python Tools/RealLocations/build_manifest.py
python Tools/RealLocations/validate_locations.py
python Tools/Interiors/textures.py && python Tools/Interiors/build.py && python Tools/Interiors/verify.py
python Tools/Interiors/render.py
python Tools/Spawns/spawns.py --render
python Tools/Visual/namesti.py --render
python Tools/Damage/build_damage.py --render
python Tools/LifeSim/build_data.py && python Tools/LifeSim/run_scenarios.py
```

Ověřeno s `bpy` 5.3.1. Projektové `.blend` soubory vznikly ve starším Blenderu; 5.3 je otevřel, původní soubory se neukládaly.
`Assets/Source/**` je v Git LFS.

## Pro Codex (integrace)

1. Jednotky a osy: GLB v metrech, Y nahoru (glTF). Souřadnice v JSON jsou `ue_cm` (100x, −100y, 100z od počátku E475997 N5533933 H425) nebo Z-up metry.
2. Místa načítat z `locations.json`; klíč `id` je stabilní. Pole s `confidence` a `status: navrh` nebrat jako fakta.
3. Interiéry streamovat jako samostatné sublevely; kolize, světla a interakční body jsou v `<interiér>.json`.
4. Domácí spawny leží na ulici záměrně bez vazby na dům; „vstup domů“ má nahrát fiktivní interiér.
5. Poškození: váhy morph targetů `dmg_*` podle `damage.json` (výchozí 0). Chaos Vehicles se neměnil.
6. Konfigurace v `Data/LifeSim` nejsou v Unreal nijak napojené.

## Další rozumné kroky

- Doplnit místa z dalších stránek katalogů a z webu obce; ověřit vstupy a otevírací doby na místě.
- Vyzkoušet import jednoho interiéru, náměstí a poškozené Lípy v UE 5.9.
- Fasády vzdálených domů (dnes hladké pláště) a oddělitelné díly karoserie.

## Doplněk 2026-12-15 (pro Codex a Work)

- Interiéry z větve `claude/v07-interiors` mají stejné názvy objektů a `enter_exit` jako dřív; přibyly objekty `*_dNN` (vybavení) a kolize v JSON (`decor_placements`). Import by neměl nic rozbít, v UE neověřeno.
- Nálezy k Workově `work/v07-realistic-strancice` (rendery z kamer Square, Station, School, Student, Adult, Driver, Residential, Aerial): 1) tráva/pole příliš světlé a bez kontrastu proti původnímu stavu, 2) dlažba na Náměstí v „po“ vypadá jako hladký beton, 3) živé ploty (`Garden`) čtou jako zelené válce, 4) fasády průmyslových hal (RÚIAN 14544644, 118897322, 118897675) mají okna jako bytový dům, 5) střechy ztratily sytost; letecký pohled je bledý.
