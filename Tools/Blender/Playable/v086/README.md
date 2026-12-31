# Sestavení a audit V0.8.6

Výchozí HTML pochází z V0.8.5, větev `codex/v085-world-integrity`, commit `3c64bb3`. Pro sestavení použij stažené offline HTML tohoto vydání. V repozitáři jsou skripty od [V0.8.5](../v085/README.md) až po geodata. Příkazy se spouštějí z kořene repozitáře.

```sh
D=Tools/Blender/Playable/v086
OLD=Saved/Review/Strancice_V085.html
NEW=Saved/Review/Strancice_V086.html
WORK=Saved/Review/audit086
python "$D/build.py" --source "$OLD" --output "$NEW" --model "$WORK/model.json"
python "$D/validate.py" --before "$OLD" --after "$NEW" --work "$WORK" --out docs/v086/testy
node "$D/regress.cjs" "$WORK/auto.json" V085 V086
node Tools/Blender/Playable/v084/train.cjs "$NEW"
python "$D/check_play.py" "$NEW" "$WORK/jizda"
python Tools/Blender/Playable/v085/ride.py "$NEW" "$WORK/jizda"
python "$D/capture.py" "$OLD" "$WORK/pred"
python "$D/capture.py" "$NEW" "$WORK/po"
python "$D/handoff.py" --game "$NEW" --work "$WORK" --out Saved/Review
python "$D/check_atlas.py" Saved/Review/Mapa_povrchu_V086.html
```

Python potřebuje NumPy, SciPy, Shapely 2.1 nebo novější, Pillow a Playwright. Pro kontrolu hry a snímání je použit Chromium s WebGL 2. Node.js spouští skutečné funkce hry včetně ovladače vozidla. Každé nové sestavení potřebuje vlastní pracovní složku pro kontrolu a snímky. Skripty používají existující výstupy v téže složce k opakování přerušené kontroly.

## Datový tok

- `survey.json` eviduje nepravidelné obvody, ostrůvky, použitý povrch a míru jistoty. Lokální souřadnice jsou v metrech od E 475997, N 5533933 v EPSG 25833, kladné Z herní mapy míří na jih. Výšková nula odpovídá 425 m n. m. Bpv.
- `plan.py` skládá stávající vozovky, ruční obrysy, GIS a pruhy chodníků. Křižující se hranice rozpojuje v síti s krokem 2 mm. Každá výsledná plocha má jednoho vlastníka. Záměrné vrstvy zahrnují značení, břeh, mosty a nástupiště. Dva obrysy P+R smějí přepsat původní smyčky v areálu. Generátor uvnitř těchto potvrzených ploch vyřadí starší odhadované plotové panely zasahující do přístupu. Budovy, voda a železnice omezují novou výstavbu. Otevřený průchod podloubím má vlastní výjimku.
- `baked.py` rozřeže dřívější terén, asfalt a chodníky, kde nově plochu přebírá polygon. Izolované nízké listy se z vlastněné plochy vyřadí. Průjezdné obrysy a data soupravy zůstávají z V0.8.5. Vně podrobného centra se terén podle potřeby podepře pod povrchem. Samostatné úrovně v chráněných průsecích zůstávají oddělené.
- `surfaces.js` používá ve všech profilech shodnou půdorysnou geometrii a společnou metrovou výškovou síť. Na dotčeném povrchu vychází poloha chodce a pneumatik ze stejné roviny jako viditelné trojúhelníky. Obruba vzniká na skutečném přechodu úrovní. U doložených přístupů generátor tlumí obrubu ve stejném výškovém výpočtu. Detail výšek některých nájezdů z ortofota nelze odměřit.
- `materials.glsl` přidává materiály s fyzickým měřítkem spár, odlišnou drsností a jemným povrchem, který používá existující osvětlení, odrazy a vlhkost WebGL.
- `validate.py` kontroluje planární překryvy a duplicity. Znovu spustí celomapovou kontrolu V0.8.5 a porovná půdorysnou plochu i výšku povrchů s tím, co vytváří herní renderer.
- `capture.py` používá identická stanoviště, výhled, počasí a grafický profil. Pohled řidiče používá skutečnou herní kameru z kabiny. Ve scéně obou verzí se nastaví shodná absolutní výška očí odvozená z V0.8.5 a uložená v datech kamery.
