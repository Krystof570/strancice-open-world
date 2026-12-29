# Strančice Online V0.8 · webová hra

Základ tvoří ověřená webová V0.7.7.1 (`ebfbe59`) a zpracovaná geodata tohoto projektu. Výstup běží z místního souboru v Chromu s WebGL 2. Projekt Unreal, hlavní větev i původní zdroje zůstávají oddělené. Větve se simulací a policií pro Unreal nebyly sloučeny do webového kódu.

## Sestavení z kořenového adresáře repozitáře

```sh
python Tools/Blender/Playable/v08/build.py Strancice_V077_hra.zip
node Tools/Blender/Playable/v08/checks.cjs
```

Potřebuješ Python 3.10+, soubory v Geo/Processed, adresáře Walk a Playable a původní sestavenou V0.7.7 nebo V0.7.7.1 jako HTML nebo ZIP s herním HTML. Ta slouží jako zdroj předpočítaných modelů centra, vozidel a výškové mřížky. Pro obnovu cache z původních zdrojů viz [předchozí sestavení](../README.md). V0.8 jako vstup nepoužívej. Videa, fotografie ani soukromá data nejsou potřeba. Výstup je `Saved/Review/Strancice_V08.html`. Přepínač `--baseline` sestaví pro porovnání původní V0.7.7.1.

Testy v prohlížeči potřebují Node.js, balíček playwright-core a proměnnou CHROMIUM_PATH s cestou ke Chromu. QA_OUTPUT je volitelná místní složka pro snímky. Měření vyžaduje hardwarově akcelerované WebGL 2.

```sh
node Tools/Blender/Playable/v08/browser.cjs
node Tools/Blender/Playable/v08/perf.cjs V08
```

## Hraní

Klikni do scény, rozhlížej se myší a choď pomocí WASD. Esc uvolní kurzor. Ve spodním přepínači najdeš 42 pohledů. M otevře mapu, kliknutí u bodu nastaví cíl. U vstupu do výtahu stiskni V nebo zelené tlačítko. Přivolání, nástup a výstup proběhnou automaticky. U modrého auta stiskni E, za jízdy C přepíná kameru, mezerník brzdí a R vrací auto na okruh. Ovládání kamery i uložená citlivost vycházejí z opravy V0.7.7.1.

## Pro další vývoj

- [Stav 76 úseků](COVERAGE.md) obsahuje jen popisy míst a úkoly. Soukromá evidence má odpovídající čísla.
- land.py zachovává počátek a měřítko projektu. Kladné ID označuje RÚIAN, záporné doplněk OSM. Dvoumetrový výškový rastr obklopuje původní půlmetrovou mřížku centra. Vypočítané výšky budov, barvy, typy střech, šířky cest a ploty jsou návrhy.
- land.js, surfaces.js a batch.js řídí načítání okolí, dvě úrovně detailů a vykreslování viditelných částí. Komprimované bloky jsou v HTML. Do paměti grafické karty se nahrává okolí hráče. Materiály používají výpočty v shaderu bez fotografických textur.
- shafts.py, lifts.js a centre.js doplňují původní centrum. streets.js obsahuje místní úpravy, places.js výchozí kamery. Novou kameru vždy otestuj po načtení i po přesunu přes původní hranici.
- Další priorita je ověřit výšky a kolize přístupů ke stanici, opravit nároží u obchodu, doplnit zdi u přejezdu a jednotlivé domy podle potvrzených půdorysů. Projít hrany starého výřezu včetně přechodu chodníků. Nepřidávat spojnice mezi neověřenými body. Dopravní simulace zůstává na původním okruhu.

Geodata © ČÚZK a Zeměměřický úřad, CC BY 4.0. © OpenStreetMap contributors, ODbL. Podrobnosti viz Geo/Processed/geodata_manifest.json. Zobrazené modely jsou zjednodušené.
