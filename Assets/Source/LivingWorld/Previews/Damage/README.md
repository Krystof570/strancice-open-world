# Poškození aut při změně LOD

Skutečné Blender Cycles rendery. U každého auta jsou shodné kamera, světla a váhy morphů. Detail nejvzdálenějšího LOD slouží k porovnání tvaru při stejném zvětšení.

| Auto | Nepoškozené | Poškozené LOD0 | Poškozené LOD1 | Poškozené LOD2 |
|---|---|---|---|---|
| Jiskra City | [Náhled](Jiskra_City_LOD0_Intact.jpg) | [Náhled](Jiskra_City_LOD0_Damaged.jpg) | [Náhled](Jiskra_City_LOD1_Damaged.jpg) | [Náhled](Jiskra_City_LOD2_Damaged.jpg) |
| Atlas Cargo | | [Náhled](Atlas_Cargo_LOD0_Damaged.jpg) | | [Náhled](Atlas_Cargo_LOD2_Damaged.jpg) |

Kombinace poškození má váhy 1,00 na předním nárazníku a střeše, 0,70 na kapotě a levém předním blatníku a 0,35 na levých předních dveřích. Reprodukční příklad je `blender -b --python Tools/Blender/LivingAssets/review_cars.py -- --cars Jiskra_City --damage-lod 1 --damaged --samples 36`. Pro neutrální karoserii odeber `--damaged`.

[Předání vozidel](../../../../../LIVING_WORLD_HANDOFF.md) · [Výsledky](../../../../../TEST_REPORT.md)
