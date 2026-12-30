# Sestavení webové V0.8.3

Pracuj z kořene repozitáře. Vstupem je offline soubor Saved/Review/Strancice_V082.html ze sestavení d318261 a projektové Geo/Processed. Postup obnovení základu je v [návodu V0.8.2](../v082/README.md). HTML se nevkládá do Gitu. Použij Python s NumPy, SciPy, Shapely 2.1 nebo novějším, prohlížeč Chromium a Python Playwright. Pro testy bez grafiky stačí Node a standardní moduly.

```sh
D=Tools/Blender/Playable/v083
F=Saved/Review/Strancice_V083.html
python "$D/build.py"
node "$D/world.cjs"
python "$D/verify.py"
node "$D/sweep.cjs"
node "$D/train.cjs"
node "$D/profiles.cjs"
node "$D/rides.cjs" docs/v083/jizdy.json
python "$D/perf.py"
python "$D/browser.py" "$F" --sample-lift
python "$D/dynamic.py"
python "$D/capture.py" Saved/Review/Strancice_V082.html docs/v083/pred
python "$D/capture.py" "$F" docs/v083/po
python docs/v083/stav.py
```

Přenes výstupy profiles.csv, excluded.csv, protokoly a osm pohledů z provozu ze Saved/Review do docs/v083 pod názvy uvedenými v repozitáři. Aktualizuj v protokolu otisk ověřeného HTML. Balíčky sestaví příkaz `python Tools/Blender/Playable/v083/release.py Saved/Review/Strancice_V083.html /workspace`. Přepínač --reuse u build.py přebírá mezipaměť geometrie. Po změně dat, network.py nebo fences.py jej vynech.

## Kde pokračovat

- network.py čte samostatnou vrstvu OSM a sestaví společné uzly, lokální tečny, profil, těleso trati a zpevněné plochy. Souřadnice jsou v metrech X na východ, Z na jih, Y nad referencí 425 m. Body tratě mají pořadí X, Z, Y, úhel, odstup. Extrakce vyžaduje současná ID OSM.
- rail.js generuje průběžné profily a rozmístění modulů po obloukové délce. track.js používá tutéž posloupnost pro nápravy a vozové skříně. Provoz vychází z převedeného [modelu 471](../v081/README.md). Zdrojový ZIP ani fotografie nejsou závislostmi.
- fences.py vytváří kandidáty podle os ulic, půdorysů a vylučovacích zón. Pro další iteraci zařaď georeferencované pozorované hrany před odhady, ponech ořez cestami, průjezdy a domy. Pro každý úsek ukládej zvlášť identifikátor zdroje, datum a jistotu. Do veřejných souborů neukládej obrazové reference uživatele.
- surface.js vzorkuje výškové pole. districts.js obsahuje lokální objekty, traffic.js pohyb přidaných postav a vozidel. Úpravy integračních bodů v HTML jsou v build.py a town.py. Skripty kontrolují očekávané značky původní verze.
- Při doplnění nového mostu otestuj zvlášť výšku dolní cesty, průjezdný průřez, nájezd na horní vrstvu, kolize a vykreslení z obou stran. Při zkoušce horní úrovně D1 zachovej směr jízdy, protože volba vrstvy vozu závisí na orientaci.

## Kontroly po sloučení s world-accuracy

Pod Windows používej Python v režimu UTF-8. Ověření v Chrome vyžaduje Node, playwright-core a CHROMIUM_PATH s cestou ke spustitelnému souboru. Spouštěj z kořene repozitáře po sestavení. Pomocný soubor V083core je shodná mapa pro izolovaný test kolizí.

```sh
node "$D/audit.cjs" V082
node "$D/audit.cjs" V083core
node "$D/trees.cjs"
node "$D/proof.cjs"
node "$D/ride.cjs"
node "$D/walk.cjs"
node "$D/views.cjs" V082
node "$D/views.cjs" V083
node Tools/Blender/Playable/v081/perf.cjs V082 V083
```

Spuštění J zvolí směr Mnichovice, K směr Světice. E slouží k nástupu a výstupu, G zkrátí čekání po nástupu. Zásahy works.py a integrate083.py zahrnují doplnění ploch podle úseků 30 až 34, posun osy v Uličce a změnu sloupků na náměstí. V oblastech 13 a 22/69 určují směr vybraných plotů hrany ČÚZK INSPIRE CP, polohu upravuje průjezdný prostor a délku odhad z referencí. Ostatní odhadované ploty filtruje fences.py. Data © ČÚZK a © OpenStreetMap contributors.

Pro záběry z 64 polí použij `node Tools/Blender/Playable/v083/views.cjs V083 --zones`. Pro kontrolu obou úrovní detailu u nástupiště spusť `python Tools/Blender/Playable/v083/clearance.py`. Rozjezd u Hrdinů zkouší cross.cjs, průjezd s řízením through.cjs. Oba příkazy přijímají cestu k HTML a volitelnou cestu k výslednému JSON. Skript snapshot.py sestavuje archiv konkrétního měření z adresáře výstupu a adresáře místních protokolů. Při jiném měření je potřeba aktualizovat komentář a podklady. Protokoly k předchozí samostatné větvi zůstávají v docs/v083, sjednocená větev je v docs/v083/accuracy.
