# Antigravity Progress — Strančice Open World V0.8

- **Větev:** `antigravity/v08-gameplay`
- **Výchozí větev:** `work/v075-realistic-digital-twin`
- **Cílový engine:** Unreal Engine 5.9.0 (`StranciceOpenWorld.uproject`)

## 1. Analýza existujícího projektu (ověřeno ze zdrojů)

### Skutečně implementované systémy ve zdrojovém kódu
- **Life Simulation (`AStranciceLifeDirector`, `LifeRules`, `UStranciceLifeSave`)**:
  - Tři scénáře (`student_15`, `adult_30`, `free_life` + příjezd na nádraží).
  - 7 dynamicky streamovaných interiérů (`student_home`, `adult_flat`, `classroom`, `grocery`, `waiting_room`, `workplace`, `garage`).
  - Herní čas, denní světlo, dynamické počasí (`LocalWeather`), školní rozvrh, pracovní směny, výplaty, nájem/energie, rodinné povinnosti, vztahy/důvěra/nálada/vzpomínky, ukládání (`StranciceLifeV1`).
- **Živý svět (`AStranciceLivingWorld`, `LivingSimulation`, `AStranciceTransitPreview`)**:
  - Přenositelné C++17 jádro pro chodce na triangulované síti chodníků (340 uzlů, 5 přechodů) a silniční provoz (okruh 493,65 m + `RoadNetwork.json` v `CompleteWorld`) s rezervací křižovatek a jedním parkovacím zálivem.
  - Rozvrhové náhledy `Pomezí` (autobus s jízdenkami) a `Vltava` (průjezd vlakem).
- **Vozidla a postavy (`AStranciceVehiclePawn`, `AStranciceBicycle`, `AStranciceCharacter`)**:
  - Chaos Vehicles (`Lípa 1.6` + 6 modelů flotily), 12 morph targetů poškození, materiály prasklin skla, světlomety, kouř motoru, ceny oprav podle poškození dílů.
  - Dvě jízdní kola na náměstí, 11 postav a 27 zvuků.
- **UI & Nastavení (`AStranciceMenu`, `AStranciceHUD`, `UStranciceGameUserSettings`)**:
  - Hlavní menu, pauza, výběr scénáře, minimapa centra 500×500 m, tachometr, 5 grafických profilů včetně `Ultra Low`, přemapování kláves.

### Identifikované mezery a chyby před V0.8
1. **Policejní systém**: Pouze jednoduché statické body `LifePoliceWitness` reagující výhradně na jízdu bez řidičáku (`!driving_licence`). Chybělo měření rychlosti, hlídky, viditelnost podle počasí/noci, svědecké hlášení nehod, zastavení a kontrola, eskalace, pokuty a bodový systém. Navíc `WantedUntil` se počítal jako `Now + 60 * WorldMinutesPerSecond`, což při vysokém `-LifeMinuteRate` nadměrně nafukovalo dobu hledání.
2. **Příznak `grounded` (domácí vězení)**: Zapisoval se do `Flags`, ale nikde se nevyhodnocoval ani neobnovoval po přespání.
3. **Nehody vozidel (`AStranciceVehiclePawn::OnLifeImpact`)**: Poškozovaly díly vozu, ale neposílaly žádnou událost do `AStranciceLifeDirector`.
4. **Nákupy & telefon**: V `DoAction` byl natvrdo zadaný pouze `"rohlík"`, telefon zobrazoval pouze jeden souhrnný text (`PhoneSummary`) bez jednotlivých funkčních aplikací.
5. **Doprava & NPC & optimalizace**: Chybí palivo, směrovky, komplexnější denní režimy NPC, skupinky chodců, čekání na spoje, prostorové dělení světa (`SpatialGrid`) a limity pro slabé PC.
6. **`Tools/Unreal/Test-WindowsReadiness.ps1`**: Pád na řádku 46 při absenci nainstalovaného Visual Studia (`$vs` s prázdným `installationPath`).

## 2. Prioritizovaný backlog V0.8

- **Etapa 1 (Dokončeno ve zdrojích):** Architektura, oprava kritických chyb a první ucelená část policejního systému (`PoliceSystem`, svědci/viditelnost/hlídky, rychlost/nehody/únik/kontrola/body, datové události, napojení na UE aktory a testy).
- **Etapa 2 (Plánováno):** Rozšíření simulace života NPC (víceetapové denní režimy, škola/práce/obchody, skupinky, čekání na spoje, reakce na počasí/nehody) + CPU optimalizace (prostorové dělení mřížkou, throttling vzdálených entit, konfigurovatelné limity pro `Ultra Low`).
- **Etapa 3 (Plánováno):** Vozidla a doprava (přednosti na křižovatkách, bezpečné rozestupy, parkování/vyjíždění, reakce na nehody, směrovky, profily řidičů, spotřeba paliva a hlubší propojení poškození dílů s jízdními vlastnostmi).
- **Etapa 4 (Plánováno):** Rozšíření života hráče (`student_15`, `adult_30`, `free_life`, obchody, volnočasové aktivity) a funkční herní telefon (Mapa, Kontakty, Zprávy, Kalendář, Bankovní účet, Počasí, Jízdní řády, Nastavení).

## 3. Dokončená Etapa 1

### Implementované soubory a změny
- **`Unreal/Source/StranciceOpenWorld/Private/Life/PoliceSystem.h` & `PoliceSystem.cpp`**:
  - Čisté C++17 jádro policejní simulace bez závislostí na UE.
  - Viditelnost podle mlhy, deště, denního světla a zapnutých/funkčních světlometů (`EffectiveSightRangeMetres`).
  - Hlídky (`PatrolUnit`) se stavy `Patrolling`, `Investigating`, `PullingOver`, `Pursuing` — policie nezná přestupky automaticky mimo dohled a bez svědků.
  - Přestupky: překračování rychlosti (s tolerancí +8 km/h a rozlišením mírného/závažného překročení), řízení bez oprávnění (včetně ztráty oprávnění při 12 bodech), nebezpečná jízda u chodců nebo bez světel v noci, dopravní nehody (svědci -> výjezd hlídky -> případné `HitAndRun` při ujetí před příjezdem), ujíždění při kontrole (`FleeingStop`).
  - Eskalace: domluva při prvním mírném překročení -> bloková pokuta + body (+ příplatek za nevyhovující stav vozu) -> pronásledování -> únik mimo dohled a vzdálenost.
- **Napojení do UE (`StranciceLifeDirector`, `StranciceLifeSave`, `StranciceVehiclePawn`, `StranciceLivingWorld`, `StrancicePlayerController`, `StranciceHUD`)**:
  - `UStranciceLifeSave` ukládá `PoliceWarnings`, `PoliceTickets`, `PolicePoints`, `PoliceFinesCzk`, `PoliceLastStopMinute` při zachování zpětné kompatibility `Version = 1`.
  - `AStranciceVehiclePawn::OnLifeImpact` hlásí nárazy přes `RecordCollision`; přidány metody stavu světlometů a průměrného technického stavu vozu.
  - `AStranciceLivingWorld::GatherNearbyWitnessLocations` poskytuje reálné blízké chodce jako civilní svědky i detekci pohybu blízko chodců.
  - `AStranciceLifeDirector` vyhodnocuje zónu 30 km/h v centru vs 50 km/h v obci, reálné raycasty `ECC_Visibility` pro svědky i hlídky, používá `grounded` při řízení a maže ho po vyspání do dalšího dne.
  - `AStranciceHUD` vykreslí na minimapě polohu zasahující hlídky pouze při aktivní kontrole/pronásledování.
- **Data a oprava nástrojů**:
  - Rozšířeny `Data/LifeSim/consequences.json` a `Data/LifeSim/npc_reactions.json` o `police_warning`, `police_speeding_ticket`, `police_reckless_fine`, `police_accident_fine`, `police_fleeing_penalty`, `police_hit_and_run`.
  - Opraven null check v `Tools/Unreal/Test-WindowsReadiness.ps1` pro stroje bez Visual Studia.

### Stav ověření (Etapa 1)
- **Skutečně provedené testy (Python 3.14 na Windows)**:
  - `python Tools/LifeSim/run_scenarios.py` — **PROŠLO** (17 scénářů, 0 chyb; přidány `adult_speeding_undetected_vs_ticket` a `adult_hit_and_run_escalation`).
  - `python Tools/Tests/test_life_content.py` — **PROŠLO** (3 testy OK).
  - `python Tools/Tests/test_police_data.py` — **PROŠLO** (3 testy OK; ověřuje konzistenci `consequences.json`, `npc_reactions.json`, `npcs.json` a `PoliceSystem.cpp`).
  - `python Tools/Unreal/living_asset_source.py` — **PROŠLO** (`PASS Work 0.5.2`).
- **Statická kontrola kódu**:
  - Provedena kontrola pořadí hlaviček pro UHT/UBT, nepoužitých proměnných, zpětné kompatibility `UStranciceLifeSave` a vyvarování se dvojího stržení pokuty mezi `ApplyEvent` a `PoliceSystem`.
- **Čeká na kompilaci a ověření (v tomto prostředí chybí MSVC/C++ toolchain a Windows SDK)**:
  - `Tools/Tests/police_system_test.cpp` (a `Tools/Tests/run_portable_checks.py` s C++ testy).
  - Kompilace `StranciceOpenWorld` a `StranciceOpenWorldEditor` v UE 5.9.0 a spuštění automatického testu `Strancice.Life.PoliceSystem` i ověření v PIE.
  - `test_road_network.py` a `test_living_world_routes.py` vyžadují Python balíček `shapely` (není v lokálním Pythonu 3.14).
