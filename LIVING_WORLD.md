# Živý svět V0.5 · pilot chodců a dopravy

Pilot používá stávající geodata centra. Střednice testovacího okruhu je dlouhá 493,65 m. Dopravní model projíždí osm navazujících jednosměrně používaných úseků, na dvousměrných ulicích v pravé polovině, s limitem nejvýše 30 km/h. Model brzdí před vozidlem hráče, vozidlem před sebou a chodcem na přechodu. K dispozici je jedno testovací parkovací místo s čekáním na uvolnění pruhu. Křižovatky mimo okruh, protisměrný provoz a značkově řízené přednosti čekají na další topologii.

Pěší síť používá triangulované chodníky, průchody mezi sousedními trojúhelníky a pět propojených přechodů z podkladů OSM. Jedno nepřístupné spojení je uvedeno v `excluded_crossings` v datech. Chodci mají fiktivní denní trasy mezi sokolovnou, předprostorem nádraží a náměstím. Simulace zahrnuje chůzi, čekání v cíli, brzdění před chodcem ve stejném směru a vzájemné ustoupení mezi chodci a auty na přechodu. Odjezdy a návraty se řídí interním simulačním časem s výchozím startem v 07:50. Vzhled je dočasná varianta z instancovaných tvarů.

Jeden řídicí aktor simuluje ve fixním kroku 0,1 s. Reprezentace používá sdílené sady instancí. Vzdálené entity se vizuálně skryjí a jejich pohyb se pozastaví. Auta a chodci používají simulační odstupy. Jejich dočasná geometrie nemá fyzické kolize s hráčem. Fyzika a ovládání hráčovy Lípy zůstávají ze stávajícího herního základu.

## Spuštění a ladění

- Plná mapa `L_Strancice_CompleteWorld` spouští pilot automaticky.
- Lehké centrum `L_Strancice_GeoTest` a vizuální centrum `L_Strancice_VisualTest` spouštějí pilot s argumentem `-LivingWorld`.
- `-NoLivingWorld` vypíná celý pilot. `-NoPedestrians` nebo `-NoTraffic` vypínají jednu skupinu. Hustotu, dosah a seed uprav v sekci `StranciceLivingWorld` v [DefaultGame.ini](Unreal/Config/DefaultGame.ini).
- `-LivingWorldDebug` zobrazí pruh, využívané pěší trasy, přechody a počty aktivních entit. Při chybě načtení zapíše pilot varování do logu a původní hra pokračuje.
- V obou profilech vyzkoušej nástup chodce na přechod, zastavení za zaparkovaným hráčovým vozem a zásah pohyblivým vozem hráče do detekčního prostoru. Porovnej výšky dočasných meshů s terénem v obou mapách. Sleduj také jízdu přes hranici aktivační vzdálenosti.

## Kontroly bez UE

Z kořene repozitáře s Pythonem a balíčky z `Tools/Unreal/requirements.txt`:

```sh
python Tools/Unreal/prepare_living_world.py --verify
python Tools/Tests/test_living_world_routes.py
g++ -std=c++17 -Wall -Wextra -Werror -pedantic \
    -I Unreal/Source/StranciceOpenWorld/Private/LivingWorld \
    Tools/Tests/living_simulation_test.cpp \
    Unreal/Source/StranciceOpenWorld/Private/LivingWorld/LivingSimulation.cpp \
    -o /tmp/strancice-living-test
/tmp/strancice-living-test
```

Trasy jsou malé verzované JSON. Stejná data se přibalují jako soubor NonUFS. Zdroje geometrie jsou existující snapshot ČÚZK a OSM. Geografický počátek a výškový referenční bod se nemění. [Atribuce](THIRD_PARTY_LICENSES.md)

Veřejná doprava, počasí, denní osvětlení, rozsáhlejší interakce a vizuálně finální NPC jsou odložené. UE kompilace, praktické ověření hry a měření výkonu čekají na dostupný UE 5.9.0 na Windows.
