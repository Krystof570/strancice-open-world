# Sestavení V0.9.5

Spouštěj z kořene repozitáře. Vstupy jsou offline V0.9.4 ze zdrojů této větve a složka rozbaleného balíčku DTM. Připrav Python s NumPy, Shapely 2.1 nebo novějším, SciPy a pyproj. Herní testy používají Node, playwright-core a Chromium s volitelným `CHROMIUM_PATH`.

Verze V0.9.1 a V0.9.2 v posloupnosti druhé větve mají stejné mezisoubory v `Saved/Review` jako dřívější sestavení hlavní větve. Při obnově V0.9.4 použij v této složce ověřený export nebo spusť všechny čtyři generátory v pořadí.

```sh
P=Tools/Blender/Playable
D=$P/v095
R=Saved/Review
F="$R/Strancice_V095.html"
export PYTHONUTF8=1
for v in v091 v092 v093 v094; do python "$P/$v/build.py"; done
python "$D/build.py" --dtm /cesta/k/rozbalene/DTM
python "$D/audit.py" > "$R/audit095.txt"
node "$D/bridge.cjs" > "$R/bridge095.txt"
node "$P/v086/regress.cjs" "$R/rides095.json" V094 V095 > "$R/rides095.txt"
node "$P/v093/traffic.cjs" V095 > "$R/traffic095.txt"
node "$P/v093/contact.cjs" "$F" > "$R/contact095.txt"
node "$P/v084/train.cjs" "$F" > "$R/train095.txt"
node "$P/v092/inspect.cjs" V095 > "$R/walk095.txt"
node "$P/v09/qa.cjs" "$F" > "$R/profiles095.txt"
node "$D/play.cjs" > "$R/shops095.txt"
STRANCICE_VERSION=V095 STRANCICE_QA_FOLDER=qa095/play python "$P/v084-architecture/regression.py" > "$R/browser095.txt"
export STRANCICE_VIEWS="$D/views.json"
for v in V094 V095; do
  node "$P/v09/capture.cjs" "$R/Strancice_$v.html" "$R/qa095/$v"
  node "$P/v09/capture.cjs" "$R/Strancice_$v.html" "$R/qa095/$v" forecourt-night platformnorth-wet
done
STRANCICE_PERF_PLACES=0,11,32 node "$P/v081/perf.cjs" V094 V095 > "$R/perf095.txt"
python "$D/report.py" --release
```

Audit porovnává kontrolní knihu V0.9.3 převzatou V0.9.4. Počítá krytí, plošné překryvy a shodu interpolované kolizní výšky s vykresleným povrchem. Samostatná kontrola řeší prostor přístřešků a konstrukcí kolem sběrače. Stažení a základní výdej DTM je popsán v [dokumentaci k verzi](../../../../docs/v095/README.md).

Přepínač `--local` při vytváření archivu navíc sestaví místní fotoporovnání. Používá rozbalené soukromé reference ve složce `../_v08/v095/references` vůči kořeni repozitáře. Vydaný ZIP je samostatný offline balíček.
