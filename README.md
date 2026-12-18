# Strančice Open World

**V0.7.5 · Náměstí, nádraží a škola · 18. 12. 2026**

![Náměstí Emila Kolbena, pohled k hodinám z pracovní scény](Geo/Centre/Previews/Hodiny_After.jpg)

[Osm pohledů na centrum](Geo/Centre/README.md) · [Šest pohledů na školu](Geo/School/README.md) · [Sestavení 3D procházky, galerie a scény](DIGITAL_TWIN_HANDOFF.md)

Prohlídka funguje offline na výřezu přibližně 426 × 411 m. Přepíná deset výchozích stanovišť a podporuje pohyb klávesnicí i dotykem. V [prohlídce](Geo/School/README.md#procházka-ve-webovém-prohlížeči) zapneš tlačítkem s baterií úsporný režim. Půdorysy budov pocházejí z RÚIAN. Část fasád a výšek je odhadnutá. Pro srovnání verzí jsou k dispozici dvojice renderů ze stejné kamery. Herní integrace a výkon na Windows zatím čekají na ověření.

Pracovní verze V0.7.5 obsahuje editovatelnou mapu Strančic v měřítku 1:1 na výřezu 2 016 × 2 016 m. Hra cílí na Unreal Engine 5.9.0 na Windows. Nové detaily u rybníka, školy a v Revoluční byly ověřené v Blenderu.

- [V0.7.5 · sestavení scény, galerie a exportů](DIGITAL_TWIN_HANDOFF.md)
- [17 záběrů před úpravou a po ní](Geo/DigitalTwin/Previews/README.md)
- [59 ulic](STREET_COVERAGE.md) · [zdroje a přesnost](REFERENCE_AUDIT.md) · [testy a omezení](TEST_REPORT.md)
- [V0.6.1 · sjednocená větev a první spuštění](INTEGRATION_V061.md)
- [Otevření Blender mapy a předání do UE](Geo/CompleteWorld/README.md)
- [Průběh dodávky Worku](WORK_PROGRESS.md) a [rendery](Geo/CompleteWorld/Previews)
- [Pilot chodců a dopravy V0.5](LIVING_WORLD.md)
- [Průběh integrace Codexu](CODEX_PROGRESS.md) a [vzdálené sestavení Win64](BUILD_REMOTE.md)
- [Předání pro Codex](HANDOFF.md)
- [Stav vývoje](PROJECT_STATE.md) a [roadmapa](ROADMAP.md)
- [Kontrolní mapa](Geo/References/Strancice_kontrola_mapy.png) a [provedené testy](TEST_REPORT.md)
- [Geografická data](Geo/Processed), [3D podklady](Assets/Generated) a [materiály](Assets/Materials)
- [Životní scénáře V0.6 a ověření studentského dne](LIFE_SIMULATION.md)
- [Zdroje dat](DATA_SOURCES.md), [inventář modelů](ASSET_MANIFEST.md) a [licence](THIRD_PARTY_LICENSES.md)
- [Sestavení pro Windows](BUILD_WINDOWS.md) a [zadání pro Work](WORK_REQUESTS.md)

Kontroly geodat a Blender modelů prošly. Editorový import, herní test a Windows sestavení čekají na ověření v Unreal Engine 5.9.0.

© Zeměměřický úřad / ČÚZK · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)  
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0  
Vybrané PBR textury [ambientCG](https://ambientcg.com/) · CC0 1.0

Vizuální větev rozšiřuje centrum o detailnější exteriéry veřejných staveb, nádraží, vegetaci a vybavení ulic. [Předání vizuálních assetů](VISUAL_HANDOFF.md) · [Blender náhledy](Geo/References/VisualReview/) · [Inventář](ASSET_MANIFEST.md)

Integrační větev `codex/visual-integration` připravuje samostatnou vizuální mapu V0.4 se zdrojovými podklady Worku. Postup přípravy a spuštění je v [BUILD_WINDOWS.md](BUILD_WINDOWS.md).
