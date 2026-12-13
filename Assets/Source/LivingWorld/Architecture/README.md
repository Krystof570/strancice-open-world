# Fasády v měřítku 1:1

[Katalog modulů a umístění](facades.json) · [Připnuté souřadnice a kamery](site.json)

- `Facade_Kit.blend` sdružuje deset samostatně editovatelných modulů. Obsahuje okno, vstupní dveře, okap a svod, pás střešních tašek, komín, balkon, plot, zpevněný vjezd, garážová vrata a osázený truhlík. FBX mají LOD0 a LOD1. Objekty jsou v FBX v samostatných dílech s lokálními pivoty. Nativní Blender scéna má rozloženou modelovou vitrínu.
- `Facade_Overrides.blend` má šest kolekcí s doplňky budov RÚIAN. Šest samostatných FBX lze umístit v UE podle `anchor_ue_cm`. Při importu lze sloučit statické moduly jedné budovy. Velikost je v metrech a převod os je stejný jako v CompleteWorld.
- Všechny přidané fasádní detaily jsou aproximace. Půdorysy, poloha, terén a původní konstrukční geometrie vycházejí z CompleteWorld V0.4.3. Použité jsou nové okenní moduly, vstupy, sokly, okapy, komíny a jeden balkon. Plot, vjezd, vrata a zahradní modul jsou v knihovně pro ruční osazení po ověření prostoru a podkladu.
- Nástavby dveří, oken a dalších prvků jsou vizuální. Pokud hra potřebuje průchod, připrav skutečný otvor, kolizi a napojení na interiér při integraci. Střešní tašky z knihovny přizpůsob sklonu konkrétní střechy. Balkon ověř vůči okolním plochám a kamerám.

## Srovnání ze stejných kamer

Oba snímky v každé dvojici mají stejnou kameru, světla, expozici i vzorkování. Kamery odpovídají výchozím rendrům Claude ve větvi `claude/real-strancice`, revizi `9762a54`. Obě dvojice jsou nově vyrenderované v Blenderu.

| Pohled | Před | Po |
|---|---|---|
| U stanoviště studenta | [Před](Previews/spawn-student-home-before.jpg) | [Po](Previews/spawn-student-home-after.jpg) |
| U stanoviště dospělého | [Před](Previews/spawn-adult-home-before.jpg) | [Po](Previews/spawn-adult-home-after.jpg) |

[Studiový snímek modulů](Previews/Facade_Kit.jpg)

## Reprodukce

Spusť z kořene repozitáře. Výchozí scéna se obnovuje z verzovaných dílů podle manifestu.

```bash
blender -b --python Tools/Blender/LivingAssets/build_facades.py
blender -b --python-exit-code 1 --python Tools/Blender/LivingAssets/build_facades.py -- --verify
python Tools/Blender/CompleteWorld/package_scene.py
blender -b --python Tools/Blender/LivingAssets/review_facades.py -- --world Geo/CompleteWorld/Strancice_Complete_World.blend --camera spawn-student-home --samples 18
blender -b --python Tools/Blender/LivingAssets/review_facades.py -- --world Geo/CompleteWorld/Strancice_Complete_World.blend --camera spawn-student-home --samples 18 --after
```

Druhá dvojice používá `--camera spawn-adult-home`. Vitrínu modulů vyrenderuje `review_facades.py -- --kit`.
