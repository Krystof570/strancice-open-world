# Sestavení Windows

Cílový nástroj je Unreal Engine 5.9.0 a cílový balík Win64 Development. Přípravu i sestavení provádí PowerShell skript [Build-Windows.ps1](Tools/Unreal/Build-Windows.ps1).

## Nejkratší postup

V PowerShellu v kořeni klonu větve `codex/v061-complete-integration` spusť postupně následující příkazy.

```powershell
.\Tools\Unreal\Test-WindowsReadiness.ps1
.\Tools\Unreal\Build-Windows.ps1 -CompileOnly
.\Tools\Unreal\Build-Windows.ps1 -Lightweight -RunAutomation
```

Lehký balík vaří původní hratelné centrum `L_Strancice_GeoTest` o ploše 500 × 500 m. Široký svět, vizuální centrum, jeho vegetace, nové audio a prototyp hráče se nepřipravují. Spusť `Play Centre Ultra Low.cmd` z rozbalené složky Windows. Tento spouštěč volí DX11, 1280 × 720, profil Ultra Low se 60 % renderovacího rozlišení, bez Lumen, Nanite a virtuálních stínů. Přepnout lze také v menu. Z běžné instalace se použije DX12, který dovoluje vyšší režimy.

```powershell
.\Tools\Unreal\Build-Windows.ps1 -RunAutomation
```

Plný balík obsahuje centrum, vizuální centrum a `L_Strancice_CompleteWorld`. Používej spouštěče `Play Complete World.cmd` a `Play Visual Centre.cmd`. Oba profily ukládají ZIP, kontrolní SHA-256 a připravenou distribuční složku do `%LOCALAPPDATA%\Strancice\Builds\<čas>`. `-Launch` otevře hru, start a hratelnost potvrď samostatně. `-SkipCompleteWorld` připraví pouze dosavadní dvě detailní mapy. `-SkipWide` vynechává starý kalibrační Landscape širokého výřezu.

Cestu k UE skript hledá v `UE_5_9_ROOT`, v instalačním záznamu Epicu a ve standardní složce. Blender hledá v PATH a ve standardním instalačním adresáři. Nestandardní instalace lze určit přes `-EngineRoot`, `-BlenderExe` a `-PythonExe`. [Provoz na vzdáleném stroji](BUILD_REMOTE.md)

## Instalace

- Unreal Engine 5.9.0 nainstalovaný s podporou Windows. V binárkách ověř `UnrealEditor.exe`, `UnrealEditor-Cmd.exe`, `Build.bat` a `RunUAT.bat`. Launcherová instalace obsahuje Unreal Build Tool a Automation Tool.
- Nainstaluj Visual Studio s pracovní sadou Game development with C++, MSVC a Windows SDK ve verzích podporovaných konkrétní instalací UE 5.9.0. Dříve použitý konfigurační předpoklad pro UE 5.7 byl VS 2022 17.14 / MSVC v143 / SDK 10.0.22621.0 nebo novější. Kompatibilita těchto verzí s UE 5.9.0 čeká na ověření. [Windows a Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine)
- Git a Git LFS, externí Python 3.12 x64 a Blender 4.3 nebo novější s exportérem FBX. Skript vytvoří Python venv a nainstaluje závislosti z `Tools/Unreal/requirements.txt`. Unreal používá vlastní Python pro editorový import. Pro samostatnou kontrolu geodat na Linuxu použij systémový Python a závislosti z [předání](HANDOFF.md).
- Pro grafické ověření nainstaluj aktuální ovladač GPU pro DirectX 12. Proveď běžný start editoru na obrazovce a ponech místo pro odvozenou cache, mapy, cook, distribuční složku a ZIP. [Hardwarové požadavky UE](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine)

Ze stávajícího klonu spusť příkazy z kořene.

```powershell
git lfs install
git fetch origin
git switch codex/v061-complete-integration
git lfs pull
```

## Kompilace obou cílů

```powershell
.\Tools\Unreal\Build-Windows.ps1 -EngineRoot 'C:\Program Files\Epic Games\UE_5.9' -CompileOnly
```

Příklad cesty nahraď skutečnou instalační cestou. Skript před kompilací kontroluje přesnou verzi v `Engine/Build/Build.version`. Režim `-CompileOnly` volá UBT pro editor i hru a ukládá jejich logy. Pro tento režim Blender a Python nepotřebuješ.

## Příprava map a první kontrola

```powershell
.\Tools\Unreal\Build-Windows.ps1 `
    -EngineRoot 'C:\Program Files\Epic Games\UE_5.9' `
    -BlenderExe 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe' `
    -PrepareOnly
```

Pokud `python.exe` v PATH ukazuje na jinou verzi, předej úplnou cestu k Pythonu 3.12 x64 přes `-PythonExe`. Skript sestaví cíl editoru a spustí dávkovou přípravu obsahu. Vznikne samostatná vizuální mapa `/Game/Strancice/Maps/L_Strancice_VisualTest`, srovnávací `/Game/Strancice/Maps/L_Strancice_GeoTest` a samostatný široký výřez `/Game/Strancice/Maps/L_Strancice_WideTest`. Parametr `-SkipWide` vynechá široký výřez. `-PrepareOnly -BaselineOnly -SkipWide` připraví původní srovnávací mapu přímo ze stávajících podkladů. Před grafickou kontrolou počkej na dokončení kompilace shaderů. Postup kontroly souřadnic je v [předání](HANDOFF.md).

```powershell
& 'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' `
   (Resolve-Path .\Unreal\StranciceOpenWorld.uproject).Path `
   /Game/Strancice/Maps/L_Strancice_VisualTest -log
```

Pro záznam rozdílů spusť přípravu dvakrát a porovnej počty aktorů, data a výstup logu. Automatické ověření v Unreal spustí `-RunAutomation`. V režimu `-BaselineOnly` se spustí pouze automatizovaná kontrola původní mapy. Plný průchod kontroluje i samostatnou vizuální mapu. Po přípravě spusť v editoru Play In Editor a zaznamenej výsledky z [testovací matice](TEST_REPORT.md).

## Balík Development

```powershell
.\Tools\Unreal\Build-Windows.ps1 `
    -EngineRoot 'C:\Program Files\Epic Games\UE_5.9' `
    -BlenderExe 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe' `
    -OutputDirectory 'C:\Builds\Strancice' `
    -RunAutomation -Launch
```

Kompilaci, cook, staging a balíček Windows provádí Unreal Automation Tool. `-Launch` otevře výslednou hru mimo editor. ZIP `StranciceOpenWorld-Windows-x64-Development-<profil>.zip` vznikne v podsložce s časovým razítkem pod `-OutputDirectory`. Výchozí složka je `%LOCALAPPDATA%\Strancice\Builds`. Logy importu a automatizace jsou v `Unreal/Saved/Strancice/Logs/<čas>`. ZIP obsahuje distribuční složku s EXE, daty zvolených map a odpovídajícími spouštěči. Po rozbalení otevři `Windows/StranciceOpenWorld.exe` a zvol **Hrát**. Pro srovnání spusť exe s argumentem `/Game/Strancice/Maps/L_Strancice_GeoTest`. Před převzetím ověř start z rozbalené kopie, hratelnou mapu, ovládání, jízdu, menu a log. Přilož protokol, revizi zdrojů a skutečnou verzi enginu. Distribuční archiv předej jako release artefakt nebo samostatný soubor mimo Git. [Packaging Unreal Projects](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project)

Aktivní tarif, volný prostor a měsíční přenos Git LFS vlastníka zatím nebyly potvrzeny. Při pozdějším verzování větších Unreal balíčků ověř dostupnou kapacitu ještě před nahráním. [Limity LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) · [účtování](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)

Kompilace UE, import a distribuce mají stav neprovedeno na této Linux instanci. Zjištěné prostředí a kontrolní body jsou v [testovací zprávě](TEST_REPORT.md).

## Kontrola konkrétního Windows počítače

Před prvním během ověř skutečné cesty a verze v PowerShellu na Windows. `$EngineRoot` nastav na nalezenou složku UE. `dxdiag` zaznamená i video paměť a verzi ovladače. Pole `AdapterRAM` ve Win32_VideoController může přetékat přes 4 GiB, proto je pro VRAM nepoužívej.

```powershell
Get-Content (Join-Path $EngineRoot 'Engine\Build\Build.version')
Get-Command blender.exe, python.exe, git.exe -All -ErrorAction SilentlyContinue
git --version
git lfs version
python -c "import struct,sys; print(sys.executable,sys.version,8*struct.calcsize('P'))"
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
& $vswhere -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -format json
$kits = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots').KitsRoot10
Get-ChildItem (Join-Path $kits 'Include') -Directory | Select-Object Name, FullName
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, Size
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, SizeRemaining
Start-Process dxdiag.exe -ArgumentList ('/t "{0}\Strancice-DxDiag.txt"' -f $env:TEMP) -Wait
```

Po kompilaci obou cílů připrav oba detailní levely. V režimu s vizuální mapou skript zkontroluje vazbu V0.4.2 na původní geometrii vozovky a připraví 12 samostatných náhrad budov. Před vytvořením balíku dvakrát ověř opakovatelný import. V editoru a pak v zabalené hře proveď záznam výkonu na profilech Low, Medium, High a Ultra během stejného průjezdu. Použij `stat unit`, `stat RHI` a měření paměti ve Windows. Zachyť náměstí, nádraží, pohled chodce, pohled řidiče a letecký pohled ze skutečné úrovně. Každý snímek spoj s revizí, profilem a logem.

## Pilot V0.5

Při sestavení větve `codex/v05-living-world` zůstávají stejné profily a příkazy. Nejprve ověř obě kompilace pomocí `-CompileOnly`. Lehká mapa spustí pilot až po přidání `-LivingWorld` při přímém spuštění EXE. Ve široké mapě lze oba systémy vypnout argumentem `-NoLivingWorld`. Pro ověření tras přidej `-LivingWorldDebug`. [Popis pilotu a testy](LIVING_WORLD.md)

## Životní scénáře V0.6

Po lehkém centru spusť plnou variantu s `Build-Windows.ps1 -RunAutomation -Launch`. Pro scénáře použij `Play Complete World.cmd`. Argument `-NoLife` spouští původní hru na stejné mapě. Pokud potřebuješ po plném importu ověřit minimální balík, sestav lehkou variantu v čistém pracovním adresáři, aby se dříve vygenerované místnosti nepřidaly při cooku.

Při chybě kompilace začni u `UBT-Editor.log` a `UBT-Game.log`. Blender export místností a editorový import zapisují výstupy pod `Unreal/Saved/Strancice`. `Complete-Import.log` a soubor `complete_import.ok` ukazují, zda import dokončil mapu. Automatizace kontroluje stávající mapové a základní herní kontrakty. Studentský den se ověřuje samostatným průchodem. [Postup kontroly V0.6](LIFE_SIMULATION.md)

## Integrační kontrola V0.6.1

Po první zkoušce lehkého centra spusť `Build-Windows.ps1 -PrepareOnly -RunAutomation`. Příprava ověří katalog Worku, vytvoří kopie skeletů s orientací pro Chaos, připraví díly kol a dopravy v Blenderu a importuje plnou mapu. Kontrola plné mapy ověřuje šest řiditelných modelů a jejich morphy ve všech LOD, šest modelů okolní dopravy, postavy, animace, kola, prohlídky dopravy, zvukovou banku a serializaci rozlišeného poškození vozů. Chybu importu hledej nejdřív v `Complete-Import.log` a výsledek automatizace v `Automation/index.json`.

Po přípravě ověř v Play In Editor všechny tři scénáře a interakce podle testovacího protokolu. Potom spusť `Build-Windows.ps1 -RunAutomation -Launch`. Ověř opětovné spuštění EXE z rozbaleného archivu. Při měření použij stejnou trasu, startovní čas a rozlišení na Ultra Low, Low, Medium, High a Ultra. Zachyť FPS a časy snímků pomocí `stat unit`, údaje o grafické paměti pomocí `stat RHI` a využití RAM včetně výsledku `memreport -full`. Zapiš také CPU, GPU, režim DX11 či DX12, rozlišení a commit. [Testovací protokol](TEST_REPORT.md)
