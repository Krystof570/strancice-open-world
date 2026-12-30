# Sestavení V0.8.4

V kořeni repozitáře připravte offline V083 přes [návod V0.8.3](../v083/README.md) z větve codex/v083-world-accuracy, 4d96015. Hra je samostatný offline export. Výstupy v Saved/Review zůstávají mimo Git. Závislosti generátoru jsou Python 3, NumPy, SciPy a Pillow. Ověření používá Node.js, Python Playwright a Chromium.

```sh
D=Tools/Blender/Playable/v084
B=Saved/Review/Strancice_V083.html
F=Saved/Review/Strancice_V084.html
python "$D/materials.py"
python "$D/build.py"
python "$D/verify.py"
node "$D/train.cjs"
node "$D/rides.cjs"
python -u "$D/smoke.py" "$F"
python -u "$D/browser.py" "$F" --sample-lift
```

build.py oddělí spec a grid, změní vykreslovací programy, šablonu menu, vybrané konstrukční detaily a materiálové značky. Znovu vloží původní datové bloky. Změny mají být v modulech v084, žádné ruční zásahy do výsledného HTML. Skript při odlišné předloze skončí na chybějícím úseku. Pokud měníte generátor textur, pusťte znovu materials.py. V renderovacích testech přizpůsobte cestu /usr/bin/chromium svému prostředí.

```sh
python "$D/capture.py" "$B" docs/v084/pred
python "$D/capture.py" "$F" docs/v084/po
bash "$D/effects.sh"
python "$D/report.py" Saved/Review
```

capture.py přijme také názvy jednotlivých kamer za výstupní složkou. Při snímání se pozastaví simulace, zrychlí se příprava dlaždic a po vykreslení z framebufferu se uloží JPEG bez HTML panelů. Galerie obě sady vloží bez přepracování. report.py kontroluje rozlišení a otisky JPEG, archiv hry a archiv s dokumentací. Při opakování průchodu ovládáním lze ručně přenést přímé záběry ze Saved/Review do docs/v084/ovladani.

## Samostatné sondy

```sh
npm ci --prefix "$D/lab" --ignore-scripts --no-audit --no-fund
python "$D/lab/test.py"
```

Laboratoř má vlastní závislosti a vstup pouze pro čtení. Po dokončení nenahrazuje hru. Záběry lab-three.png a lab-babylon.png jsou v Saved/Review. Do distribuovaného HTML se nezapojuje npm ani síťová služba.
