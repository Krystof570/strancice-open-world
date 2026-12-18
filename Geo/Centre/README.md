# Náměstí Emila Kolbena a nádraží

![Průhled k hodinám](Previews/Hodiny_After.jpg)

Úprava z 15. 12. 2026 vychází z `edb94d0`. Tři bloky náměstí mají nové fasády včetně oblouků, balkonů, zábradlí a štítu s hodinami. Před nádražím přibyla dlažba, vstupní brána a název stanice. Stará stříška směrem do Sokolské je skrytá. Přístřešek u kolejí zůstal.

| Kamera | 14. 12. | 15. 12. |
|---|---|---|
| Hodiny | [Před](Previews/Hodiny_Before.jpg) | [Po](Previews/Hodiny_After.jpg) |
| Podloubí | [Před](Previews/Podloubi_Before.jpg) | [Po](Previews/Podloubi_After.jpg) |
| Nádraží | [Před](Previews/Nadrazi_Before.jpg) | [Po](Previews/Nadrazi_After.jpg) |
| Vchod do stanice | [Před](Previews/Vstup_Before.jpg) | [Po](Previews/Vstup_After.jpg) |
| Výlohy | [Před](Previews/Obchody_Before.jpg) | [Po](Previews/Obchody_After.jpg) |
| Přístup z Revoluční | [Před](Previews/Revolucni_Before.jpg) | [Po](Previews/Revolucni_After.jpg) |
| Náměstí z výšky | [Před](Previews/Celek_Before.jpg) | [Po](Previews/Celek_After.jpg) |
| Sokolská | [Před](Previews/Sokolska_Before.jpg) | [Po](Previews/Sokolska_After.jpg) |

Každá dvojice porovnává dva rendery modelu v Cycles. Obě verze mají shodnou polohu, rotaci, ohnisko, rozlišení, vzorkování a sedm neutrálních náhrad chybějících normálových map. [Kontrolní součty a změny](renders.json) · [Zdroje pohledů](../../REFERENCE_AUDIT.md)

## Co lze ověřit

[Plán](plan.json) vychází z RÚIAN 27498506, 26715023, 26715031 a 14544679. Souřadnice se počítají v metrech na východ a na jih od bodu E 475997, N 5533933 v EPSG 25833, s výškovým počátkem 425 m Bpv. Blender používá záporné Y pro jih. Přesnost A se vztahuje jen na zdrojové půdorysy. Rozměry balkonů, průchody, záhony, druhy stromů, umístění a názvy výloh jsou přibližné. Štíty obchodů nepoužívej jako seznam skutečných provozoven.

[Výpis scény](build.json) obsahuje 95 nových skupin geometrie, 271 instancí zeleně a 50 skrytých původních objektů. Počty 34 oblouků, 308 okenních jednotek, 27 balkonů a 22 schodišť popisují model. Výška stupňů vychází z rozdílu mezi terénem a prahem. 

## Reprodukce

Z kořene projektu se sestavenou [výchozí scénou](../../DIGITAL_TWIN_HANDOFF.md) spusť následující příkazy. Doporučený Blender je 4.3.2. Galerie využívá Pillow a existující snímky.

```sh
python Tools/Blender/Centre/plan.py
blender -b Saved/V075/Strancice_V075.blend --python-exit-code 1 -P Tools/Blender/Centre/centre.py
blender -b Saved/Centre/Strancice_Centrum.blend --python-exit-code 1 -P Tools/Blender/Centre/check_centre.py
blender -b Saved/Centre/Strancice_Centrum.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/portable.py -- Saved/Review/Strancice_V075_Centrum.blend
python Tools/Blender/Centre/gallery.py
```

Pro nové snímky použij `Tools/Blender/Centre/render_centre.py` s `-- Before` na základní scéně a `-- After` na scéně centra. Poté zopakuj poslední příkaz. Pro nové exporty spusť `Tools/Blender/Centre/export_centre.py` na scéně centra. Při dalším sestavení se mohou změnit časová razítka a kontrolní součty souborů FBX.

## Přenos do enginu

[Manifest](../../Assets/Source/DigitalTwin/Centre/exports.json) obsahuje 12 dílů, každý ve FBX i GLB, barevné vzorky a posuny `anchor_cm`. Vyber jeden formát. Každý díl přesuň jednou na uvedenou pozici v centimetrech. Shodné kotvy v rámci skupiny jsou záměrné. Skupiny `replace_visual` nahrazují celé vizuální kolekce podle ID budovy včetně zachovaných částí střech. `add_visual` přidává doplňky. Instancím patří prototypy ze [základního manifestu](../../Assets/Source/DigitalTwin/exports.json). Procedurální materiály Blenderu se do těchto vzorků nepřenášejí.

[Zpětné načtení](roundtrip.json) ověřilo všech 24 souborů v Blenderu. Před zapnutím v UE je nutné oddělit původní viditelnou geometrii od kolizí. Import celku přes původní průčelí by zdvojil povrchy. Předchozí volitelný import UE proto tuto vrstvu automaticky nezapíná.
