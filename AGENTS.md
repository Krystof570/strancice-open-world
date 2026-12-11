# Spolupráce na Strančice Open World

- Core tým pracuje ve stávajícím soukromém repozitáři. Vývoj probíhá v samostatných větvích. Tato větev je work/geodata-foundation.
- Work odpovídá za GIS, podklady, referenční výzkum, přesnost a předání. Codex odpovídá za projekt UE, import, hraní, testy a Windows sestavení.
- Cílem je originální singleplayer hra pro Windows, měřítko 1:1 a první testovací mapa kolem centra. Engine pro první import je UE 5.7. Přechod na jinou řadu zaznamenej s výsledkem ověření. Použij C++, Blueprints, Enhanced Input, Chaos Vehicles, World Partition a podle přínosu PCG, HLOD, Nanite a Lumen.
- Geo/config/aoi.json stanoví hranice a metrickou referenci. Geo/Processed/geodata_manifest.json je strojový výstup s transformací a původem dat. Změnu transformačního kontraktu provázej aktualizací HANDOFF.md a čerstvým testem.
- Šetři původ jednotlivých vrstev. OSM geometrii udržuj samostatně od dat ČÚZK a průběžně kontroluj licenční povinnosti pro distribuci. Zachovej autorství v podkladech i aplikaci.
- Půdorysy, výškové odhady a ručně potvrzené detaily eviduj samostatně. Do hry nevkládej skutečné obyvatele, citlivé osobní údaje ani soukromé interiéry. Herní postavy, mise, grafika a značky tvoř jako originální herní obsah.
- Aktualizuj PROJECT_STATE.md, TEST_REPORT.md a CHANGELOG.md podle toho, co lze doložit. Za import, build, hratelnost či grafické zlepšení eviduj skutečný výsledek a verzi.
- Geo/Raw je místní cache. Snapshot zpracovaných dat má v Git normální malé soubory. Velké zdrojové assety patří do Assets/Source a Unreal balíčky .uasset / .umap do LFS. Před větším LFS uploadem ověř kapacitu u vlastníka.
- Přístupové údaje ponech v prostředí. Závislosti a placené služby používej v rámci schváleného rozsahu.
