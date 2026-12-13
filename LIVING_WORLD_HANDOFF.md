# Strančice V0.5 · pilot chodců a dopravy

Pracovní větev `work/v05-living-assets` vychází z `11d8ab3`. Pilot používá připnutá data Codexu z `445779a` na `codex/v05-living-world`. Běží na jednom okruhu v centru a na devíti samostatných trasách po chodnících. Rozšíření modelů, zvuků a dalších druhů dopravy je v další iteraci.

## Otevření a ověření

- [Přehratelný HTML záznam](Tools/LivingWorldPilot/Strancice_Pilot_Dopravy.html) otevři po stažení přímo v prohlížeči. Prvních 40 sekund je na silnici pevná překážka. Tlačítka **Zastavení** a **Rozjezd** přejdou na příslušné části záznamu. Záznam generuje stejný C++ kód, který používá UE plugin.
- `python Tools/LivingWorldPilot/run_checks.py` ověří deterministickou regeneraci tras, zkompiluje C++ jádro a spustí simulaci. Pro sestavení na Linuxu stačí Python 3.10+ a g++. Lze zadat jiný kompatibilní překladač pomocí `CXX`.
- `python Tools/LivingWorldPilot/run_checks.py --preview Tools/LivingWorldPilot/Strancice_Pilot_Dopravy.html` obnoví HTML záznam.

## Rozhraní pro Codex

| Prvek | Kontrakt |
|---|---|
| Vstup | `Tools/LivingWorldPilot/SourceRoutes.json` je kopie `Unreal/Content/LivingWorld/Routes.json` revize `445779a`. SHA-256 `f1032552bcb9284181c08efd78f519e084d2cd1c69d18352df9e73d20f2aa342`. |
| Osy a jednotky | Vstup a výstupy simulace používají projektový UE směr X východ, Y jih, Z vzhůru a metry od E 475 997 m, N 5 533 933 m, H Bpv 425 m. UE adaptér násobí pozici 100 a převádí natočení z radiánů přímo do transformace. |
| Jádro | `PilotSimulation.h` a `PilotSimulation.cpp`. `Simulation::Step` volá adaptér v kroku 0,05 s. `VehiclePose` a `PedestrianPose` vracejí pozici, směr a rychlost v m/s. |
| Doprava | Nejvýše 16 vozů. Sledují 495,33 m dlouhý jízdní okruh, drží pořadí a rozestup, zpomalují v zatáčkách a reagují na polohu hráče u jízdní dráhy. |
| Chodci | Devět nezávislých tras z chodníkového grafu. Chodci po trase chodí tam a zpět a na koncích čekají. Hrany přechodů se při generování vynechávají. |
| Unreal | `Unreal/Plugins/StranciceLivingPilot` obsahuje nový samostatný runtime plugin. Aktor se aktivuje po umístění do mapy. Vozidla a postavy mají instancované zástupné modely a fungují jako vizuální prototyp bez fyzických kolizí. |

Až budou k dispozici modely, lze z výstupů `Pose` řídit vlastní mesh a animaci. Jádro nepotřebuje znát třídu hráče, navigační systém ani fyziku vozidla. Na mapu umísti pouze jeden pilotní aktor. Při přechodu na systém Codexu ho z mapy odstraň, aby se populace nepřekrývaly.

## První zkouška v UE 5.9.0 na Windows

1. Na pracovní větvi spusť existující `Tools/Unreal/Build-Windows.ps1 -CompileOnly` a ověř oba logy UBT. Cestu k enginu předej přes `-EngineRoot`, pokud ji skript nezjistí.
2. Připrav a otevři `/Game/Strancice/Maps/L_Strancice_CompleteWorld`. Pro rychlou kontrolu lze použít i vygenerovanou `L_Strancice_GeoTest`.
3. V editoru umísti jeden **Strancice Living Pilot Actor**. Ve World Partition ho nastav jako trvale načtený. Alternativně v editoru zpřístupni Python a spusť `Tools/LivingWorldPilot/add_ue_actor.py`. Skript standardně otevře CompleteWorld a zapíše jeden aktor. Pro GeoTest nastav před spuštěním editoru proměnnou `STRANCICE_PILOT_LEVEL` na `/Game/Strancice/Maps/L_Strancice_GeoTest`.
4. V Play In Editor zkontroluj směr os, dosednutí zástupných modelů, rozjezd na okruhu a zastavení před hráčem. Odejdi z jízdní dráhy a ověř rozjezd. Pak zkontroluj chodce u náměstí a nádraží. V nastavení aktoru prověř také 0 a maximální počty.
5. Pokud příprava projektu znovu vygeneruje mapu, ověř před zabalením, že pilot v mapě zůstal. Zaznamenej chyby kompilace, chování v editoru a skutečný stav balíku do `TEST_REPORT.md`.

Ověřený je samostatný běh C++ jádra. Unreal Editor ani Windows toolchain v tomto prostředí nejsou k dispozici. Jelikož je pilot vizuální, modelové rozestupy popisují vzdálenost podél trasy a nejsou měřením fyzické kolize herních vozidel.

## Původ dat

Polohopis © OpenStreetMap contributors pod ODbL 1.0, výškový podklad ČÚZK pod CC BY 4.0. Záznam ukazuje existující herní trasu, chodníky a simulované agenty. Zdrojová měření se v této iteraci neměnila. [Zdroje a licence](THIRD_PARTY_LICENSES.md)

## Civilní vozidla V0.5

| Účel | Zdroj a postup |
|---|---|
| Auta v HISM dopravě | Ze [složky vozidla](Assets/Source/LivingWorld/Vehicles) importuj `SM_<ID>_Traffic.fbx` jako statický mesh se společným pivotem uprostřed rozvoru na zemi. Rozměr podvozku a šířku nastav podle `asset.json`. |
| Auto hráče a interakce | Importuj `SK_<ID>_LOD0.fbx` s morph targets. Připoj LOD1 a LOD2 k téže kostře daného auta. Všechny vozy sdílejí 13 názvů kostí a hierarchii. Rozvory a kloubové pozice se liší. Kola už mají pivoty na ose. Dveře, kapota a zadní víko mají vlastní kosti. |
| Kolize a dveře | `Collision_Guide.fbx` má dvě konvexní obálky pro přestavbu v PhysicsAsset. Rotace dveří a kola, rozměry kolize, polohy sedadel a kontakt s vozovkou vyzkoušej v PIE. |
| Osy | Metr v Blenderu odpovídá 100 cm v UE. +X vpřed, +Y vlevo v Blenderu a +Y vpravo v UE, +Z vzhůru. Výsledný import porovnej s hodnotami `ue_cm` v `asset.json` dříve, než začneš měnit měřítko. |
| Materiály | `PaintBlue` je stabilní název slotu i pro ostatní barvy. Použij sdílený materiál s parametrem barvy. Barvy v `asset.json` jsou sRGB. `GlassDark`, `Headlight`, `Taillight` a `Amber` odpovídají výstupům poškození a příslušným světlům. PBR mapy jsou v [Materials](Assets/Source/LivingWorld/Materials). |
| Poškození | Dvanáct názvů morphů odpovídá `damage.json` z revize `9762a54` větve Claude. Všechny morphy jsou v LOD0, LOD1 a LOD2. Zachovej stejnou váhu při změně LOD. Přepnutí vyzkoušej v Unreal Editoru. Masku prasklin skla, střídání intenzity světel a hodnoty deformace řídí hra. |

Druhy jsou třídveřový městský hatchback Jiskra City, kombi Morava Touring, sedan Vela Executive, SUV Boreal Cross, užitkový Atlas Cargo a starší Mlýn Classic. Zadní dveřní kosti u Jiskry zachovávají kompatibilní hierarchii i při třídveřové siluetě. Nativní scény obsahují části se závislostmi, jednotlivá LOD a kamery. Reprodukční příkaz je `blender -b --python Tools/Blender/LivingAssets/build_cars.py`. Viz [Blender kontrola](TEST_REPORT.md) a [rendery](Assets/Source/LivingWorld/Previews).

## Zvuková banka

Importuj původní 48kHz PCM16 WAV z [katalogu zvuků](Assets/Source/LivingWorld/Audio/audio.json). Připraveny jsou jednorázové zvuky startu, akcelerace, řazení uvnitř záznamu akcelerace, brzd, průjezdu aut, vlaku a autobusu, dveří a dvou intenzit nárazu. Smyčky zahrnují volnoběh, asfalt, sirénu, vítr, déšť a denní a noční prostředí. Pro kroky vyber náhodně ze tří variant konkrétního povrchu.

V UE označ položky `playback=loop` jako opakované. Jednokanálové předměty umísti prostorově u vozidla nebo dveří. Dvoukanálové prostředí míchej jako ambient. Zvuky obce jsou syntetická stylizace se zpěvem ptáků, nočním hmyzem a vzdálenými ruchy. Zesílení, mix a synchronizaci ověř v běžícím projektu.

## Obyvatelé a animace

Jedenáct nativních zdrojů obsahuje samostatné skupiny geometrie těla, oděvu, vlasů, obuvi a doplňků. Každá postava má tři FBX LOD, UV a čtyři vlivy kostí na vrchol nejvýše. Všech jedenáct postav používá stejné klidové transformace základního modelu a dědí názvy a hierarchii 23 kostí prototypu hráče V0.4.3. Klidové transformace původního prototypu a nové kostry se liší. K připojení starších animací nastav IK retarget. Míru `actor_scale` z manifestu aplikuj až v aktoru. Student má škálu 0,949. [Modely a manifesty](Assets/Source/LivingWorld/People)

1. V UE importuj nejprve `People/Player_30/SK_Player_30_LOD0.fbx` a vytvoř skeleton. Všechny ostatní modely přiřaď po kontrole klidové pózy k téže kostře. Připoj samostatné FBX pro LOD1 a LOD2.
2. V `People/Animations` importuj devět FBX s volbou pouze animace na daný skeleton. Klipy jsou 30 fps. Stání, chůze a běh posouvej herním systémem a rychlost animace nalaď na skutečnou rychlost agenta. Sezení, telefon a rozhovor lze opakovat.
3. Pro nastoupení, vystoupení a otevírání dveří doplň korekci vůči sedadlu nebo klice v konkrétním autě. Pozice pánve je lokální. Přicvaknutí ruky k telefonu a klice, korekce kontaktu chodidel, prstů a mimika potřebují další práci.
4. Oděvy používají textilní PBR mapy. Odstín kůže a vlasů je materiálový parametr. Mikrostruktura kůže a vlasů používá procedurální uzly Blenderu. Při stavbě materiálů v UE převeď roughness, barvu a Subsurface Profile podle zdrojové scény.

Vzhled, oblečení a choreografie jsou navrženy pro tento projekt. Anatomie, UV, část proporčních tvarů a výchozí váhy vycházejí z připnutých CC0 dat MakeHuman. [Původ a otisky](Assets/Source/LivingWorld/People/source.json)


## Pomezí, Vltava a vybavení

| Asset | Převzetí |
|---|---|
| Autobus Pomezí | Samostatná statická geometrie karoserie, kabina, 42 sedadel, kola, čtyři dveřní křídla a světelné sloty. Při importu rozděl díly podle názvů a zachovej jejich lokální transformace. Dveřní díly mají lokální závěs a zkouší se rotací kolem Z. |
| Vltava | Řídicí vůz přebírá délku 24,67 m a podvozkové kotvy předchozího modelu. Vložený vůz má 19,85 m a 72 sedadel. Soubor `assembly.json` obsahuje sestavu dlouhou 69,97 m mezi krajními čely karoserie. Dveře posouvej lokálně podél X podle jejich manifestu. |
| Koleje | Jmenovitý rozchod 1 435 mm. Z0 sestavy leží v temeni kolejnice. Ve Strančicích připoj k existující ose kolejí. Výškové usazení a průjezdný profil na obloucích vedle nástupiště změř v editoru. Previz sestavy ukazuje přímou zkušební kolej. |
| Doplňky | Kola mají nezávislé osy obou kol a samostatný kloub řízení a klik. Mobil, batoh a klíč mají metrické lokální pivoty pro socket. `asset.json` popisuje pozice a jednotlivé FBX. |

Pro transportní dveře, kolečka, sedadla a kabiny mají zdrojové scény editovatelné objekty. Pro slabší počítač vynucuj nižší LOD v dálce a neskládej úplnou kabinu ze samostatných herních aktorů mimo dosah interakce. [Doprava](Assets/Source/LivingWorld/Transit) · [Doplňky](Assets/Source/LivingWorld/Props) · [Katalog](Assets/Source/LivingWorld/catalog.json)

## GLB pro případnou webovou verzi

Šest ambientních aut vychází z jednoobjektových FBX pro HISM. Pět doplňků vychází z LOD1. Soubory `Web/*.glb` jsou statické, obsahují materiály a vložené textury s maximálním rozměrem 128 px. Importuj přes glTF 2.0 s metry, +Y vzhůru a −Z vpřed. Pivots a názvy dílů doplňků vycházejí z odpovídajícího FBX. Dveřní rig a poškození vozidla přebírej ze skeletálního FBX. [Manifest GLB](Assets/Source/LivingWorld/Web/web.json)

## Modulární fasády V0.5.1

`Architecture/Facade_Kit.blend` je knihovna deseti stavebních a zahradních doplňků ve dvou LOD. Najdeš tu i šest georeferencovaných fasád v `Facade_Overrides.blend`. Každý FBX fasády má lokální geometrii a kotevní souřadnici UE v centimetrech v `facades.json`. Používej stávající počátek E 475 997 m, N 5 533 933 m, H Bpv 425 m. Při kontrole porovnej první stěnu a dosednutí soklu s původním mesh. Stavba má stejný půdorys a výškový profil.

Vzhled je označený jako aproximace. Při přidání plotu, vjezdu nebo zahrady prověř hranice pozemku a průběh terénu. Před nastavením průchodů je třeba navázat otvory ve stěnách, kolize a schody na konkrétní interiér. [Modely a srovnávací rendery](Assets/Source/LivingWorld/Architecture/README.md)

## První zkouška vozidla Chaos

Začni modelem `SK_Jiskra_City_LOD0.fbx`. Ve třídách Chaos Wheel použij poloměr 30,2 cm a šířku 19,5 cm. Ověř rozvor 250 cm. Nastav WheelSetups na `wheel_fl`, `wheel_fr`, `wheel_rl` a `wheel_rr`. Nulové přídavné offsety použij až po kontrole transformací kostí a správného směru otáčení v editoru. Zkoušej volant, rejdy, zdvih zavěšení, opření kol o povrch a kontakt dvou kolizních obálek. Potom aplikuj jeden morph a postupně vynuť LOD0, LOD1 a LOD2. Porovnej tvar karoserie a sloty světel s Claudovým kontraktem. Wheel classes, odpružení a runtime aktor se nastavují v integrační větvi.

Pro webovou interakci je v `Web/Rigged` také Jiskra City s kostrou a dvanácti morphy a obě hráčské postavy s animacemi. V prohlížeči použij jména klipů podle manifestu. Student má stejný skeleton a samostatný měřítkový parametr 0,949. Před nasazením otestuj materiály a animovaný kontakt s objekty ve webovém enginu. [Manifest rigovaných GLB](Assets/Source/LivingWorld/Web/Rigged/rigged.json)


## Převzetí deformací v jednotlivých LOD

Při importu `SK_<ID>_LOD0.fbx` zapni `Import Morph Targets`. Doplň `LOD1` a `LOD2` ze složky téhož auta. V Unreal Editoru ověř, že v každém LOD dostane geometrie správnou váhu. Začni s `dmg_front_bumper`, pak zkus `dmg_roof` a `dmg_door_fl`. Hodnoty z Claudova kontraktu jsou 0, 0,35, 0,70 a 1,00. Hodnoty lze při testu zadat ručně. Stav poškození při změně LOD ponech na aktoru.

Statický `SM_<ID>_Traffic.fbx` je určený pro HISM. Pro zobrazení deformace použij skeletální instanci vozu. V importu zkombinuj vizuální morph, intenzitu světel a sklo podle stavu poškození. Fyzika a kolizní obálky se nastavují v integrační větvi.
