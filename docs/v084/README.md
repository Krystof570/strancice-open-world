# Strančice Online V0.8.4

Jednoho hráče vezme offline webová verze do celé oblasti 2 016 × 2 016 m. Vychází ze sjednocené větve V0.8.3, commit 4d96015. Čas a počasí v této sestavě jsou výtvarná simulace.

## Spuštění

1. Rozbalte ZIP. Otevřete **Strancice_V084.html** v aktuálním 64bitovém Chromu nebo Edge s aktivním WebGL 2 a hardwarovou akcelerací. Soubor obsahuje vše potřebné ke hře. První načtení zahrnuje dekompresi mapy, vytvoření textur a překlad shaderů.
2. V menu ponechte Medium nebo vyberte jiný profil. Na výkonném počítači zkuste High a Ultra. Chcete-li nastavení zachovat i při pomalé jízdě, vypněte automatické snižování detailů.
3. Nastavte denní dobu a počasí. Pro stálý čas vypněte střídání dne a noci. Za 24 minut simulace proběhne jeden den. V menu se čas zastaví. Při výrazném poklesu FPS se zpomalí i simulace.
4. Klikněte na **Hrát / pokračovat**. Při první návštěvě místa nechte doběhnout načítání okolí. Nastavení změníte přes Esc nebo Menu. V uložené pozici se zachová i čas, počasí a vlhkost.

Spravované prohlížeče někdy blokují místní soubory. V takovém případě lze přímo v rozbalené složce spustit příkaz `python -m http.server 8080 --bind 127.0.0.1` a otevřít [lokální hru](http://127.0.0.1:8080/Strancice_V084.html). Uložené pozice jsou v úložišti konkrétního prohlížeče a původu stránky.

## Doporučená trasa

| Místo a čas | Čeho si všimnout |
|---|---|
| Náměstí, 15.36, jasno | Koruny a jejich stíny, podloubí, skla a spáry mezi kameny |
| Stejné místo, 22.00 | Světelné kužely, lampy a osvětlené výlohy |
| Přejezd, 18.00, déšť | Mokrá silnice a odraz závory na High či Ultra |
| Rybník, 17.00, jasno | Břeh, barevné přechody, odraz korun a pohyb vln |
| Nástupiště, 6.30 | Barva ranního světla na soupravě, ocel kolejnic a pražce |
| Revoluční, po dešti | Odraz oblohy a lokální změny lesku |

Po přepnutí z deště na jasno povrchy přibližně 75 sekund simulace vysychají. Volba Po dešti udržuje vlhký stav. Sluneční dráha je přibližná. Rozsvěcení nesouvisí s osobními údaji ani se skutečnou přítomností lidí.

## Ovládání

| Klávesy | Funkce |
|---|---|
| W A S D, myš, Shift | Chůze, rozhlížení a rychlejší pohyb |
| M, spodní seznam míst | Mapa, volba cíle a přesun mezi místy |
| T, C, mezerník, R, E | Auto na volné komunikaci, kamera, ruční brzda, návrat na trasu a výstup |
| V | Přivolání a jízda výtahem u stanice |
| J nebo K, E, G | S9 ve směru Mnichovice či Světice, nástup u otevřených dveří a zkrácení čekání na odjezd |
| C a Q ve vlaku | Sedadlo a přesun po schodišti |
| F3 | Údaje o výkonu, paměti geometrie a instancích |

## Grafické profily

| Profil | Dohled na zemi | Limit šířky | Stínová mapa | Vzorky stínu | Nejbližší světla | Hlavní rozdíl |
|---|---:|---:|---:|---:|---:|---|
| Ultra Low | 50 m | 576 px | 768 | 1 | 3 | Krátký dohled, základní světlo, materiálová barva |
| Low | 70 m | 752 px | 1 024 | 1 | 4 | Oblaky, směrový lesk, vyhlazení hran |
| Medium | 112 m | 1 152 px | 1 536 | 5 | 6 | Mapa oblohy, mikroreliéf, filmová křivka, okolní zastínění |
| High | 154 m | 1 920 px | 2 048 + 1 024 | 9 | 9 | Druhá stínová kaskáda, odrazy, časová historie, volitelný HDR mezibuffer |
| Ultra | 222 m | 3 840 px | 4 096 + 2 048 | 16 | 12 | Delší paprsky odrazu, jemnější kontaktní zastínění, nejvyšší limit detailů |

Šířka je strop, omezuje ji rozměr okna, poměr stran a škála obrazovky. V nadhledu je dohled 1,6násobný. Uvedené počty vzorků platí pro blízkou kaskádu. Všechny režimy načítají stejné zdrojové mapy materiálů. Na starých kartách může být omezením i paměť. Pro plynulost na konkrétní kartě chybí měření. Přepnutí na Ultra nezvýší přesnost podkladů budov.

## Co ověřit v galerii

V širším balíku otevřete **Srovnani_V084.html**. Posuvník dělí snímky v téže kameře. Mapka přepne na nejbližší měřené místo. Nahoře najdete páry ve stejném profilu, pod nimi oddělené ukázky počasí a ovládání. Obrázky dokládají vzhled webové hry. Přímé srovnání s fotografiemi jednotlivých skutečných staveb zůstává omezené dostupností originálů.

Podrobný původ povrchů uvádí [katalog](materialy.md). V repozitáři jsou také dokumenty [renderer a prototypy](renderer.md), [kontrola V0.8.4](testy.md) a [sestavení](../../Tools/Blender/Playable/v084/README.md).
