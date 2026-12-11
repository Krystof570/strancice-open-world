# Sestavení Windows

Pro první iteraci byl jako cílová verze zvolen Unreal Engine 5.7. Připrav instalaci přes Epic Games Launcher, Visual Studio 2022 17.14 s Game development with C++, MSVC v143 a Windows SDK 10.0.22621.0 nebo novější. Nastav Git LFS pro Unreal balíčky a používej pracovní větev. [UE 5.7](https://www.unrealengine.com/news/unreal-engine-5-7-is-now-available) · [Windows a Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.7).

    git lfs install
    git switch work/geodata-foundation
    git lfs pull

První sestavení závisí na vytvoření a ověření Unreal projektu a úrovně podle [HANDOFF.md](HANDOFF.md). Po nastavení Game Default Map zvol v editoru Platforms > Windows > Package Project. Pro první test použij Development a čistý výstupní adresář. Spusť vytvořené EXE mimo editor, projdi úroveň a zaznamenej log i verzi. Výstupní složku s přidruženými soubory archivuj společně. [Packaging Unreal Projects](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project?application_version=5.7)

GitHub dokumentuje maximum LFS souboru 2 GB na Free/Pro, 4 GB na Team, 5 GB na Enterprise Cloud. Zahrnuté úložiště a měsíční stahování u Free/Pro mají po 10 GiB. Aktivní tarif a využití vlastníka nebyly ověřeny. Větší opakovatelná geodata drž jako zdrojovou URL a skript. [Limity LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) · [účtování](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)

Stav této větve je před prvním Unreal buildem. Dávkový Blender export a GIS QA lze provést nezávisle na instalaci editoru.
