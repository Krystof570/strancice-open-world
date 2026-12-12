# Sestavení Windows

Cílový nástroj je Unreal Engine 5.9.0 a cílový balík Win64 Development. Kompilace této větve v cílovém editoru čeká na ověření. Přípravu i sestavení provádí PowerShell skript [Build-Windows.ps1](Tools/Unreal/Build-Windows.ps1).

## Instalace

- Unreal Engine 5.9.0 nainstalovaný s podporou Windows. V binárkách ověř `UnrealEditor.exe`, `UnrealEditor-Cmd.exe`, `Build.bat` a `RunUAT.bat`. Launcherová instalace obsahuje Unreal Build Tool a Automation Tool. [UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- Visual Studio 2022 17.14 nebo Visual Studio 2026 s pracovní sadou Game development with C++. Epic pro 5.9 doporučuje MSVC 14.50 a Windows SDK 10.0.26100.0. [Windows a Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.9)
- Git a Git LFS, externí Python 3.12 x64 a Blender 4.3 nebo novější s exportérem FBX. Skript vytvoří Python venv a nainstaluje závislosti z `Tools/Unreal/requirements.txt`. Unreal používá vlastní Python pro editorový import. Pro samostatnou kontrolu geodat na Linuxu použij systémový Python a závislosti z [předání](HANDOFF.md).
- Pro grafické ověření nainstaluj aktuální ovladač GPU pro DirectX 12. Proveď běžný start editoru na obrazovce a ponech místo pro odvozenou cache, mapy, cook, distribuční složku a ZIP. [Hardwarové požadavky UE](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine?application_version=5.9)

Ze stávajícího klonu spusť příkazy z kořene.

```powershell
git lfs install
git switch codex/first-playable
git lfs pull
```

## Příprava map a první kontrola

```powershell
.\Tools\Unreal\Build-Windows.ps1 `
    -EngineRoot 'C:\Program Files\Epic Games\UE_5.9' `
    -BlenderExe 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe' `
    -PrepareOnly
```

Pokud `python.exe` v PATH ukazuje na jinou verzi, předej úplnou cestu k Pythonu 3.12 x64 přes `-PythonExe`. Skript sestaví cíl editoru a spustí dávkovou přípravu obsahu. Z dostupných souborů vznikne detailní mapa `/Game/Strancice/Maps/L_Strancice_GeoTest` a samostatná kontrolní mapa `/Game/Strancice/Maps/L_Strancice_WideTest`. Parametr `-SkipWide` u další iterace vynechá širokou mapu. Před grafickou kontrolou počkej na dokončení kompilace shaderů. Postup kontroly souřadnic je v [předání](HANDOFF.md).

```powershell
& 'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' `
   (Resolve-Path .\Unreal\StranciceOpenWorld.uproject).Path `
   /Game/Strancice/Maps/L_Strancice_GeoTest -log
```

Pro záznam rozdílů spusť přípravu dvakrát a porovnej počty aktorů, data a výstup logu. Automatické ověření v Unreal spustí `-RunAutomation`. Po přípravě spusť v editoru Play In Editor a zaznamenej výsledky z [testovací matice](TEST_REPORT.md).

## Balík Development

```powershell
.\Tools\Unreal\Build-Windows.ps1 `
    -EngineRoot 'C:\Program Files\Epic Games\UE_5.9' `
    -BlenderExe 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe' `
    -OutputDirectory 'C:\Builds\Strancice' `
    -RunAutomation -Launch
```

Kompilaci, cook, staging a balíček Windows provádí Unreal Automation Tool. `-Launch` otevře výslednou hru mimo editor. ZIP `StranciceOpenWorld-Windows-x64-Development.zip` vznikne v podsložce s časovým razítkem pod `-OutputDirectory`. Výchozí `StranciceBuild` leží vedle klonu. Logy importu a automatizace jsou v `Unreal/Saved/Strancice/Logs/<čas>`. ZIP musí obsahovat celou distribuční složku včetně EXE a dat. Před převzetím ověř start z rozbalené kopie, hratelnou mapu, ovládání, jízdu, menu a log. Přilož protokol, revizi zdrojů a skutečnou verzi enginu. Distribuční archiv předej jako release artefakt nebo samostatný soubor mimo Git. [Packaging Unreal Projects](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project?application_version=5.9)

Aktivní tarif, volný prostor a měsíční přenos Git LFS vlastníka zatím nebyly potvrzeny. Při pozdějším verzování větších Unreal balíčků ověř dostupnou kapacitu ještě před nahráním. [Limity LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) · [účtování](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)

Kompilace UE, import a distribuce mají stav neprovedeno na této Linux instanci. Zjištěné prostředí a kontrolní body jsou v [testovací zprávě](TEST_REPORT.md).
