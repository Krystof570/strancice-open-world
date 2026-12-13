# Strančice Open World V0.6.1

Integrační větev vychází z `e64706d` na `codex/v06-life-simulation`. Převzala zdroje z `60db676` na `work/v05-living-assets`. Import je součástí úplné mapy `L_Strancice_CompleteWorld`. Verze je připravena ke kompilaci a ověření ve Windows.

| Oblast | Co připravuje build |
|---|---|
| Auta | Šest typů okolního provozu a šest přepínatelných vozidel pro hráče. Výchozí zůstává Lípa. Každý vůz používá vlastní rozměry kol, dvě kolizní obálky, kabinovou kameru a dvanáct morphů v každém ze tří LOD. |
| Interakce a světla | Klávesa pro nástup a výstup používá existující postavu a Chaos pawn. Interakce u boku na stojícím autě přehraje příslušné dveře. Přední a zadní světla reagují na denní dobu, brzdu a stav poškození. Dveře jsou zatím vizuální a kontakt rukou se ověřuje v mapě. |
| Obyvatelé | Jedenáct modelů sdílí 23 kostí. Student a dospělý mají vlastní vzhled a škálu. Klipy obsluhují klid, chůzi, běh, sezení ve voze, telefon, rozhovor, otevření dveří, nástup a výstup. Trasu, rychlost a aktivaci určuje stávající simulace. |
| Zvuky | 27 WAV v registru. Přehrávání obsluhuje start, motor, brzdu, asfalt, průjezd, dveře, nárazy, kroky, denní a noční prostředí, vítr a výzvu v herním policejním scénáři. `-WorkRain` a `-WorkStorm` umožňují vyzkoušet déšť a bouřku. Oba zvuky veřejné dopravy jsou uložené k budoucímu připojení. |
| Geografie | Šest odhadovaných fasád používá původní souřadnice RÚIAN. Městské a horské kolo lze vzít u stojanu na náměstí. Výšky staging měří na výchozím terénu. |
| Veřejná doprava | Pomezí a třívozovou Vltavu lze navštívit u nádraží v samostatných prohlídkách. Načítají se příslušné díly interiéru, podlahy a dveře. Pravidelný provoz čeká na ověřené trasy a výškový profil. |

Model hráčova auta lze zvolit u zaparkovaného vozu přes telefon nebo při startu nové hry pomocí `-WorkCar=Morava_Touring`. Další platná jména jsou `Jiskra_City`, `Vela_Executive`, `Boreal_Cross`, `Atlas_Cargo` a `Mlyn_Classic`. Všechny varianty používají jediný řiditelný aktor a zachovávají oddělené poškození při výměně i při načtení.

## První běh ve Windows

Použij Windows x64, Unreal Engine 5.9.0, Visual Studio s toolchainem C++, Windows SDK, Blender 4.3.2 a Python 3.12 x64. Spusť z kořene úplného klonu. Před použitím stávajícího uloženého života si můžeš zkopírovat jeho zálohu.

```powershell
git fetch origin
git switch codex/v061-complete-integration
$ue = 'C:\Program Files\Epic Games\UE_5.9'
$blender = 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe'

.\Tools\Unreal\Build-Windows.ps1 -EngineRoot $ue -CompileOnly
.\Tools\Unreal\Build-Windows.ps1 -EngineRoot $ue -BlenderExe $blender -Lightweight -RunAutomation
.\Tools\Unreal\Build-Windows.ps1 -EngineRoot $ue -BlenderExe $blender -PrepareOnly -RunAutomation
.\Tools\Unreal\Build-Windows.ps1 -EngineRoot $ue -BlenderExe $blender -RunAutomation -Launch
```

Cesty přizpůsob své instalaci. Po kompilaci obou cílů ověř lehké centrum. Třetí příkaz vygeneruje plnou mapu a provede testy editoru včetně `Strancice.Editor.CompleteIntegration`. Poslední vytvoří archiv Win64 a spustí kompletní mapu. Logy jsou v `Unreal/Saved/Strancice/Logs/<běh>`. Použij `UBT-Editor.log`, `UBT-Game.log`, `Complete-Import.log`, `Automation/index.json` nebo `UAT-Win64.log` podle kroku. Úspěšný editorový import zapisuje `complete_import.ok`.

## Kontrola v mapě

1. Spusť studentův den. Ověř nové tělo, chůzi, běh a telefon. Dojdi do školy a obchodu, vrať se domů a načti uložený život podle původního protokolu. [Studentský průchod](LIFE_SIMULATION.md)
2. U Jiskry vyzkoušej dveře z boku a nástup. V kabině ověř kameru, pak přepni na pohled zvenku a zkontroluj sedícího řidiče. Ověř výstup na volné místo, světla a motorové zvuky.
3. Po kontrolovaném herním nárazu porovnej stav morphů při stejném poškození přes všechny tři ručně vynucené LOD a znovu načti pozici a poškození z uložené hry. Vyzkoušej jiný rozvor pomocí `-WorkCar=Atlas_Cargo`.
4. Projdi okruh s `-LivingWorldDebug`. Zkontroluj přednost na přechodu, zastavení za překážkou, chodce a výkon. Na náměstí se projeď na obou kolech a u vybraných budov zkontroluj fasády. U nádraží zkus nastoupit do Pomezí i do všech tří vozů Vltavy.
5. Poslechni si den, noc, kroky na různých površích a variantu `-WorkStorm`. Ověř také lehký profil v čistém checkoutu a otevření plného Win64 balíku na stroji bez editoru.

## Rozsah ověření

Blender zpětně otevřel 18 automobilových LOD, 33 LOD postav a devět animačních FBX. Audit zkontroloval dopravní díly, pivoty, podlahy a sestavu Vltavy. Prošlo 15 referenčních scénářů, testy obsahu V0.6 včetně zdrojového GLB Lípy, tři testy geometrie tras a oba samostatné C++ testy. Kompilace UE, import v editoru, cook, výkon a první spuštění čekají na Windows. [Testovací zpráva](TEST_REPORT.md)
