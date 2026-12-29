# Strančice Online V0.8.2 · web

Vstupem je dodaný offline HTML nebo ZIP verze V0.8 s již indexovaným jádrem. Obsahuje i předpočítané modely centra, avatara, auta a výškovou masku. Použitá verze HTML má SHA-256 `1d2f6db067145b6120febb1ee2f3fc808682b8f5fc6d78eff20b8832dbba76ea`. Sestavení používá místní `Geo/Processed/strancice_osm.gpkg`, původní v08 a úpravy v081. Nepotřebuje přístup na web ani soukromé záznamy.

## Reprodukce

Z kořene repozitáře s Pythonem 3.12 a Node 24. Pro Shapely je nutné GEOS s podporou omezené Delaunayovy triangulace. Prohlížečové skripty používají Chromium na cestě `/usr/bin/chromium`.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 shapely==2.2.0 playwright
P=Tools/Blender/Playable
F=Saved/Review/Strancice_V082.html
B=Saved/Review/Strancice_V081.html
python "$P/v082/build.py" Strancice_V08.zip --baseline
python "$P/v082/build.py" Strancice_V08.zip
node "$P/v08/checks.cjs" "$B"
node "$P/v08/checks.cjs" "$F"
node "$P/v082/world.cjs"
python "$P/v082/verify.py"
node "$P/v082/rides.cjs" Saved/Review/rides.json
node "$P/v082/profiles.cjs"
python "$P/v082/browser.py" "$F"
python "$P/v082/capture.py" "$B" Saved/Review/before
python "$P/v082/capture.py" "$F" Saved/Review/after
python "$P/v082/gallery.py" Saved/Review/before Saved/Review/after Saved/Review/srovnani.html
python docs/v082/stav.py
```

`--baseline` obnoví V0.8.1 podle commitu 9456715 ze stejné vydané V0.8. Hranice pro vykreslování se přepočítají po změně výšek. Nepoužívá se stará meziverze bez indexů. `--reuse` smí při vývoji přeskočit geometrii jen při změně JS nebo shaderů se stejnou vstupní verzí a hotovou místní cache. Po změně dat, terénu, masky nebo výběru fasád proveď celé sestavení. Generované soubory v Saved zůstávají mimo Git.

## Kde co upravit

| Modul | Úloha |
|---|---|
| build.py, geometry.py | Zachování indexů, výměna vybraných trojúhelníků v obou LOD, nové meze vykreslování. |
| terrain.py | Křivka přechodu mezi sítěmi, silniční koridory, štěrkový lem rybníka, chodníky, zúžení u 48026361, vyloučení budov. |
| structures.py | Pět kandidátů OSM, kolizní maska, volba stěny pro vstup, odstranění původního vozu a překrytých střech. |
| facade.py, clearance.js | Pravidla oken a vstupů, okapy, komíny, materiály, kolizní test orientovaného obdélníku a trojúhelníku. |
| bridge.js, places.js | Odhad nivelety mostu 23038563, spodní konstrukce, boční zábradlí, přechod Zahradní. |
| town.js, unit.js | Místní modely, půdorysy, střechy, náves, okolí železnice a původní geometrie tří vozů. |
| integrate082.py, stops.js | Vložení modulů po v081, napojení výškových funkcí, povrchy přejezdu a přímé pohledy. |

Metry se měří od severozápadu. X roste k východu a Z k jihu. Svislá souřadnice Y je oproti Bpv snížena o 425 m. Pozor na rozdíl mezi pořadím pro `m.tri` (X,Y,Z), `m.beam` (X,Z,Y) a lokálním souřadným systémem `frontage`. V mapových datech jsou kladné identifikátory RÚIAN a záporné OSM way.

## Testování

`world.cjs` zavolá skutečné generátory v izolovaném JS prostředí, zkontroluje dveře, vodu, oba okraje, výběr pěších tras, most, zábrany a kolize. Uloží obálky pro nezávislé geometrické měření ve `verify.py`. Ten načte zabalené trojúhelníky až z hotového HTML. `rides.cjs` používá logiku řízení obou verzí. Porovnává sklon pod vozidlem přibližně každých 0,5 m. `profiles.cjs` samostatně zkouší středy linií a vygeneruje 40 míst s nejvyšším rozdílem sklonu.

`browser.py` vykonává hru offline v Chromiu. Parametr `--sample-lift` v testovací kopii omezí počet vykreslených snímků pouze během jízdy kabinou při pomalém softwarovém WebGL. Simulace běží dál. `capture.py` přidá pouze pro měření ovládání kamery, zvýší počet najednou zpracovaných dlaždic a odečte canvas po jejich načtení. Doplňková jména na příkazové řádce vyberou konkrétní záběry. Hodnoty FPS z tohoto postupu nelze vztahovat na hráčův počítač.

[Stav vydání, podklady a omezení](../../../../docs/v082/README.md)

### Samostatné výstupy

Přiložené dvojice herních pohledů lze bez nového běhu prohlížeče spojit s původním atlasem. Vytvořená mapa uchovává staré skóre i podklady a přidává stav prací V0.8.2. Přepínač dvojic zobrazuje nové srovnání.

```sh
python docs/v082/atlas.py docs/v082/pred docs/v082/po Saved/Review/Mapa_V082.html
python Tools/Blender/Playable/v082/gallery.py docs/v082/pred docs/v082/po Saved/Review/Srovnani_V082.html
```

Herní ZIP lze sestavit samostatně následujícím příkazem po vytvoření herního HTML. Skript načte poslední uložené dvojice z repozitáře. Před vydáním další verze je proto potřeba aktualizovat oba adresáře a výsledky testů.

```sh
python Tools/Blender/Playable/v082/release.py Saved/Review/Strancice_V082.html Saved/Review/v082
```
