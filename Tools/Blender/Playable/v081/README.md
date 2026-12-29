# Strančice Online V0.8.1 · web

Lokální HTML pro Chrome s WebGL 2. Navazuje na webovou verzi V0.8 z 1360dda. Větev codex/v081-world-detail obsahuje terén a architekturu. Navazující codex/v081-cityelefant přidává vlak a kontrolu pokrytí v [COVERAGE.md](COVERAGE.md). Hra zachovává metrický výřez 2 016 × 2 016 m. Nejde o sestavení Unreal Engine.

## Sestavení

V kořeni repozitáře s plnými soubory Geo/Processed a cache webové V0.7.7 nebo V0.7.7.1 podle [návodu V0.8](../v08/README.md) spusť

```sh
python -m pip install numpy scipy "shapely>=2.1"
python Tools/Blender/Playable/v081/build081.py Strancice_V077_hra.zip
python Tools/Blender/Playable/v081/city/build.py
```

První krok sestaví Saved/Review/Strancice_V081.html bez S9. Volbu --reuse použij při ladění vzhledu jen při nezměněných vstupech a terénu. Druhý krok připraví Saved/Review/Strancice_V081S9.html. Jde o výslednou hru, která je v předávacím ZIPu pod jménem Strancice_V081.html. Pro sestavení nejsou nutná soukromá videa, fotografie ani připojení ke Google Maps.

## Silnice a svět

grade.py vyrovnává profil podle střednic a zachovává dlouhá stoupání. Navazující povrchy se řežou před triangulací, vazba na terén je uložená v druhé vrstvě rastru. roads.js sdílí 2m trojúhelníky s výpočtem pohybu, včetně nájezdů na dvě zvýšené plochy. Odvozené šířky jsou odhady. V centru zůstává i původní vrstva dlažby a detailní kolizní mřížka. Na některých napojeních se mohou povrchy překrývat. T přistaví auto, E obslouží dveře a V výtah.

## Vlak

J načte ukázku S9 u nástupiště. E u otevřených dveří pro nástup a výstup. WASD pro pohyb, C u sedadel, Q u schodišť a G pro zkrácení pobytu. N vypíná a zapíná syntetické zvuky. Volba některého z posledních tří pohledů také vrátí soupravu do stanice.

* unit471.json je komprimovaná geometrie z modelu proc-vehicle-cd-471--unit-train--variant-cdBlue.glb dodaného uživatelem jako CC0. ZIP obsahoval jediný GLB bez dalšího licenčního souboru. Volitelná obnova přes `python Tools/Blender/Playable/v081/city/import471.py CityElefant_471_071_971.zip`. Importér očekává konkrétní topologii dodaného modelu. Po změně zdroje ověř seznam uzlů i dveřní roviny.
* Podle [listu výrobce](https://admin.skodagroup.com/wp-content/uploads/2021/06/City-Elefant-cz_en.pdf) je délka jednotky 79,2 m, šířka skříně 2,82 m, výška 4,635 m a nástupní hrana 550 mm. Zdroj měl přes spřáhla 77,8 m. Upravené skříně mají shodnou délku modulů, detaily mohou přesahovat. Interiér vychází také z [popisu uspořádání](https://www.vlakemjednoduse.cz/popis-vozu/cityelefant-471/). Schody jsou vedená interakce, kapacita a dispozice jsou zjednodušené. Čísla označují řady vozů. V kabině se nedá řídit. Postavy ve vlaku sedí. Pantograf je ve zdvižené poloze.
* Vzor je Os 2525 ze [zveřejněného jízdního řádu PID, trať 221](https://pid.cz/wp-content/uploads/ke-stazeni/tiskoviny/2026/kartickove-jr-221_jr2027.pdf), Strančice 09:56, Mnichovice 09:59. Scénář používá jen místní výřez a obrat mimo nástupiště, čas odjezdu je referenční. Přidělení koleje je pro hru, bez ověření provozního plánu. Železniční osa je z OSM vrstvy projektu, výška je aproximovaná podle terénu a hrany nástupiště. Rychlost omezuje krátký úsek. Průjezdy přes výhybky a zakřivení mohou vykazovat drobné odchylky od staršího kolejového modelu.
* Rozhraní přímo vkládá lokální síť GLB, odstraňuje 11 555 trojúhelníků starého vozidla včetně vzdálené varianty a ponechává pevnou infrastrukturu. Skript je vázaný na konkrétní dvojici bloků centra. Před změnou cache prověř masku a barvy. Seskupené řady sedadel používají WebGL instancing, vzdálenější vozy zjednodušený model. Geometrie interiéru se vytváří při přiblížení a pak se opakovaně používá.

## Kontrola

Prohlížečové testy vyžadují playwright-core, CHROMIUM_PATH a Chrome s akcelerovaným WebGL 2. QA_OUTPUT je volitelný adresář snímků. Pro porovnání připrav také Saved/Review/Strancice_V08.html. Výkon měř bez dalších souběžných běhů.

```sh
node Tools/Blender/Playable/v08/checks.cjs Saved/Review/Strancice_V081.html
node Tools/Blender/Playable/v081/rides.cjs
node Tools/Blender/Playable/v081/drive.cjs Saved/Review/Strancice_V081.html
node Tools/Blender/Playable/v08/browser.cjs Saved/Review/Strancice_V081S9.html
node Tools/Blender/Playable/v081/city/physics.cjs
node Tools/Blender/Playable/v081/city/test.cjs --full
node Tools/Blender/Playable/v081/perf.cjs V08 V081 V081S9
node Tools/Blender/Playable/v081/city/measure.cjs
```

Data obce zahrnují © přispěvatele OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright), ČÚZK a Zeměměřický úřad. Viz také původ vrstev v projektu a nápovědě hry.
