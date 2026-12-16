# Antigravity Handoff — Strančice Open World V0.8

Tento dokument předává technický stav větve `antigravity/v08-gameplay` (nad `work/v075-realistic-digital-twin`) ostatním vývojovým agentům a prostředí s nainstalovaným Visual Studio C++ toolchainem / Unreal Engine 5.9.0.

## 1. Omezení větve a neměnné kontrakty
- **Pracovní větev:** veškeré změny jsou pouze v `antigravity/v08-gameplay`. Větve `main`, `work/*`, `claude/*`, `codex/*` nebyly změněny.
- **Geometrie a assety:** reálná geometrie Strančic (`Geo/*`, `Assets/*`) ani `.uasset`/`.umap` nebyly upraveny.
- **Zpětná kompatibilita uložení:** `UStranciceLifeSave` zůstává na `Version = 1`. Nová policejní pole (`PoliceWarnings`, `PoliceTickets`, `PolicePoints`, `PoliceFinesCzk`, `PoliceLastStopMinute`) mají výchozí bezpečné hodnoty.

## 2. Architektura policejního systému (V0.8 Etapa 1)
- **Čisté C++ jádro:** `Unreal/Source/StranciceOpenWorld/Private/Life/PoliceSystem.h` a `PoliceSystem.cpp` (standard C++17, souřadnice v metrech, identický vzor jako `LifeRules` a `LivingSimulation`).
- **Viditelnost a svědci:**
  - `EffectiveSightRangeMetres` počítá dosah detekce ze základního dosahu (`42 m`), mlhy, deště, denního světla a stavu světlometů vozidla.
  - `PoliceSystem::Step` a `ReportAccident` rozlišují přímý dohled policejní hlídky / kontrolního bodu (`bIsPolice = true`) a civilní svědky (`bIsPolice = false`). Bez dohledu a svědků se přestupek ani nehoda nenahlásí.
- **UE integrace:**
  - `AStranciceLifeDirector` vlastní `TUniquePtr<Strancice::Life::PoliceSystem>`, v `AssessDriver` sbírá viditelnost z `LifeWeather`, blízké chodce z `AStranciceLivingWorld::GatherNearbyWitnessLocations`, kontrolní body `LifePoliceWitness` a hlídky s raycasty `ECC_Visibility`.
  - `AStranciceVehiclePawn::OnLifeImpact` volá `AStranciceLifeDirector::RecordCollision`.
  - `ApplyPoliceOutcome` aplikuje události v `Data/LifeSim/consequences.json` a případný rozdíl dynamické pokuty (závažné překročení rychlosti nebo nevyhovující stav vozu pod 35 %) odečte bez dvojího stržení.
- **Datový kontrakt (`Data/LifeSim/`):**
  - Nové události v `consequences.json`: `police_warning`, `police_speeding_ticket`, `police_reckless_fine`, `police_accident_fine`, `police_fleeing_penalty`, `police_hit_and_run`.
  - Odpovídající reakce role `"police"` jsou v `npc_reactions.json`.

## 3. Jak sestavit a ověřit v prostředí s UE 5.9.0 a C++ toolchainem

### Přenositelné C++ a datové kontroly
```powershell
python Tools/Tests/run_portable_checks.py
```
Pokud je nainstalovaný `g++`/`clang++` a `shapely`, lze přidat `--gis`.

### Datové kontroly v Pythonu (fungují i bez C++ kompilátoru)
```powershell
python Tools/LifeSim/run_scenarios.py
python Tools/Tests/test_life_content.py
python Tools/Tests/test_police_data.py
python Tools/Unreal/living_asset_source.py
```

### Kompilace UE 5.9.0 a automatizační testy na Windows
1. Ověřit připravenost toolchainu (MSVC + Windows SDK + UE 5.9.0):
   `powershell -ExecutionPolicy Bypass -File Tools\Unreal\Test-WindowsReadiness.ps1`
2. Zkompilovat editorový i herní cíl a spustit automatizační testy včetně `Strancice.Life.PoliceSystem`:
   `UnrealEditor-Cmd.exe Unreal\StranciceOpenWorld.uproject -ExecCmds="Automation RunTests Strancice.Life.PoliceSystem; Strancice.Player; Quit" -NullRHI -unattended -nop4 -nosplash`
3. V PIE na mapě `L_Strancice_CompleteWorld` ověřit:
   - překročení rychlosti v centru (limit 30 km/h) vs mimo centrum (50 km/h) na dohled hlídky i mimo dohled,
   - zastavení ke kontrole a ujetí s přechodem do pronásledování a ztrátou kontaktu,
   - nehodu se svědkem vs bez svědka,
   - zobrazení modrého bodu hlídky na minimapě při aktivní kontrole a uložení/načtení bodů i pokut.
