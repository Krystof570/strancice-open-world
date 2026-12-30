# Volba rendereru a skutečný rozsah V0.8.4

## Rozhodnutí

U hratelného webového exportu ponecháváme vlastní WebGL 2. Výhodou je přímé použití zabalené geometrie, LOD a indexů, instancí, pohybu výtahů, podvozku vlaku a návaznosti mezi terénem a kolizní mřížkou. K porovnání existují dva malé oddělené prototypy. Neupravují zdrojovou mapu ani neodesílají data mimo počítač.

| Varianta | Výhoda | Výkon a kompatibilita | Práce nutná před přechodem |
|---|---|---|---|
| WebGL 2, současná sestava | Vlastní prostorové členění, přímé řízení bufferů, jeden offline soubor | Spuštěno v Chromium na SwiftShaderu. Zatížení roste s počtem pixelů, prostupy stínů, efekty přes celý obraz a dohledem. | Udržovat GLSL a přidat fyzická měření na GPU. |
| Three.js 0.180.0, MIT | Standardní materiály, načítání modelů a knihovna postprocessingu | WebGLRenderer vykreslil vybrané trojúhelníky. Převod na plovoucí souřadnice a duplikované vrcholy v prototypu je paměťově drahý. | Napsat adaptéry pro packed atributy, instancing, specializované programy a zachovat culling. |
| Babylon.js 8.31.0, Apache 2.0 | PBR, řízení scény, inspektor a nástroje pro efekty | Engine s WebGL 2 vykreslil stejný výřez. Náklad na scénu a převod materiálů je nutné měřit v plné hře. | Sjednotit orientaci trojúhelníků, materiály, správu LOD a koordinaci simulace se scénou. |
| WebGPU | Výpočetní shadery, větší volnost ve správě zdrojů a přípravě instancí | Volání requestAdapter v obou sondách v testovací relaci vrátilo null. Měření WebGPU se neuskutečnilo. | Vyžaduje kompatibilní adaptér, bezpečný kontext a záložní cestu. Port WGSL a validace rozložení bufferů. |
| Unreal Engine 5 | Lumen, virtuální stínové mapy, nástroje pro streaming a materiály, samostatný cíl Windows | Unreal/StranciceOpenWorld.uproject má EngineAssociation 5.9. V prostředí chybí UnrealEditor. Nativní výkon a kompatibilita assetů neověřeny. | Samostatná kontrola importu, vzhledu, ovládání a kolizí v příslušném editoru a validační build pro Windows. |

## Oddělený pokus

Skript Tools/Blender/Playable/v084/lab/test.py dekóduje původní indexované bloky do okruhu 47 m od [938, 971]. Obě knihovny dostanou totožných 206 247 trojúhelníků, barvy vrcholů, kamery a rozlišení 640 × 360. Prototypy řeší načtení dat a základní osvětlení. Chybí v nich dynamicky generované povrchy, nové střešní díly, řízení, fyzika a UI. Černé a otevřené plochy jsou viditelným důsledkem chybějících vrstev a rozdílného stínování. Obrázky se nezapočítávají do herních srovnání.

[Three.js](laborator/lab-three.png) · [Babylon.js](laborator/lab-babylon.png) · [Časy a stav rozhraní](testy/lab.txt)

Po zahřívacím průchodu se měřilo pět vykreslení včetně synchronizace přes readPixels, vždy na softwarovém adaptéru. Mediány přibližně 3,54 s a 5,67 s ovlivňuje souběh ostatních procesů, odlišné osvětlení i kompilace. Pro volbu rychlejší platformy jsou neprůkazné. Při dalším testování doporučujeme izolovaný běh na jedné dedikované kartě, stejnou geometrii včetně dynamických vrstev a dlouhou jízdu s měřením mediánu i 95. percentilu doby snímku.

## Co se vykresluje

1. **Mapa a stíny.** Původní výběr dlaždic, test zorného pole a instance běží nad mapou V0.8.3. Blízká stínová mapa pokrývá 184 m ve světelném prostoru. High a Ultra přidávají soustřednou mapu s přibližně 484m záběrem. Přechod mezi oběma ortografickými měřítky je plynulý podle okraje. Jde o dvě úrovně kolem hráče, bez dělení frusta v prostoru kamery. PCF využívá hardwarové srovnání hloubky. Odlitky mimo načtené okolí mohou chybět.
2. **Povrchy a světlo.** Odlesk hlavní scény má distribuci GGX, aproximace Smith a Schlick, známé kovy vlastní hodnotu F0 a omezenou difuzní složku. Jemný šum mění drsnost a normálu odvozenou z gradientu výšky. Základní barva je z geometrie. Klasifikace kovu je diskrétní. Část výpočtů používá přibližnou gama korekci, a proto nelze výsledek považovat za kalibrovaný fyzikální řetězec.
3. **Prostředí.** Sférická textura oblohy vytváří barevné osvětlení a odrazy s úrovní mipmapy podle drsnosti. Rozptýlené světlo doplňuje hemisférická výplň a teplý odraz od země. Chybí víceodrazové GI a dynamicky počítané světlo z barevných stěn. Protisvětlo v listech simuluje prostup, bez výpočtu úplného podpovrchového rozptylu.
4. **Reliéf.** U štěrku se před vzorkováním posouvá pozice v mapě výšek v osmi krocích zblízka na High a Ultra. Kresbu doplňuje mísení tří kolmých projekcí a posunutých dlaždic. Větve se pohybují ve vertex shaderu. Vozovka a trať nemají skutečný výškový displacement. Procedurální kryty, spáry a trhliny jsou ploché. Chybí obecný editor prostorových obtisků.
5. **Obloha a počasí.** Sklon světla řídí hodiny, pohyblivá oblaka vznikají z periodického pole. Barevný horizont, záře, výšková exponenciální mlha a radiální vzorky viditelnosti slunce simulují atmosféru. Jde o analytické a obrazové aproximace. Chybí vícenásobný fyzikální rozptyl a prostorová mřížka objemové mlhy. Déšť je animovaná obrazová vrstva, která může být vidět i v interiéru. Vysychání mění drsnost a odraz.
6. **Obrazové efekty.** Od Medium se vyhodnocují párové vzorky linearizované hloubky jako kontaktní ambientní zastínění. Samostatný test stínu paprskem pro každý zdroj chybí. High a Ultra sledují odrazy po 14 či 24 krocích v obraze, s návratem k prostředí, když není k dispozici zásah. Ořezání obrazu a chybná hloubka tenkých objektů mohou odraz zkrátit.
7. **Dynamický rozsah.** Pokud jsou dostupná rozšíření EXT_color_buffer_float a EXT_float_blend a framebuffer je úplný, High a Ultra používají RGBA16F. Jinak používají RGBA8. Barevné mapování částečně mísí původní jas s filmovou aproximací ACES. Výstup do canvasu je SDR.
8. **Vyhlazování.** Low a vyšší profily vyhlazují hrany podle lokálního kontrastu. High a Ultra přidávají čtyřfázový posun projekce, reprojekci předchozí barvy pohybem kamery a potlačení historie při změně jasu, teleportu, změně rozměrů nebo počasí. Chybí vektory pohybu jednotlivých vozidel. Při rychlé jízdě je možná slabá stopa. Porovnávací fotografie jsou jednotlivé snímky, účinek časové akumulace je třeba ověřovat v pohybu.
