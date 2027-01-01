# Ověření hratelnosti a výkonu

Výchozí sestava Gameplay je z commitu `3eeac3a`. Před vývojem byla prakticky prověřena jízda autobusem, výstup na zastávce, výtah a nástup i odjezd S9. Nová sestava má celý manifest světa, mřížku kolizí a dlouhé vložené binární bloky shodné po bajtech. Testy používají Chromium, WebGL 2 a SwiftShader.

| Zkouška | Rozsah |
|---|---|
| Ovládání auta | Chůze a běh na skutečné dlážděné trase, jízda z kabiny, světla, signalizace, brzdění, zpátečka a opakovaný přechod přes dveře. Testovací sousední vůz a vložená překážka ve stejném kolizním indexu jako zdi prověřují výběr bezpečné strany. |
| Autobus | Skutečná interakce se dveřmi, chůze uličkou, sezení a výstup. Čas mezi zastávkami zrychluje testovací ovladač při aktualizaci stejné linky, hráč zůstává na sedadle v lokálních souřadnicích. |
| CityElefant | Nástup, horní patro, sezení za jízdy, návrat, dolní patro a výstup na nástupiště. Mezi nástupem a výstupem zkušební ovladač zrychluje stejnou jízdu. |
| Profily a opakovaný běh | Všech pět grafických profilů od Ultra Low po Ultra. Opakované vstupy do obou interiérů, uložení a načtení prošly v 18 cyklech za 84,45 s a v dalších 20 cyklech za 184,94 s. Poslední sestavení po opravě pro V0.9.5 prošlo znovu pěti profily a jedním cyklem. WebGL a konzole bez chyb. |
| Nákup a úkoly | Prošel nákup z regálu a konzumace, placený úklid včetně mezilehlého uložení a následného načtení, samostatně doručení balíčku a doplnění zásob v pořadí. |
| Profil železnice | Nová zkouška původních modulů vlaku ve čtyřech časových režimech. Obsahuje obě úvrati, oba směry a 2 231,17 m ujeté délky. Výšková odchylka sběrače od troleje je v 8 573 vzorcích pod 10⁻¹⁴ m, boční odchylka do 13,4 mm. |
| Průjezdný obrys | Převzatý vnější obrys CityElefantu, železniční data a podklady původní mapy byly ověřeny jako shodné. Starší geometrická kontrola stejného obrysu V0.9.3 pokryla 2 858 poloh ve dvou úrovních detailu. Nové detaily jsou uvnitř obrysu. |
| Výtahy a povrchy | Samostatná kontrola čtyř výtahů v obou směrech a 3 445 vzorků na pěších osách. |

Při hratelných testech se používají běžné klávesy. Testovací rozhraní nastavuje standardizovanou počáteční polohu, natáčí kameru nebo posouvá čas jízdy. Snímky jsou z herního rendereru. Galerie prošla výběrem snímku, načtením vložených obrázků a pohybem posuvníku v offline režimu. Spravované Chromium v cloudu blokuje přímé URL file://. Pro ověření hry je použitý lokální HTTP server, po načtení nastavení přepíná prohlížeč do offline režimu. U testu jízdy autem se ověřuje také vytvoření HRTF instance, běžící AudioContext a reakce nastavení zorného pole.

[Zkouška fyziky](physics.txt) · [Jízda a dveře soupravy](train-route.txt) · [Kontakt sběrače](pantograph.txt) · [Pěší profily a výtahy](world.txt) · [Jízda autem](play-car.txt) · [Jízda autobusem](play-bus.txt) · [Jízda vlakem](play-train.txt) · [Nákup a uložení](gameplay-full.txt) · [Další zakázky](gameplay-jobs.txt) · [Opakovaný běh](soak.json) · [Delší opakovaný běh](soak-long.json) · [Poslední sestavení](final-smoke.json)

## Opakování

```bash
node Tools/Blender/Playable/experience/test-motion.cjs
node Tools/Blender/Playable/gameplay/model-test.cjs Saved/Review/Strancice_Experience.html
for scenario in car bus train; do
  python Tools/Blender/Playable/experience/play.py \
    Saved/Review/Strancice_Experience.html Saved/Review/experience-test "$scenario"
done
python Tools/Blender/Playable/gameplay/play.py \
  Saved/Review/Strancice_Experience.html Saved/Review/experience-test --mode full
python Tools/Blender/Playable/gameplay/play.py \
  Saved/Review/Strancice_Experience.html Saved/Review/experience-test --mode jobs
python Tools/Blender/Playable/gameplay/soak.py \
  Saved/Review/Strancice_Experience.html Saved/Review/experience-soak.json --seconds 81
```

## Podmínky výkonového testu

Dvě sestavení, samostatně spuštěný Chromium 156 se SwiftShaderem s kvótou dvou CPU. Rozměr okna 512 × 320 px a ruční škála 50 %. Obsah se před scénou načítá, vlastní měření trvá 12 sekund. Stíny a renderovací limity zůstávají podle zvoleného profilu. Ve scéně Průlet probíhá načítání sektorů současně s měřením. Čísla porovnávají softwarový průchod a počty vykreslovacích volání. Měření na herní grafické kartě v tomto prostředí nebylo možné.

```bash
python Tools/Blender/Playable/performance/bench.py \
  Saved/Review/Strancice_Experience.html Saved/Review/experience-bench.json \
  --software --browser /usr/bin/chromium --resolution .5 --width 512 --height 320 \
  --scenes station:2,gardens:2,traverse:2,station:4 --preload --settle 4 --warmup 1.5 --seconds 12
```

| Scéna | Profil | FPS Gameplay → Hráč a vozidla | Vykreslovací volání |
|---|---|---:|---:|
| Nádraží | Medium | 3,17 → 2,67 | 115,03 → 123,03 |
| Zahrady | Medium | 5,42 → 5,00 | 42,52 → 46,38 |
| Průlet | Medium | 2,75 → 3,92 | 85,40 → 98,06 |
| Nádraží | Ultra | 1,00 → 1,08 | 205 → 214 |

Měření předcházelo doplnění explicitní volby shaderu pro průhledná skla kvůli integrovanému kódu V0.9.5. V sestavě Gameplay už v tomto místě běžel stejný shader. V klidových scénách Medium přidávají detailní postavy a vozidla zhruba čtyři až osm volání na snímek. Na konci průletu zbývalo načíst 52 požadavků v Gameplay a 24 v nové sestavě. Výsledek Ultra má 12 a 13 snímků za měřený úsek. Průlet a Ultra mají malý vzorek nebo různé množství streamování, takže z nich nelze určit zrychlení. Vykreslovací rozlišení bylo ve všech případech 256 × 160 px.

[Tabulka](benchmark.csv) · [Výchozí měření](bench-Gameplay.json) · [Nová sestava](bench-Experience.json)
