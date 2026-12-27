# Strančice Open World · V0.7.7.1 · 27. 12. 2026

První hratelný webový okruh na základě `codex/v076-photo-reference` v commitu `7bdf301`. Větev `codex/v077-web-first-playable` zachovává model centra a školy. Další větve s policií, interiéry a simulací mají odlišnou historii. Jejich herní kód se neslučoval. Žádné nové domy ani ulice nebyly domodelovány.

[Zpracování záznamů a GPX](VIDEO.md) · [Výchozí model](../../../Geo/Photo/README.md)

## Hra

Otevři `Strancice_V0771.html` v aktuálním Chromu nebo Edge s WebGL 2. Hra nepotřebuje server. Pro slabší notebook začni profilem Ultra Low. Ukládání závisí na povoleném místním úložišti prohlížeče a umístění souboru.

| Klávesa | Činnost |
|---|---|
| E | Nastoupit u modré Lípy, po zastavení vystoupit |
| W / S | Plyn, brzda a zpátečka |
| A / D | Zatáčení, při chůzi pohyb do stran |
| Mezerník | Ruční brzda |
| C | Zadní kamera, přední pohled a vysoká kamera |
| R | Návrat na volný bod okruhu a zrušení rozjetého kola, pěšky návrat na vybrané místo |
| Myš | Klikni do scény, pak se rozhlížej bez držení tlačítka. Citlivost v menu. |
| Esc / M | Uvolnit kurzor / menu s nastavením a uložením / mapa s cílem |
| F | Nadhled při chůzi |

Začni na Revoluční. Sleduj zelenou trasu na minimapě a projížděj oranžové body ve správném pořadí. Po osmi bodech hra zaznamená čas kola. Pro návrat k zaparkovanému autu slouží tlačítko K autu. Pozice, kamera, postup kola, nejlepší čas a nastavení se ukládají ručně. Po načtení auto stojí. Stav okolního provozu se neukládá. Staré uložené pozice z procházky mají vlastní klíč.

## Trasa a hranice simulace

Vstupní osa osmi navazujících cest OSM měří 594,94 m. Revoluční, Pivovarská ve směru jednosměrky, Aloise Nováka, Na Vráž, náves Četníka J. Bojase a návrat na Revoluční. Vyhlazená jízdní stopa se mírně liší od osy. Rozmezí výšek na rastru je −9,37 až +4,30 m vůči 425 m Bpv. Původní návrh přes Uličku měl konflikty se statickými objekty, proto nebyl vybrán. Projektové souřadnice v metrech na východ a na jih i převod do UE zůstaly zachované.

Auto vychází z modelu Lipa_16 v Blenderu, má 23 448 trojúhelníků. Obdélníkový půdorys se kontroluje proti mřížce překážek po malých krocích. Vozidlo sleduje terén a reaguje na sklon. Model řízení používá rozvor 2,68 m a omezuje rejd s rychlostí. Neřeší skutečné převrácení, podvozek, deformace ani rotaci kol. Ruční brzda zesiluje brzdění bez simulace smyku. Pevné překážky mimo mřížku a výškové křížení mimo lávku zůstávají omezením. Kamera za autem může procházet zdí. Viditelná plocha zatím není plně průjezdný svět.

NPC využívají stejný pohybový model, jedou v jednom směru po okruhu a zastavují před překážkami. Přechod OSM 13902349864 propojuje části pěších cest 1525239651 a 1525239652. Chodci jsou zjednodušené animované postavy. Kolize mezi pohyblivými objekty používají konzervativní odstupy. Chybí předjíždění, objížďky i pravidla přednosti na celé síti. Dlouhé stání v jízdní dráze může vytvořit frontu. Zaparkovaná Lípa původní scény u náměstí je statická. Nastoupit lze do nové pojízdné instance.

## Výkon

Jednorázový vzorek v headless Chromiu 158 se SwiftShaderem, okno 1 080 × 680. Původní procházka měla výchozí kvalitu, hra profil Low a aktivní simulaci. Porovnání používá stejný pohled na náměstí, rozdílné vnitřní rozlišení a 30 vynucených překreslení. Nejde o dlouhodobý test FPS při jízdě.

| Ukazatel | V0.7.6 | V0.7.7 |
|---|---:|---:|
| Samostatný soubor | 14,13 MB | 25,71 MB |
| Čas do skrytí ukazatele načítání | 896 ms | 541 ms |
| Paměť geometrie na náměstí | 38,93 MB | 15,16 MB |
| Odhad JS haldy z prohlížeče | 167 MB | 97,4 MB |
| Krátký vzorek překreslení | 31,6 FPS | 28,2 FPS |

Výsledkem bylo méně dat v aktivních bufferech, kratší start a v tomto měření pomalejší překreslování. První zobrazení hry postupně doplňuje okolí. Celková RAM procesu, skutečná VRAM včetně ovladače a výkon Intel HD 4600 nebyly změřeny. Cíl 30 FPS na HP ProBooku zůstává otevřený.

Offline HTML obsahuje komprimované bloky obou detailů, proto je větší. Prostorové načítání do grafických bufferů rozbaluje nejvýše čtyři bloky současně a uvolňuje vzdálené bloky. Nejde o síťové stahování. Zůstává test zorného pole a původní materiály s barvami vrcholů. Vzdálená varianta vypouští drobné trojúhelníky a může mít mezery. Vozidla a postavy se kreslí instancovaně. Automatika může během jízdy snížit profil.

| Profil | Maximální šířka | Dohled na zemi | NPC auta / chodci |
|---|---:|---:|---:|
| Ultra Low | 640 px | 56 m | 2 / 2 |
| Low | 840 px | 78 m | 3 / 3 |
| Medium | 1 152 px | 112 m | 5 / 4 |
| High | 1 580 px | 154 m | 8 / 6 |

## Sestavení a kontrola

Z kořene projektu s připravenou scénou a výstupy V0.7.6 podle [předchozího postupu](../../../Geo/Photo/README.md). Je nutná stejná verze procházky v Saved/Review a její geometry.bin v Saved/Walk. Nepoužívej mezivýsledky jiných sestavení.

```sh
blender -b Saved/Photo/Strancice_V076.blend --python-exit-code 1 -P Tools/Blender/Playable/vehicle.py
python Tools/Blender/Playable/route.py
python Tools/Blender/Playable/build.py
node Tools/Blender/Playable/test.cjs
node Tools/Blender/Playable/browser.cjs
node Tools/Blender/Playable/look-test.cjs
python Tools/Blender/Playable/test_footage.py
```

- Blender 4.3.2 a Python sestavily model, trasu a hru. Node 24 a Playwright používají Chromium, případně cestu v proměnné CHROMIUM_PATH.
- Úspěšná kontrola 595 poloh auta, neprůjezdné vodní plochy, plynu, brzd a zpátečky. Deset minut simulovaného času při 30 krocích za sekundu, čtyři automatická kola, největší vzdálenost od nejbližšího vzorku stopy 0,536 m. Dvě další simulované minuty ověřily zastavení NPC, opětovný rozjezd a průchod chodce přes přechod.
- Offline Chromium prošlo nastoupením, jízdou vpřed, změnou kamery, ruční brzdou, uložením, načtením, vyproštěním, vystoupením, skokem na lávku, otevřením mapy a nastoupením přes tlačítko při šířce 375 px. Bez hlášené chyby WebGL. Nepokrývá fyzický telefon, všechny prohlížeče ani dlouhodobý běh grafické karty.
- FFmpeg prošel syntetickým testem se stopou i bez ní. Skutečné nahrávky DJI, import a fyzika Unreal Enginu čekají na ověření.

Podklady © ČÚZK a Zeměměřický úřad (CC BY 4.0), © OpenStreetMap contributors (ODbL 1.0).

## V0.7.7.1 — pohled myší

Kliknutí do 3D scény aktivuje Pointer Lock. Bez držení tlačítka myši se pohled otáčí stejným směrem jako myš (obraz světa opačným). Pokud prohlížeč uzamčení nepovolí, lze myš táhnout. Esc uvolní kurzor; C obnoví směr kamery auta při změně pohledu. Citlivost pohledu je nezávislá na řízení auta a ukládá se s hrou. Držení kurzoru se ukončí při otevření menu/mapy/nápovědy nebo ztrátě fokusu okna. Nový název HTML může znamenat jiné úložiště uložených her.

Ověřeno v offline Chromium: skutečné kliknutí a získání/opuštění zámku kurzoru, kontrolované události MouseEvent s movementX/Y (headless CDP nepředává spolehlivě fyzická relativní data myši), správné směry a citlivost, přetrvání natočení kamery ve vozidle a reset pohledu. Celý předchozí prohlížečový test a simulace čtyř kol rovněž prošly. Fyzická myš na uživatelově zařízení zatím neověřena.
