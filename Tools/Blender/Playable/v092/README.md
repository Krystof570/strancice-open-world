# Sestavení V0.9.2

Spouštěj z kořene repozitáře. Vstupem je `Saved/Review/Strancice_V091.html` podle [návodu V0.9.1](../v091/README.md). Python potřebuje NumPy a Shapely 2.1 s GEOS 3.10+. Herní testy používají Node, playwright-core a Chromium. Proměnná `CHROMIUM_PATH` určuje použitý prohlížeč.

```sh
P=Tools/Blender/Playable
D=$P/v092
R=Saved/Review
F="$R/Strancice_V092.html"
python "$D/build.py"
python "$D/verify.py"
python "$P/v085/validator.py" "$F" "$R/integrity092-final.json" > "$R/validator092-final.txt"
node "$P/v09/qa.cjs" "$F" > "$R/profiles092.txt"
STRANCICE_VERSION=V092 STRANCICE_QA_FOLDER=qa092/play python "$P/v084-architecture/regression.py" > "$R/browser092.txt"
node "$P/v084/rides.cjs" "$R/rides092.json" V091 V092 > "$R/rides092.txt"
node "$P/v084/train.cjs" "$F" > "$R/train092.txt"
node "$P/v081/perf.cjs" V091 V092 > "$R/perf092.txt"
MATCH=1 STRANCICE_PERF_PLACES=11 node "$P/v081/perf.cjs" V091 V092 > "$R/perf092-resolution.txt"
STRANCICE_PERF_PLACES=32 node "$P/v081/perf.cjs" V092 V091 > "$R/perf092-hrdinu.txt"
export STRANCICE_VIEWS="$D/views.json"
for v in V091 V092; do
  node "$P/v09/capture.cjs" "$R/Strancice_$v.html" "$R/qa092/$v"
done
python "$D/report.py" --release
```

Porovnání vyžaduje také `integrity091.json` ze stejného analyzátoru pro V0.9.1. Měření výkonu spouštěj samostatně bez jiných herních testů. Volba `--local` při vytváření balíčku navíc sestaví místní galerii a index soukromých referencí, pokud jsou dostupné v pracovním prostoru.

`buildings.json` ukládá jednotlivé zaměřené obrysy. Roviny byly přizpůsobeny vzorkům DMP OK o velikosti 0,5 m po odečtení výchozích 425 m Bpv. Střechy byly posouzeny podle ortofota, oříznuty na RÚIAN a převedeny na trojúhelníky. Odchylky se vztahují k rastrovým vzorkům. Přesnost ve skutečném terénu dodatečně ověřuje fotografie. `fences.json` obsahuje původní záznamy všech odstraněných odvozených dílů, aby při sestavení šly zkontrolovat proti výchozí verzi.
