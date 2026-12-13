# Codex — V0.4.2 a UE 5.9.0

## 12. prosince 2026

- Výchozí revize `codex/visual-integration` je `588f052efd2b4aab09408ea79fe8adb76aef67f0`. Dodávka `work/environment-expansion` je `61c8efa41b71b51aaabfcf6859bb280c9604de58`. Obě revize byly ověřeny na GitHubu a tvoří rodiče integračního commitu.
- Cloud je Linux x86_64. Připojení k uživatelovu Windows PC v této relaci není k dispozici. UE 5.9.0, editor, Unreal Build Tool, Automation Tool, Visual Studio a Windows SDK zde chybí.
- Stav po sloučení: herní zdroje, geodata i zdroje V0.4.2 jsou dostupné v jedné větvi. Nové zdroje se zatím nenačítají v editoru.
- Další krok: připravit profil sestavení pro 5.9.0 a připojit ověřená data V0.4.2 k existující vizuální pipeline.

### Příprava migrace

- Sloučení obou historií je na GitHubu v commitu `ed2c2cf`. Větev `work/complete-world` je samostatná.
- Projekt cílí na asociaci `5.9`. Windows skript vyžaduje `Build.version` 5.9.0 a má samostatný režim kompilace editorového i herního cíle.
- PowerShell 7.6.8 na Linuxu ověřil syntaxi a očekávané odmítnutí běhu mimo Windows. Kompilace a ověření API 5.9.0 čekají na instalaci enginu ve Windows. Cloud proxy odmítla přístup k webu a dokumentaci Epic HTTP 403, takže dostupnost této instalace se zde nepodařilo potvrdit.
- Znovu prošla GIS kontrola, příprava okruhu 493,65 m, geometrická kontrola 12 půdorysů a pěti kolejových úseků, čerstvý reimport 76 FBX v Blenderu a kontrola 12 PNG a osmi WAV.
- Další krok v cloudu: připojit předané vizuální assety k existujícímu importu. Další krok ve Windows: spustit `-CompileOnly` a vyhodnotit oba logy UBT.

### Integrační milník

Poslední ověřená revize zdrojů: `a9fc4b45b2ab5c28bcf42bf9c73989e9de26e304`.

- V0.4.2 se v přípravě vizuální mapy načítá z katalogu Worku. Příprava ověřuje otisk vozovky, vyřazuje přesná ID 12 nahrazovaných plášťů a připravuje 53 světových instancí, šest dílů kabiny a osm WAV. Import pozadí ověřuje ID objektů proti stagingu a reimportuje změněné FBX.
- Opakované přípravy na stejném vstupu jsou shodné. Převod LF/CRLF nezměnil plán. Uměle odlišný otisk vozovky byl správně odmítnut. Blender vyexportoval 152 plášťů s očekávanými ID, všech 54 povrchových dlaždic a prototyp vozidla. PowerShell a Python prošly syntaktickou kontrolou.
- Stávající kolizní vrstvy, kotvy, rozvor a Physics Asset jsou zachovány ve zdrojovém kontraktu. V editoru stále chybí důkaz správných os, kontaktu s terénem, kamery a průjezdu. Železniční výšky jsou náhledové.
- Otevřené: první kompilace UE 5.9.0, editorové a herní testy, ověření Windows toolchainu a hardwaru, měření čtyř profilů, pět snímků z UE a ověřené spuštění Win64 Development. Reálný EXE dosud nemá cestu.
- Přesný následující krok v dostupném Windows prostředí: ověřit skutečnou verzi a cestu UE a toolchain podle `BUILD_WINDOWS.md`, spustit `Build-Windows.ps1 -EngineRoot <skutečná cesta> -CompileOnly` a vyhodnotit `UBT-Editor.log` a `UBT-Game.log`. Po obou úspěších spustit přípravu kontrolní mapy s `-PrepareOnly -BaselineOnly -SkipWide -RunAutomation` a potom přípravu obou map s `-PrepareOnly -SkipWide -RunAutomation`. U přípravy předej skutečnou cestu k Blenderu. Teprve podle logů a praktického průchodu vytvoř Win64 balík.

## V0.4.3 Complete World

Výchozí větev `codex/v042-ue59` byla ověřena na `dcc5a14`. Dodávka Worku je `c28d4de19bcd519d9a0beb15aa7f6e30d5c73521`. Sloučení ponechává oba rodiče a sestavovací skript Codexu včetně kompilace obou cílů. Další krok je audit složené Blender scény a export vrstev.

Audit složené scény prošel a zdrojový export vygeneroval 235 položek, 959 RÚIAN identit a 5 985 instancí ve 438 skupinách HISM. Prošlo 24 kontrolních reimportů FBX, kontrola 23 kostí a všech osmi PCM16 smyček. K dispozici je všech sedm originálních normal map. Automat sestavení má lehké centrum, plný svět a detekci běžných instalačních cest. Zkouška parseru a ochrana platformy prošly pro oba PowerShell skripty v Linuxu. Chybí skutečný Windows běh.

Zdrojový milník `1bd10ed` ukládá streamovanou mapu, oddělené lehké centrum, grafické profily a detekci Windows. Windows sestavení počítá s normálním profilem s kvalitními efekty i s režimem Ultra Low a se samostatným DX11 spouštěčem. [Windows](BUILD_WINDOWS.md) · [Vzdálené sestavení](BUILD_REMOTE.md)

Přesný další krok je na licencovaném Windows stroji spustit `Test-WindowsReadiness.ps1`, `Build-Windows.ps1 -CompileOnly` a `Build-Windows.ps1 -Lightweight -RunAutomation`. Po ověření startu a průchodu lehkého centra spustit plnou přípravu s `Build-Windows.ps1 -RunAutomation -Launch`. Při první poruše začít příslušným UBT, Complete nebo UAT logem. Žádné skutečné EXE ani snímky z Unreal Engine zatím nemáme.

## V0.5 · 13. prosince 2026

Výchozí bod je `11d8ab33a584131c0afd2d1d6451d2fa6a2a1720`. Na `codex/v05-living-world` byl uložen export ověřeného okruhu a pěší sítě. Commit `2451b51` přidal přenositelnou simulaci v C++ a její zdrojové napojení do UE. Priorita byla zúžena na základ chodců a automobilové dopravy bez placených služeb.

Ověřeno mimo engine: regenerace GIS dat, 340 pěších uzlů, pět přechodů, jeden parkovací příjezd, dostupnost všech tří harmonogramů a deterministické přehrání 900 kroků. Další krok je kompilace obou projektových cílů v UE 5.9.0, následovaná praktickou kontrolou v lehkém centru s `-LivingWorld -LivingWorldDebug` a ve velké mapě. Veřejná doprava, osvětlení a počasí čekají na další iteraci.

## V0.6 · převzetí dodávky

Větev `codex/v06-life-simulation` spojuje `dccd8c7` a dodávku `9762a54`. Původní kód chodců, dopravy, řízení a sestavení zůstal při sloučení zachován. Společná testovací zpráva obsahuje i původní výsledky Clauda. Další krok je zapojení scénářů a fiktivních interiérů přímo do hry.

Zdrojový milník zapojil výběr scénáře a start doma, návštěvu učebny, skutečně umístěný obchod, návrat, uložení a ceny oprav do existujícího okruhu hry. Blender vytvořil 7 interiérů, 8 samostatných dveří, 33 modulů a 63 umístění výbavy náměstí. Prošlo 13 referenčních scénářů včetně nákupu a návratu po půlnoci a nativní test pravidel pod UBSan. Mapy ani kompilace UE zatím ověřeny nebyly.

Další milník přidal načítání místností na vyžádání, společný čas s chodci, denní světlo, potřeby a živý telefon. Scénáře využívají všech pět dodaných startovních záznamů, včetně volného příjezdu od nádraží a připravené pozice auta dospělého. Právě testovaná revize v Linuxu prošla 13 referenčními scénáři, třemi datovými kontrolami obsahu, třemi GIS kontrolami a dvěma samostatnými C++ testy pod UBSan. Build a runtime UE čekají na cílový stroj.

Commit `6cd926b` rozšířil zdrojové napojení o proměnlivou viditelnost a noční lampy, svědeckou výzvu k zastavení, světlomety a průběh poškození vozidla, dostupnost pokračování z hlavního menu a konfigurovatelný čas. Následná kontrola opravila zápis cesty v pravidlech UBT a zachování venkovní pozice při načtení hry. Referenční sada má 15 scénářů a opakovaný Blender export vytvořil totožný manifest. Prošly přenositelné C++ testy pod UBSan, GIS a kontrola pravidel stagingu v samostatném C# překladači. [Výsledky](TEST_REPORT.md)

První skutečné ověření vyžaduje Windows s UE 5.9.0. Po `-CompileOnly` a lehkém centru spusť `Build-Windows.ps1 -RunAutomation -Launch` a podle protokolu projdi novou hru, školu, BALA, návrat, uložení a načtení. Potom ověř kolize prahů, morphy a výkon. Autobusy, vlaky, další ověřené dopravní úseky a mobilní policejní pronásledování zůstávají otevřené. [Protokol průchodu](LIFE_SIMULATION.md)

## V0.6.1 · převzetí Worku

Vzdálená větev už obsahovala `138586c`, který přenesl produkční dodávku `60db676` nad `e64706d`. Kontrola potvrdila shodu katalogu, podkladů a zdrojových nástrojů. Nový import napojuje statické varianty šesti aut na stávající okruh Codexu a osazuje šest fasád přesně na existující kotvy RÚIAN. Ověření katalogu prošlo pro 284 odkazů a 27 kontrolních součtů WAV. Kolize a běh mapy čekají na UE.

Commit `a2bd6d4` přidal konfiguraci vozů Chaos ze šesti skeletů, dvě kolizní obálky pro každý model, import LOD s kontrolou morphů a výměnu zaparkovaného vozu přes telefon. Uložený stav rozlišuje poškození jednotlivých modelů a načítá i původní záznamy Lípy. Čerstvý audit v Blenderu prošel pro 18 automobilových LOD, 33 LOD postav, devět animačních klipů a dvě obálky každého vozu.

Další milník připojil modely hráče a chodců, devět připravených akcí a zvukovou banku s motorovými, interakčními a povětrnostními událostmi. Telefon používá pózu při pozastavení hry. Dosednutí bot při animaci a přesný úchop kliky a sedadla se musí ověřit v UE.

Commity `0938a0b` a `b420808` jsou na integrační větvi. Staging sjednotil pomocný uzel skeletů, přizpůsobil základ koster aut Chaosu a opravil prodloužení klipů vzniklé při reexportu. Ověřený reimport zachoval 18 automobilových LOD s 12 morphy, 33 LOD postav a délky devíti klipů. Přibylo městské a horské kolo, prohlídky Pomezí a Vltavy s funkčními dveřními transformacemi a podlahou, a připravený editorový test plné mapy včetně serializace stavu aut.

První skutečný krok na Windows je příprava obou cílů pomocí `-CompileOnly`, pak `-Lightweight -RunAutomation` a `-PrepareOnly -RunAutomation` pro plnou mapu. Před vytvořením balíku zkontroluj osy, dosednutí a fyziku v praxi, odchoď celý studentský den a ulož a znovu načti poškozený vůz. Provoz autobusů a vlaků čeká na ověřený průjezdný profil a návaznou trasu. [Protokol a stav testů](TEST_REPORT.md)

Souběžné commity `822928f` a `b030a16` doplnily nativní materiály, pozice kol u stojanu, sedícího řidiče, světelné materiály a diagnostické volby. Sloučení zachovává obě historie, jednu dávku pro import plné mapy a existující simulátor. Používá zkoušenou polohu kol u stojanu, nativní paletu Worku a výpočet sedadla. Porovnání názvů a morphů platí pro sjednocený staging.

## V0.7 · audit výchozí hry

Výchozí `e80af9b` jsem ověřil proti GitHubu. Nová větev je `codex/v07-advanced-living-world`. Audit reprodukoval přijetí chybné otevírací doby a našel přetečení při srovnání krajních časů. C++ pravidla byla opravena, načítání odmítá nečíselný čas a poškozené transformace. Formát existujícího uložení zůstává čitelný. Příkaz `python3 Tools/Tests/run_portable_checks.py` sdružuje kontrolu zdrojů, dat a nativních pravidel. Šablona vlastního Windows runneru nově umí spustit jen kompilaci obou cílů. V cloudu chybí Unreal Engine i Windows toolchain.

V plné mapě používá stávající simulátor šest průjezdových itinerářů přes 23 směrových pruhů. Generátor kontroluje opačné směry, společné uzly OSM, asfalt a dlažbu, bariéry, koleje a sklon. Řidiči používají odlišné itineráře a u křižovatek sdílejí přednostní rezervaci. Původní parkovací příjezd je zapojený přes pilotní trasu. Argument `-PilotTraffic` zachovává srovnávací provoz. Přenositelné testy ověřily výlučné obsazení syntetické křižovatky, průjezdy obou směrů, noční hustotu a determinismus.

Pomezí má fiktivní přípoj mezi dvěma evidovanými body u nádraží. GIS ověřil přibližně 76,2 m po Hrdinů a Průmyslové proti povrchu vozovky a bariérám. Zdroj hry propojuje nástup v čase odjezdu, jízdenku z původní ekonomiky, předvedení kabiny s cestujícími a výstup v cíli. Vltava má vizuální průjezd a zastavení na přibližně 375,2 m skutečné osy. Nástup do pravidelného vlaku a fyzické kolize závisejí na výškách a průjezdném profilu. Původní samostatná prohlídka vlaku zůstává u nádraží. C++ test ověřil časové stavy, obracení autobusu, intervaly a další den.
