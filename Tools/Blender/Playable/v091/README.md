# Sestavení V0.9.1

Pracuj z kořene repozitáře. Vstupem je Saved/Review/Strancice_V09_RC.html z commitu 94b4fd4. Postup je v [návodu V0.9](../v09/README.md). Nový generátor používá Python, NumPy a Shapely 2.1 s GEOS 3.10+. Testy používají Node, playwright-core a Chromium. Proměnná CHROMIUM_PATH určuje cestu k prohlížeči.

```sh
D=Tools/Blender/Playable/v091
R=Saved/Review
F="$R/Strancice_V091.html"
python "$D/build.py"
node Tools/Blender/Playable/v09/qa.cjs "$F" > "$R/profiles091.txt"
STRANCICE_VERSION=V091 STRANCICE_QA_FOLDER=qa091/play python Tools/Blender/Playable/v084-architecture/regression.py > "$R/browser091.txt"
node Tools/Blender/Playable/v084-architecture/audit.cjs V091 ../v084/rides.cjs
node Tools/Blender/Playable/v084/rides.cjs "$R/rides091.json" V09_RC V091
python Tools/Blender/Playable/v085/validator.py "$F" "$R/integrity091.json"
node Tools/Blender/Playable/v084/train.cjs "$F" > "$R/train091.txt"
node Tools/Blender/Playable/v081/perf.cjs V091 > "$R/perf091.txt"
```

Porovnání nálezů potřebuje také integrity09.json a integrity09.probe.json z analyzátoru V0.8.5 spuštěného na původním HTML V0.9 RC.

```sh
export STRANCICE_VIEWS="$D/views.json"
node Tools/Blender/Playable/v09/capture.cjs "$R/Strancice_V09_RC.html" "$R/qa091/V09_RC"
node Tools/Blender/Playable/v09/capture.cjs "$F" "$R/qa091/V091"
node Tools/Blender/Playable/v09/capture.cjs "$R/Strancice_V09_RC.html" "$R/qa091/V09_RC" zebra-wet southlift-night
node Tools/Blender/Playable/v09/capture.cjs "$F" "$R/qa091/V091" zebra-wet southlift-night
python "$D/report.py"
python "$D/package.py" --release
```

Volba `--local` přidá místní fotogalerii s odkazy do soukromého katalogu. Funguje s původním indexem _v08/order84.json a STRANCICE_VIDEO_REFERENCE_V08_PLUS. Původní média nejsou součástí výstupu ani podmínkou pro sestavení.

## Povrchy a průchodnost

- surfaces.json používá souřadnice hry v metrech. Hranice polygonů vzniklo podle ortofota © ČÚZK a místních fotografií. Při výpočtu se odečtou stavební obrysy, voda, kolejový prostor, doložené ostrůvky a existující vozovky a chodníky, které mají zůstat. Napojení je rozdělené do stejných 32m dlaždic jako ostatní herní svět.
- Povrchové třídy mají společnou výšku pro vykreslení a pěší či vozidlovou fyziku. Část starého zpevnění se při konfliktu nahrazuje. Na Pivovarské se z původní vrstvy ořezávají pouze ploché trojúhelníky blízko terénu uvnitř již existující vozovky. Obruby a budovy zůstávají.
- access.py může uvolnit jen čtyři vymezené koridory v centru. Stěny, skutečné stavební obrysy a statické objekty kontroluje v odpovídající výšce. Výšková data zůstávají stejná. Zábrany šachet a konstrukce vyšších vrstev řeší stávající herní logika.
- models.js přidává individuální geometrii do existujícího vykreslování a materiálových slotů. Polygonální půdorys prodejny vychází z RÚIAN. Při změnách doplň současně průchod po styku konstrukcí a země.

[Výsledky](../../../../docs/v091/README.md)
