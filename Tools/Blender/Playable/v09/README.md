# Strančice Online V0.9 RC

Sestavuj z kořene repozitáře. Základ je webová V0.8.3 z 4d96015. Přípravu popisuje [návod V0.8.3](../v083/README.md). V0.9 používá generátor architektury a na jeho výsledek aplikuje grafický generátor a World Integrity z 3c64bb3. Soubor Saved/Review/Strancice_V09_RC.html funguje offline. Pro generátor jsou potřeba Python, NumPy, SciPy, Pillow a Shapely 2.1 s GEOS 3.10+. Pro testy Node, playwright-core a Chromium. CHROMIUM_PATH určuje cestu k prohlížeči.

```sh
D=Tools/Blender/Playable/v09
python "$D/build.py"
node "$D/qa.cjs"
node "$D/geometry.cjs"
node Tools/Blender/Playable/v084-architecture/audit.cjs V09_RC ../v084/rides.cjs
node Tools/Blender/Playable/v084/rides.cjs Saved/Review/rides09.json V084_combined V09_RC
STRANCICE_VERSION=V09_RC STRANCICE_QA_FOLDER=qa09/play python Tools/Blender/Playable/v084-architecture/regression.py
node Tools/Blender/Playable/v081/perf.cjs V084_combined V09_RC
```

Srovnávací základ Saved/Review/Strancice_V084_combined.html je export z architektury baa24cf a grafiky 4f0e24b. Pokud chybí, sestav jej těmito revizemi v oddělené pracovní kopii pomocí dřívějšího combine.py. Zóny, výškový rastr, osy silnic a kolizní obálky se načítají ze stejné hry. Protokoly jednotlivých testů jsou v [kontrole V0.9](../../../../docs/v09/README.md).

```sh
node "$D/capture.cjs" Saved/Review/Strancice_V084_combined.html Saved/Review/qa09/prior
node "$D/capture.cjs" Saved/Review/Strancice_V09_RC.html Saved/Review/qa09/rc
node "$D/capture.cjs" Saved/Review/Strancice_V084_combined.html Saved/Review/qa09/prior estate-wet school-night bend-rain estate-ultra
node "$D/capture.cjs" Saved/Review/Strancice_V09_RC.html Saved/Review/qa09/rc estate-wet school-night bend-rain estate-ultra
python "$D/package.py" --release
```

Pro zopakování tabulek přesměruj standardní výstup testů do Saved/Review. Použij názvy grounds09.txt pro geometry.cjs, qa09-final.txt pro qa.cjs, browser09.txt pro regression.py a perf09.txt pro perf.cjs. Poté vytvoř přehled příkazem `python "$D/report.py"`. Pro audit je potřeba také soubor auditV084A.json z původní architektonické verze.

Použij volbu `--local` s přístupem k původnímu místnímu katalogu a indexu, pokud chceš vytvořit i fotoporovnání. Veřejná galerie i ZIP obsahují pouze snímky z hry.

Nové modely vznikají v buildings.js. Materiálové sloty se převádějí na typy povrchu v architecture.json. Renderer používá metrické světové souřadnice, vzor tlumí podle velikosti na obrazovce. Vlhkost povrchů se řídí stavem počasí a postupně klesá při vysychání. Základní stínový průchod vyřazuje terénní a stavební skupiny zcela mimo světelný objem. Rozdělení do skupin a existující instancing plotů a vozidel se používají ve všech pěti profilech.
