# Stav projektu

## V0.4.3 · Sestavený svět v Blenderu

Aktualizace 12. prosince 2026 · větev `work/complete-world` · cílový Unreal Engine 5.9.0 na Windows.

Geografická sestava spojuje 500 m centrum a 2 016 m výřez do jednoho editovatelného Blender souboru s mapovaným terénem, 959 objekty RÚIAN, nádražím, vegetací, mobiliářem, Lípou s kabinou a čelním vozem Vltava. Obsahuje tři FBX náměstí s metrickými kotvami, prototyp hráče a osm syntetických smyček. Blender a GIS kontrola proběhly. Převzetí prostředí a hratelnosti v UE čeká na Windows. Technické detaily, opakování a omezení jsou v [předání](Geo/CompleteWorld/README.md). [Průběh](WORK_PROGRESS.md)

## Historie V0.3–V0.4.2

Aktualizace 11. prosince 2026 · větev `codex/first-playable` · cílový Unreal Engine 5.7.

| Etapa | Stav | Doklad |
|---|---|---|
| V0.0 Technická příprava | Připravená | Pracovní větev, Git ignorování a LFS pravidla, volba UE 5.7, návody a oddělení rolí |
| V0.1 Geografická mapa | Datový základ znovu ověřený mimo UE. Ověření v UE čeká. | 2 016 × 2 016 m, RÚIAN + OSM ve dvou GPKG, exporty 16bit, ortofoto a 384 terénních profilů |
| V0.2 Detailní zóna | Ověřené stavební pláště. Veřejné fasády čekají na reference. | 500 × 500 m, 171 exportovaných plášťů, 3 samostatně exportované veřejné stavby a 2 sady PBR textur |
| V0.3 Hratelný průchod | Zdrojová implementace a příprava map v repozitáři. Hratelný milník čeká na ověření. | Projekt UE 5.7, pipeline pro import, prototyp základní hratelnosti a skript pro win64. Provedené a čekající kontroly v [testovací zprávě](TEST_REPORT.md). |
| V0.4–V1.0 | Plánované | Podmínky v [roadmapě](ROADMAP.md) |

První detailní čtverec pokrývá náměstí, nádraží, Sokolskou a centrální část Revoluční. Nádraží je referenční bod, kolejové osy a mapované plochy nástupišť. Další části Revoluční jsou v širším výřezu. Oficiální správní hranice je v RÚIAN vrstvě municipality. Herní čtverec je samostatný návrh.

OSM, RÚIAN, DMR a ortofoto mají společné CRS. Podklady pokrývají reliéf, povrch a polohopis. Fasády, vstupy, přesná šířka běžných vozovek, výšky obrubníků, mostovky, železniční svršek a rozmístění mobiliáře potřebují referenční doplnění. Podmínky převzetí jsou v [zadání pro Work](WORK_REQUESTS.md).

| Nástroj | Zjištěná dostupnost |
|---|---|
| Systém | Debian 13 Linux x86_64, 7,5 GiB volného disku a 9,7 GiB RAM. Grafické zařízení `/dev/dri` v instanci chybí. |
| Git, Git LFS | 2.56.1 a 3.6.1. Aktivní kapacita LFS vlastníka nebyla potvrzena. |
| Python, GIS, Blender | Python 3.13.5 s osgeo pro GIS, GDAL 3.10.3, Blender 4.3.2 headless. Geografická a exportní kontrola proběhla. |
| C++ | Dostupný GNU g++ 14.2.0. Clang a nástroje potřebné pro UE nebyly nalezeny. |
| Unreal | Unreal Engine 5.7, UnrealEditor, UnrealEditor-Cmd, Unreal Build Tool a Automation Tool nebyly nalezeny. Kompatibilita pluginů v běžícím editoru čeká na ověření. |
| Windows | Visual Studio 2022 a Windows SDK v instanci chybí. Přenosný PowerShell 7.5.4 ověřil syntaxi skriptu a odmítnutí spuštění buildu na Linuxu. |

První ověření ve vybaveném prostředí začíná vytvořením úrovně, porovnáním kontrolních bodů s podklady a reimportem budov. Herní test následuje po ověření kolizí a napojení silnic. Postup a kritéria pro převzetí balíku jsou v [sestavení Windows](BUILD_WINDOWS.md).

## Vizuální větev work/visual-quality

Přírůstek obsahuje editovatelné exteriéry sedmi georeferencovaných staveb v 1:1, 8 architektonických modulů, 6 kusů mobiliáře, 2 varianty listnatých stromů s LOD a trsnatou trávu, 3 sady 2K PBR, exteriér automobilu Lípa 1.6 se skeletovým FBX a 9 zvukových souborů.

Nádraží, sokolovna a obecní dům mají více fotografických pohledů. Převzaté jsou znaky veřejných fasád a střech, přičemž z fotografií odvozené výšky a rozměry otvorů jsou pracovní proporce. Škola a tři bloky náměstí vyžadují přesnější referenční převzetí některých průčelí. Automobil má hotový exteriér a čtyři rigidně vážená kola podle existující kostry. Geografická a výšková data i mechaniky jsou převzaty ze zdrojové větve. Import assetů do UE, kolize a vizuální kontrola z kamery spojité úrovně jsou další krok [předání](VISUAL_HANDOFF.md).

## V0.4.2 Rozšíření prostředí

Větev `work/environment-expansion` navazuje na `work/visual-quality` (`8857fcd`). Přidává vizuální vrstvy zkušebního okruhu, kolejový svršek a dvě plochy nástupišť, 12 plášťů zástavby na půdorysech RÚIAN, vegetaci, mobiliář, kabinu Lípy a čelní vůz fiktivní jednotky Vltava. Aktiva jsou v metrech a používají stávající geografický počátek a výškový referenční bod. Kolize a herní kód přebírá zdrojová větev.

Blender a geografické kontroly proběhly. Převzetí v UE 5.7, výkon, přesné výšky nástupišť a úplná shoda se současnými uličními fasádami čekají na ověření. [Technické předání V0.4.2](ENVIRONMENT_HANDOFF.md)
