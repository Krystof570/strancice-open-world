# Sestavení a audit V0.8.5

Pracuj z kořene repozitáře. Vstupem je **Saved/Review/Strancice_V084.html** z funkční grafické V0.8.4, commit 4f0e24b. Postup sestavení je v [návodu V0.8.4](../v084/README.md). Uložený HTML vstup z vydání lze použít přímo.

```sh
D=Tools/Blender/Playable/v085
OLD=Saved/Review/Strancice_V084.html
NEW=Saved/Review/Strancice_V085.html
python "$D/build.py"
python "$D/validator.py" "$OLD" Saved/Review/integrity-before.json
python "$D/validator.py" "$NEW" Saved/Review/integrity-after.json
python "$D/check.py" "$OLD" "$NEW" Saved/Review/integrity-after.json
node Tools/Blender/Playable/v084/train.cjs "$NEW"
node Tools/Blender/Playable/v084/rides.cjs Saved/Review/route085.json V084 V085
python Tools/Blender/Playable/v084/smoke.py "$NEW"
python "$D/ride.py" "$NEW" docs/v085/jizda
```

Sestavení vyžaduje Python 3, NumPy a Shapely 2.1 s GEOS 3.10+ pro triangulaci. Validator používá Node.js pro načtení skutečných funkcí herní geometrie a kolizí bez GPU. Snímání a praktický průchod používají Playwright a Chromium. Do skriptu lze předat jiný HTML vstup a výstup. Odlišné verze generátoru mohou potřebovat adaptér kvůli názvům funkcí. Dočasný geometrický export obsahuje desítky megabajtů. Volba `--probe` umožní použít výsledek ze stejného binárního sestavení.

```sh
python "$D/capture.py" "$OLD" docs/v085/pred
python "$D/capture.py" "$NEW" docs/v085/po
python "$D/capture.py" "$NEW" Saved/Review/coverage/aerial-low --sector aerial --width 217 --height 217
python "$D/capture.py" "$NEW" Saved/Review/coverage/ground --sector ground --all-ground --width 214 --height 140
python "$D/handoff.py" "$NEW" Saved/Review/integrity-after.json Saved/Review/coverage --out Saved/Review
```

## Opakovatelná kontrola

- `probe.cjs` provádí vzorkování terénu po 4 m a vzorkování mapovaných os s roztečí nejvýše 0,9 m. Používá herní průchodnost, kolizní obdélníky, pokrytí povrchu, typ chodníku, výšku i ovladač auta.
- `validator.py` prochází geometrii obou LOD, hledá nulové plochy a shodné trojúhelníky. STRtree omezuje průsečíky půdorysů a plotů. Železniční test kontroluje 3D políčka kolem dráhy a používá test oddělujících os v lokálním souřadném systému každého vozu.
- `envelope.py` ze stejných dat soupravy a trati odvozuje nejmenší boční odstup hrany nástupiště. Pozice vozů vycházejí z jejich osazení mezi podvozky. Rezerva 37 mm je rezerva pro diskrétní vzorkování modelu a zvolený odstup herních ploch.
- `handoff.py` ze skutečně dostupných snímků vytvoří mapu, CSV a ZIP. Snímky pro porovnání ponechává v původní velikosti. Volba --all-ground vytváří jeden pěší záběr pro každý sektor a záběr ve výšce řidiče v sektorech s mapovanou cestou. Výchozí režim ground používá vzorek po 300 m. Zachycuje statickou kameru v přibližné výšce chodce nebo řidiče. Praktické jízdy jsou evidované zvlášť.

Geometrická shoda dvou trojúhelníků je důkaz duplicity. Překryv půdorysů, výškový skok na mapované ose a zásah konzervativního obrysu jsou kandidáti ke kontrole. Mosty, lávky, stromy v podrostu a navazující stavební sokly mohou mít legitimní prostorový překryv. Výsledky proto obsahují stav, jistotu, závažnost a podle dostupnosti herní snímek.
