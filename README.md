# Strančice Open World

Originální PC hra v Unreal Engine 5 zasazená do Strančic. Větev `codex/first-playable` přidává zdrojový C++ projekt pro Unreal Engine 5.7 a přípravu hratelné mapy centra o rozloze 500 × 500 m. Výškopis a stavební podklady vycházejí ze skutečných Strančic v měřítku 1:1.

- [Předání pro Codex](HANDOFF.md)
- [Stav vývoje](PROJECT_STATE.md) a [roadmapa](ROADMAP.md)
- [Kontrolní mapa](Geo/References/Strancice_kontrola_mapy.png) a [provedené testy](TEST_REPORT.md)
- [Geografická data](Geo/Processed), [3D podklady](Assets/Generated) a [materiály](Assets/Materials)
- [Zdroje dat](DATA_SOURCES.md), [inventář modelů](ASSET_MANIFEST.md) a [licence](THIRD_PARTY_LICENSES.md)
- [Sestavení pro Windows](BUILD_WINDOWS.md) a [zadání pro Work](WORK_REQUESTS.md)

Kontroly geodat a Blender modelů prošly. Editorový import, herní test a Windows sestavení čekají na ověření v Unreal Engine 5.7.

© Zeměměřický úřad / ČÚZK · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)  
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0  
Vybrané PBR textury [ambientCG](https://ambientcg.com/) · CC0 1.0

Vizuální větev rozšiřuje centrum o detailnější exteriéry veřejných staveb, nádraží, vegetaci a vybavení ulic. [Předání vizuálních assetů](VISUAL_HANDOFF.md) · [Blender náhledy](Geo/References/VisualReview/) · [Inventář](ASSET_MANIFEST.md)

Integrační větev `codex/visual-integration` připravuje samostatnou vizuální mapu V0.4 se zdrojovými podklady Worku. Postup přípravy a spuštění je v [BUILD_WINDOWS.md](BUILD_WINDOWS.md).
