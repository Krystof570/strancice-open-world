# Strančice Open World V0.5

Editovatelné modely a zdroje pro výměnu dočasných objektů v simulaci živého světa. Při klonování ponech adresářovou strukturu. Scény odkazují na společné textury relativními cestami.

| Skupina | Obsah |
|---|---|
| [Auta](Vehicles) | Šest karoserií, tři skeletální LOD na model, varianta pro dopravu a obálky pro PhysicsAsset. |
| [Obyvatelé](People) | Jedenáct postav a devět klipů na společné kostře. |
| [Autobus a vlak](Transit) | Autobus Pomezí, řídicí a vložený vůz Vltavy a příklad sestavení soupravy. |
| [Vybavení](Props) | Městské kolo, horské kolo, školní batoh, mobil a automobilový klíč. |
| [GLB pro web](Web/web.json) | Šest statických aut, pět doplňků a tři rigované assety s vloženými texturami. |
| [Fasády](Architecture/README.md) | Deset modulů, šest georeferencovaných fasád a porovnání ze stejných kamer. |
| [Zvuky](Audio/audio.json) | Původní jednorázové zvuky a smyčky v PCM16 48 kHz. |
| [Materiály](Materials/materials.json) | Sdílené PNG pro barvu, roughness a OpenGL normály. |
| [Rendery](Previews) | Studiové snímky vytvořené z nativních modelů v Blender Cycles. |
| [Rendery poškození](Previews/Damage/README.md) | Jiskra a Atlas při shodných vahách a různých LOD. |

[Katalog s cestami k jednotlivým souborům](catalog.json) · [Předání pro UE](../../../LIVING_WORLD_HANDOFF.md) · [Výsledky zkoušek](../../../TEST_REPORT.md)

## Obnova ve Blenderu 4.3.2

Spouštěj z kořene repozitáře. Před regenerací modelů obnov nejprve sdílené textury. Python pro textury vyžaduje NumPy, Pillow a SciPy. Pro zvuky stačí NumPy. Postavy mají samostatný krok načtení připnutých CC0 podkladů MakeHuman.

```bash
python Tools/Blender/LivingAssets/make_materials.py
blender -b --python Tools/Blender/LivingAssets/build_cars.py
python Tools/Blender/LivingAssets/fetch_people.py /tmp/strancice-makehuman
blender -b --python Tools/Blender/LivingAssets/build_people.py -- --source /tmp/strancice-makehuman --animations
blender -b --python Tools/Blender/LivingAssets/build_transit.py -- --assembly
blender -b --python Tools/Blender/LivingAssets/build_props.py
python Tools/Blender/LivingAssets/build_audio.py
```

Soubory `review_cars.py`, `review_people.py` a `review_transit.py` umožňují zpětný import a tvorbu renderů. Přepínač `--verify` kontroluje doplňky skriptem `build_props.py`. Pro ověření úplnosti dodávky spusť `python Tools/Blender/LivingAssets/catalog_assets.py --check`.
