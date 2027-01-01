# Strančice Online V0.9.4 · výkon a stabilita

Vývojová větev `codex/performance-stability` navazuje na V0.9.4 v commitu `153cdaf`. V balíčku Offline otevři Strancice_Performance.html. V menu rozbal Vykreslování a výkon. F3 ukazuje výkonnost při hraní. V Offline ZIP jsou výsledky měření, omezení, původ dat a pokyny pro vývojáře. Web ZIP má samostatný dokument, verzovaný JavaScript a jeho předkomprimovanou kopii pro HTTP. Gzip snižuje přenášený skript ze 46,89 MB na 33,97 MB. ZIP obsahuje obě varianty pro různé servery. Distribuční balíčky jsou připravené pro soukromé testování.

## Změny

- Vlak, auta, autobusy, chodci a kabiny výtahů mají konzervativní obálky pro vyřazení geometrie mimo obraz. U každého vozu S9 se neprůhledné díly a skla posílají ve vlastním průchodu. Pořadí trojúhelníků uvnitř skupiny i původní materiálové vlastnosti zůstávají zachované.
- Stínové průchody vyřazují části dlaždic mimo ortografický objem dané stínové mapy. Při postupném načítání se aktualizace stínů spojují. Posun od kotvy aktualizaci stále vyvolá. Výchozí velikosti stínových map, počet vzorků stínu, materiály, modely a úrovně detailu se na této základní sestavě shodují. Zkoušená úprava vzorků v shaderu po pilotním měření vypadla.
- Sektory mají čtyři souběžná dekódování, přednost okolí hráče a bonus pro sektory ve směru pohledu. Starý detail se uvolní po úspěšném nahrání nového. Rozpracované vzdálené sektory nevracejí buffery do paměti. Sestavování terénních sítí mezi snímky má měkký rozpočet 6 ms. Jedna síť se dokončuje bez přerušení a může rozpočet překročit. Náhlý skok přes mapu může několik snímků ukazovat postupně doplňované okolí. Kolize a výšková síť zůstávají nezávislé na nahrávání renderovaných sektorů.
- Pět původních profilů doplňují rozlišení 50–125 %, limit 30/60/120 FPS, nastavení dohledu, stínových map, odrazů a fullscreen. Adaptivní rozlišení mimo Ultra snižuje pouze velikost rastru a po zotavení ji zvyšuje. Nabídka doporučí výchozí profil podle detekce softwarového vykreslování. Herní vstupy se zpracovávají v každém kroku bez čekání na další vykreslení. Pádem pod přibližně 10 FPS se i nadále uplatní bezpečnostní strop délky simulačního kroku.
- Při ztrátě WebGL se zastaví snímkový cyklus, uvolní se kurzor a zobrazí se tlačítko pro čistý restart ze stejné adresy. Hra pokračuje od záznamu, který hráč předtím uložil. Načítání zachovává klíče pro V094 i starší V077. Vadná uložená poloha se odmítne před resetováním vlaku a dalšího stavu. Při nepovoleném Pointer Lock funguje rozhlížení tažením. Citlivost zůstává nastavitelná.

## Měření a jeho hranice

Porovnání je v souborech before.json, after.json a benchmark.csv. Pro každou scénu jsou zaznamenané FPS, 1% low, percentily délky snímku, práce JavaScriptu v draw, volání GL, odeslané trojúhelníky, paměť a počet čekajících sektorů. Měření po dávkách zachytí i práci, kterou prohlížeč přesune do grafického procesu. Počet trojúhelníků je počet odeslaných primitiv včetně stínových průchodů, nikoli počet skutečně rasterizovaných viditelných trojúhelníků.

Linux, Chromium 156, ANGLE/SwiftShader, AMD EPYC 7763, limit CPU 2 jádra. Rastr 640 × 360 px, DPR 1, jasné počasí ve 14.24, adaptace vypnutá a stejné výchozí nastavení obou verzí. Statické kamery u nádraží a na Partyzánské mají před měřením nahrané sektory. Třetí případ zahrnuje posun o 149 m a dopočítávání dalších sektorů. Čtvrtý případ používá Ultra. Časy načtení jsou přenos z loopbacku do zmizení indikátoru, bez reálného internetu nebo měření první inicializace ovladačů Windows.

CPU zahrnuje relativní procesový čas včetně softwarového grafického procesu a může převýšit 100 % na více jádrech. RSS procesu je rezidentní paměť podle hostitelského OS. Součet může započítat sdílené stránky vícekrát. GL buffery jsou účetní součet předaných alokací, bez textur, framebufferů a kopií ovladače. Skutečnou VRAM a procento vytížení fyzického GPU Cloud neposkytl. Jednotky MiB odpovídají 1 048 576 bajtům. Při malém počtu snímků může 1% low vycházet z jednoho intervalu. Ve zdejším softwarovém prostředí výsledek nepoužívej jako předpověď 60 FPS.

Geodata, herní pozice a zabalené textury se porovnávají bajtově se vstupní verzí. Hra používá původní textury JPEG a materiálové mapy. Komprese gzip šetří přenos. Překomprimování textur na GPU, occlusion culling a nové HLOD zůstávají k posouzení až po měření na fyzickém GPU. Největší rozdíl v práci vzniká za pohybu při odesílání stínové geometrie a souběžném načítání.

## Naměřený dopad

| Kamera a profil | Průměrné FPS | Nejhorší 1 % FPS | P95 snímku v ms | Volání GL na snímek | Trojúhelníky na snímek | Špička GL bufferů v MiB |
|---|---:|---:|---:|---:|---:|---:|
| Nádraží Medium | 1,15 → 0,85 | 0,47 → 0,76 | 2 126 → 1 312 | 118 → 117 | 268 758 → 239 836 | 27,69 → 27,90 |
| Partyzánská Medium | 1,69 → 1,46 | 0,71 → 0,73 | 1 003 → 1 378 | 45 → 44 | 128 339 → 81 443 | 26,34 → 27,03 |
| Průjezd Medium | 0,92 → 1,00 | 0,67 → 0,50 | 1 496 → 1 980 | 178 → 113 | 406 889 → 193 388 | 34,80 → 35,11 |
| Nádraží Ultra | 0,38 → 0,38 | 0,31 → 0,35 | 3 214 → 2 898 | 212 → 209 | 556 843 → 410 357 | 44,42 → 44,97 |

Během průjezdu se odeslalo přibližně o 52 % méně trojúhelníků a vykonalo o 37 % méně volání. Za rychlého přesunu na konci čekalo 71 sektorových úloh oproti původním 57. Část práce se záměrně rozložila do dalších snímků. Doba od spuštění do zmizení indikátoru se v tomto běhu změnila ze 4,80 na 4,52 s. Při srovnání softwarem vykreslených FPS jsou patrné rozdíly mezi scénami i běhy. Ve statických scénách je menší objem geometrie spolehlivějším výsledkem než odhad rychlosti z malého vzorku. Opakování před opravou uložených voleb se shodným vykreslováním při výchozím nastavení naměřilo při průjezdu 1,23 FPS a 175 002 trojúhelníků na snímek. Surová měření jsou v repeat-before-menu-fix.json.

Doplňkové měření nádraží při volitelném rozlišení 50 % použilo rastr 320 × 180 px a dosáhlo 2,23 FPS v 29 snímcích. Tento výsledek má vlastní soubor half-resolution.json. Do tabulky stejného rozlišení se nezapočítává.

## Regrese a běh s opakovaným přesunem

- Testoval se webový build přes HTTP na loopbacku. Skript přišel s hlavičkou gzip, po načtení se síť odpojila. Prošlo všech pět profilů, návrat do Ultra Low, změna formátu okna, zapnutí a vypnutí celé obrazovky, Pointer Lock i rozhlížení při simulovaném odmítnutí této funkce.
- Uložení prošlo šesti opakovanými načteními, nákupem, konzumací a odmítnutím poškozených údajů. Nástup a odjezd S9 prošly ve skutečné hře. Samostatně prošly regresní modely 22 tras auta, čtyř výtahů, místní dopravy a vlaku včetně sběrače. Vnější pláště tří vozů při kreslení obou průchodů klesly z 55 036 na 27 518 trojúhelníků. Průchod interiéru zůstal zachován.
- Opakovaný běh trval 167 sekund mezi prvním a posledním vzorkem. Hra prošla 31 cyklů po sedmi místech a 217 kontrol WebGL. Na konci se vyvolalo ukončení grafického kontextu a zobrazila se možnost obnovy. Zaznamenané JavaScriptové chyby a chyby konzole mají v reportu počet nula.
- Při návratu do stejného místa měl první i poslední cyklus 17,86 MiB sledovaných GL bufferů a 966 objektů. Nejvyšší součet alokací během testu byl 19,10 MiB. Součet RSS sledovaných procesů na konci prvního a posledního cyklu byl 1 126 a 995 MiB. V tomto běhu se neprojevil trvalý růst. Výsledky nepokrývají několikahodinové hraní, všechny kombinace voleb ani behaviorální rozdíly GPU.
- Samostatný HTML soubor prošel testem s vypnutou sítí po načtení z loopbacku. Přímé schéma file: zde blokuje politika Chromia. Po následné opravě zobrazení uložených zlomkových nastavení proběhl znovu benchmark hotového HTML a cílený offline test jejich obnovy. Prodloužený cyklus se vztahuje k sestavení 3e4a653b se stejnou simulací a správou sektorů. Průchody v Edge a Firefoxu zatím chybějí. Firefox pro Playwright se nepodařilo stáhnout kvůli HTTP 403 a Edge nebyl v prostředí nainstalovaný.

## Reprodukce

Z kořene repozitáře se sestaveným `Saved/Review/Strancice_V094.html`. Použij Python 3, Playwright a pro systémový vzorek RSS knihovnu psutil. Nastav v příkazech skutečnou cestu k prohlížeči. Pro běh na fyzickém GPU vynech --software. Parametr --gpu-timer zapne volitelný odečet hardwarového čítače na podporovaném ovladači. Pro Edge ve Windows použij `--channel msedge`, pro podporovaný Firefox Playwright použij `--engine firefox`. Zařízení, ovladače a prohlížeče porovnávej vždy v rámci vlastního páru měření.

```sh
P=Tools/Blender/Playable/performance
R=Saved/Review
D=docs/performance
python "$P/build.py" "$R/Strancice_V094.html" "$R/Strancice_Performance.html"
for variant in Strancice_V094 Strancice_Performance; do
    label=before
    test "$variant" = Strancice_Performance && label=after
    python "$P/bench.py" "$R/$variant.html" "$D/$label.json" \
      --browser /usr/bin/chromium --software --preload --settle 7 --warmup 1.5 --width 640 --height 360 --seconds 13
done
python "$P/compare.py" "$D/before.json" "$D/after.json" "$D/benchmark.csv"
python "$P/release.py" "$R/Strancice_V094.html" "$R/Strancice_Performance.html" "$R"
python "$P/stability.py" "$R/Strancice_Performance.html" "$D/stability.json" \
  --browser /usr/bin/chromium --software --web "$R/Strancice_Performance_Web" --seconds 165
```

[Webové sestavení a licence](DEPLOY.md) · [Integrace](INTEGRATION.md) · [Nálezy a limity](FINDINGS.md)
