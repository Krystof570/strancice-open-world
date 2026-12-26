# Strančice 1:1 · pracovní verze V0.7.6

## V0.7.6 · 26. 12. 2026

[Sestavení a kontrola V0.7.6](Geo/Photo/README.md) navazují na přenosnou scénu centra a školy. Výstupem je upravitelná scéna, 14 dvojic FBX a GLB, galerie devíti srovnání a offline procházka se 17 místy. Níže zůstává postup pro výchozí verzi.

## Aktuální předání · 18. 12. 2026

[Centrum a nádraží](Geo/Centre/README.md) · [Škola a Pivovarská](Geo/School/README.md) · [Zdroje a meze](REFERENCE_AUDIT.md) · [Testy](TEST_REPORT.md)

V adresáři `Saved/Review` vznikají tři přenosné soubory. `Strancice_3D_prochazka.html` je offline prohlídka deseti míst. `Strancice_14_pohledu.html` porovnává osm pohledů na centrum a šest u školy. `Strancice_V075_Centrum_a_skola.blend` obsahuje celou pracovní mapu s přibalenými texturami a aktivní kamerou u tělocvičny. Všechny tři lze otevřít jednotlivě. Na GitHubu jsou jejich zdroje, rendery a postup sestavení. Složka `Saved` není součástí repozitáře.

Použij původní závislosti popsané níže a Blender 4.3.2. Z kořene čisté pracovní kopie se všemi podklady a obsahem Git LFS spusť následující příkaz. Pracuje s odvozenými soubory, takže ruční úpravy v `Saved` předem ulož zvlášť.

```sh
python Tools/Blender/School/assemble_review.py
```

| Volba | Kdy ji použít |
|---|---|
| `--start centre` | Základní scéna v `Saved/V075` už existuje. |
| `--start school` | Hotové náměstí a nádraží jsou v `Saved/Centre/Strancice_Centrum.blend`. |
| `--start reviews` | V `Saved/School/Strancice_Skola.blend` už je celá pracovní scéna. |
| `--export` | Znovu vytvořit FBX a GLB pro obě úpravy. Vyžaduje obě scény. |
| `--render` | Znovu vyrenderovat všech 28 snímků. Vyžaduje všechny tři fáze scény. |
| `--validate-only` | Ověřit publikované snímky, materiály, geometrie i plán importu bez přestavby mapy. |

Samotnou galerii sestaví `python Tools/Blender/School/gallery_school.py`. Po vytvoření procházky příkazem výše ověří sestavení automaticky také zabalené souřadnice, překážky a pěší spojení. Samostatnou kontrolu lze zopakovat příkazem `python Tools/Blender/Walk/check_walk.py` při zachování `Saved/V075/plan.json`. Pro test ovládání spusť s instalací Node, Playwright a Chromium příkaz `node Tools/Blender/Walk/test_walk.cjs`. Proměnná `CHROMIUM_PATH` umožňuje použít vlastní spustitelný soubor. Při změnách geometrie nebo kamer obnov také rendery, exporty a odvozenou evidenci.

### Samostatný náhled v Unreal Editoru

[Kontrolní import](Tools/Unreal/landmark_review.py) obsahuje jen upravené budovy, doplňky a 404 nových instancí zeleně. Postrádá základní terén a vyžaduje samostatnou mapu. Před importem spusť `python Tools/Unreal/landmark_review.py` a oprav případné chyby manifestů. Ve zkompilovaném projektu s Pythonem otevři samostatnou uloženou kontrolní mapu `/Game/Strancice/Maps/L_Strancice_Landmarks_Review`. Spusť soubor v editoru nebo zavolej `landmark_review.place_review(1)` s cestou `Tools/Unreal` v Pythonu. Výchozí LOD1 sníží nároky zeleně.

Skript odmítne jinou mapu a neukládá rozpracovanou úroveň. Používá stejné kotvy v centimetrech jako ostatní části projektu, aktualizuje označené objekty a nemění kolize původní hry. V oddělené mapě zkontroluj materiály a návaznosti. Před začleněním do hlavní mapy bude potřeba nahradit staré viditelné díly podle RÚIAN, podržet samostatné kolizní objekty a provést herní test. UE 5.9.0, Win64, chůze a řízení v enginu zůstávají bez ověření.

## Archiv předání ze 14. 12. 2026

Větev `work/v075-realistic-digital-twin` vychází z `ff8eedf3`. Obsahuje editovatelnou mapu pro Blender, export nových detailů a volitelný náhled pro UE 5.9.0. Výsledek ve hře zatím neprošel ověřením.

[17 porovnání](Geo/DigitalTwin/Previews/README.md) · [Přehled 59 ulic](STREET_COVERAGE.md) · [Přesnost a zdroje](REFERENCE_AUDIT.md) · [Výsledky testů](TEST_REPORT.md) · [Porovnání větví](Geo/DigitalTwin/Branches.md)

## Co otevřít

- `Saved/Review/Strancice_porovnani.html` funguje offline. Vyber pohled a táhni dělicí čáru. Záběry vznikly v Blenderu Cycles.
- `Saved/Review/Strancice_V075.blend` je přenosná pracovní kopie. Numerická nula přepíná kameru, F12 spustí render Pivovarského rybníka. Ve scéně je text „ČTI MĚ · V0.7.5“. Při úpravách si scénu ulož pod jiným názvem.
- `Saved/V075/Strancice_V075.blend` je plná editovatelná scéna s vazbami na zdrojové materiály. V kolekci `V075 · Strančice` je 1 090 nových objektů včetně instancí. Úpravy břehů a terénu, změny materiálů a značení se promítají i do stávajících objektů.
- [Strancice_Details.blend.parts.json](Assets/Source/DigitalTwin/Strancice_Details.blend.parts.json) patří ke třem částem samostatné vrstvy detailů. Sama neobsahuje základní mapu. Kompletní soubory v `Saved` vznikají lokálně následujícím postupem.

## Sestavení z kořene repozitáře

Použij čistou pracovní kopii se staženými binárními zdroji včetně obsahu Git LFS. Ověřená kombinace je Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow a Shapely s podporou funkce `constrained_delaunay_triangles`. Příkazy spouštěj v prostředí projektu. Pro samotné HTML stačí Python, NumPy a Pillow.

```powershell
python -m pip install numpy scipy Pillow "shapely>=2.1"
python Tools/Blender/DigitalTwin/assemble.py
```

Pokud Blender není v PATH, použij například následující příkaz s cestou ke své instalaci.

```powershell
python Tools/Blender/DigitalTwin/assemble.py --blender "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe"
```

Jen porovnání z uložených renderů vytvoří `python Tools/Blender/DigitalTwin/assemble.py --gallery-only`. Volba přeskočí Blender i přípravu GIS. Galerie kontroluje shodná nastavení v páru, rozměry a variabilitu obrazu. Nová měření zapisuje do [renders.json](Geo/DigitalTwin/renders.json).

Celý postup ověří otisky skládaných zdrojů, obnoví mapu Complete World, fasády a detaily, sestaví plán z GIS, spustí denní sestavení V0.7 a vloží změny z [build.py](Tools/Blender/DigitalTwin/build.py). Pak otevře obě scény, změří povrchy, zpětně načte existující FBX a GLB, přepočte umístění a zabalí přenosnou kopii. Přegeneruje soubory v `Saved` a odvozenou evidenci. Upravené zdroje před tím ulož samostatně. Při chybě kontrolního součtu neobcházej kontrolu změnou otisku.

## Rozsah úprav

| Část | Změna | Meze ověření |
|---|---|---|
| Voda | Upravený terén kolem osmi existujících vodních ploch, modelované břehy a 12 otevřených úseků toků v délce přibližně 1,8 km. | Hladiny a hloubka jsou odhady. Chybí hydrologická simulace a ověření propustků. |
| Pivovarská | Doplněné vizuální spojení přes přibližně 6,53 m dlouhý úsek mostku OSM 706995355. Dlažba, zeleň, značení parkování a část školní fasády. | Mostek má předpokládanou šířku 3,7 m. Zachovej stávající herní omezení do ověření nosné plochy a výšek. |
| Revoluční | Změny okrajových čar, chodníku, obrub, zídek, pletiva a živého plotu v kontrolovaném úseku. | Čáry, vjezdy a výšky obrub potřebují další pohledy. |
| Veřejná prostranství | Čtyři sportovní plochy, dvě dětská hřiště, 22 úseků oplocení a zídek, dvě nádoby na odpad, sedací prvek a čtyři sloupy. | U konkrétního vybavení převažují odhady. Průběh plotu nevymezuje parcelu. |
| Střechy a vegetace | 116 odvozených odstínů střech, 392 stromů, 208 keřů, 249 dílů živých plotů a 165 pobřežních trsů. | Rozmístění porostu vychází ze zón a filtrů. Druhy rostlin a přesné počty nelze ze zdrojů potvrdit. |

## Poloha a export

Počátek zůstává E 475 997 m, N 5 533 933 m, H 425 m Bpv. Horizontálně EPSG:25833, výškově EPSG:8357. Pro lokální metry `e = E − 475997`, `s = 5533933 − N`, `h = H − 425` platí Blender `(e, −s, h)` a UE v centimetrech `100 × (e, s, h)`. Souřadnice `anchor_cm` a `point_cm` v [exports.json](Assets/Source/DigitalTwin/exports.json) už jsou převedené. Další násobení nebo zrcadlení by vedlo k chybě.

- 30 samostatných skupin FBX s lokální kotvou. Části jedné ulice nebo toku mohou sdílet skupinu.
- 12 modelů porostu, každý jako FBX LOD0, zjednodušený FBX LOD1 a GLB. Barevné vzorky obsahují sRGB, drsnost a kovovost. Úplné procedurální materiály zůstávají v Blenderu.
- 1 014 instancí s úhlem `yaw` ve stupních a trojsložkovým měřítkem. Náhled je seskupí do 85 dávek podle modelu a buňky o straně 128 m. Kontrola proběhla i pro nestejnoměrně škálované stromy.

## Volitelný náhled Unreal Editoru

[Kontrola vstupů a rozmístění](Tools/Unreal/digital_twin_preview.py) je použitelná mimo editor. [Import celé mapy](Tools/Unreal/import_complete_world.py) ji zapojí jen při nastavení proměnné prostředí při importu. Před prvním importem pracuj v samostatné kopii projektu, protože původní postup ukládá generovanou mapu.

```powershell
python Tools/Unreal/digital_twin_preview.py
python Tools/Tests/test_digital_twin_preview.py
$env:STRANCICE_V075_VISUAL = "LOD1"
```

Ve stejném prostředí spusť standardní import Complete World podle [sestavení Windows](BUILD_WINDOWS.md). Pro detailnější srovnání lze zvolit `LOD0`. Volba mění pouze variantu zeleně při importu. Návrat k původnímu obsahu vyžaduje `Remove-Item Env:STRANCICE_V075_VISUAL` a další úplný import. Pouhé zrušení proměnné neodstraní již uložené objekty.

Výchozí import doplňky vynechá. Nové objekty mají štítky `V075_Visual` a `V075_Foliage` a vypnuté kolize. Náhled přidává exportované skupiny. Nepřenáší úpravy původních terénních dlaždic, barvení střech, změny starého značení ani vodní shader. U vody se proto v editoru může znovu objevit průnik terénu s hladinou. Převod těchto změn vyžaduje aktualizaci příslušných zdrojových vrstev a fyzikální kontrolu v UE.

V editoru ověř natočení, materiály, shodu starých a nových fasád, počet instancí po opakovaném importu a průchodnost chodníků. Potom prověř pěší i automobilové kolize u školy a mostku, chodce, dopravu, interiéry, ukládání a načítání. Pro Ultra Low ponech náhled vypnutý do skutečného měření. Automatické přepínání detailu, HLOD, profilování GPU a sestavení Win64 zbývají.

## Nové rendery a export po úpravách

Následující příkazy znovu zapíší exporty a rendery. Při běžné kontrole stačí předchozí sestavení.

```powershell
blender -b Saved/V075/Strancice_V075.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/export.py
blender -b --python-exit-code 1 -P Tools/Blender/DigitalTwin/check_exports.py
blender -b Saved/V07/Strancice_V07.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/render.py -- Before --samples 36
blender -b Saved/V075/Strancice_V075.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/render.py -- After --samples 36
blender -b Saved/V07/Strancice_V07.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/render.py -- Before Square Station School Student Adult Driver Residential Aerial --samples 24
blender -b Saved/V075/Strancice_V075.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/render.py -- After Square Station School Student Adult Driver Residential Aerial --samples 24
python Tools/Blender/DigitalTwin/assemble.py --gallery-only
```

Obě sady záběrů a přenosná kopie z 14. 12. používají neutrální náhradu sedmi starších map normál, které nebyly v pracovním výřezu dostupné. Seznam je v metadatech každého snímku a ve vlastnosti scény `review_flat_normals`. Úplná lokální sada textur může dát odlišný povrch. Pro porovnání vždy renderuj obě verze se stejnou sadou.
