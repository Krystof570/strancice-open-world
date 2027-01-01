# Strančice Online V0.9.2 · Obytné ulice

Stabilní sestavení nad V0.9.1 z 23dd04e. V nabídce míst jsou nově Partyzánská, Krátká, Ke Skále a Březová. Na mapě jsou nové domy okrové, průchozí úseky kolem překážek tyrkysové. Ve hře zůstávají všechny dosavadní pozice.

## Co se změnilo

- [29 individuálních obrysů](domy.csv) o souhrnné ploše 2 496,53 m². Půdorysy zůstávají na místě. Nové střechy se ořezávají o skutečně zalomené části budov. [Katalog](../../Tools/Blender/Playable/v092/fronts.csv) určuje čelo, počet okenních polí, vstup, odstíny a detaily jednotlivě. Dvojdům nemá okna do společné stěny. Garáže mají vrata, domy podle návrhu parapety, svody, štíty, balkony či zařízení na střeše. [Fotogalerie z hry](ulice/) a [stejné kamery před změnou](../v091/ulice/).
- [Šest vjezdů a dvorů](../../Tools/Blender/Playable/v092/aprons.py) na východě ortofota. Nově 359,16 m² v polygonální síti proti V091, celkem 214 468,65 m². Půdorysy a kolizní obálky existujících plotů se od nových ploch odečítají. Nové ploty bez průkazného podkladu nepřibyly. Rychlejší vyhledávání povrchu pracuje s buňkami 4 × 4 m uvnitř dosavadních dlaždic.
- [Revize všech 31 hlášení](revize.csv) porovnává kolizní masku po 12,5 cm, geometrii v blízkém detailu, ortofoto a půdorysy. U pěti vedení pro šest problematických os prošlo 3 445 zkoušek v ose a ve vzdálenosti 21 cm do stran. Jde o geometrický test průchodu, bezpečnost provozu při chůzi u silnice vyžaduje místní kontrolu. U Sokolovny je přístup ukončen před stěnou. Původní mapová data zůstávají beze změny. V původní vrstvě přetrvává 20 kolizních a 9 výškových upozornění včetně průmětů lávky a šachet. Nevynucujeme průchod pevnými stěnami ani vyrovnání lesních svahů.

## Jistota a rozsah

Ověřeno proti © ČÚZK, RÚIAN v Geo/Processed a ortofotu centra o velikosti pixelu 25 cm. Největší rozdíl mezi uloženým herním obrysem a zdrojovou geometrií je 6,91 mm po zaokrouhlení. Barvy a členění střech se interpretují podle pohledu shora. Přesná výška, provedení vikýřů, komínů, fasád, počet a poloha dveří, oken, lodžií i povrch vjezdů jsou odhady. Půdorys budovy nevymezuje parcelu. V dostupném GeoPackage chybí kompletní hranice parcel. Přenos archivu 421 fotografií přesáhl limit 32 MiB. Nové modely nevycházejí z přímého prohlížení tohoto archivu, DJI ani Street View. Dříve doložené individuální stavby RC jsou zachovány. Zbývají další fronty včetně Úzké, Sokolské, Rudé armády, průmyslových areálů a okolí Dolejšáku.

## Výsledky

[Geometrie](geometrie.txt) ověřila všech [441 sektorů](sektory.csv). Z 1 051 039 fyzických trojúhelníků se přímo porovnalo 189 398 výšek. Bez odchylky přes 12 mm, bez nových skupin závad a bez zásahu vlaku v obou LOD. [22 tras auta](auta.txt) se shoduje s V091 na 1 862,8 m. [Test stavby a pohybu](test.txt) zahrnuje čtyři výtahy oběma směry a oba detaily domů. [Chromium](hrani.txt) prošlo přes všech 77 voleb, vykreslilo [ulici](obrazy/partyzanska.jpg), [mapu](obrazy/mapa.jpg), [dvojdům](obrazy/ke-skale.jpg) a [interiér](obrazy/interier.jpg), poté následoval rozjezd S9. V softwarovém vykreslení se snímky odebírají výběrově. Jízdní řád kontroluje [samostatný test](train.txt).

Po [sestavení V091](../v091/README.md) spusť z kořene repozitáře následující příkazy. Závislosti jsou stejné.

```sh
P=Tools/Blender/Playable
D=$P/v092
python "$D/build.py"
python "$D/plans.py"
python "$P/v086/validate.py" --before Saved/Review/Strancice_V09_RC.html --after Saved/Review/Strancice_V092.html --work Saved/Review/qa092 --out docs/v092
python "$D/review.py"
node "$D/inspect.cjs" V092
node "$P/v086/regress.cjs" docs/v092/jizdy.json V091 V092
node "$P/v084/train.cjs" Saved/Review/Strancice_V092.html
python "$D/play.py" 092
for v in 091 092; do python "$D/shots.py" "$v" "docs/v$v/ulice"; done
```

© ČÚZK a © OpenStreetMap contributors (ODbL). Snímky jsou pouze z přehrávače hry.
