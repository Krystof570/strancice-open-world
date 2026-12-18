# WORK_PROGRESS

## V0.7.5 · 15.–18. 12. 2026

- Výchozí `edb94d0` už obsahoval první úsek Pivovarské a rybníky. `77bedf3` zachytil osm výchozích pohledů, `a5a0852` doplnil náměstí a nádraží a `cfbb2de` uložil exporty. `3242d4a` doplnil evidenci průzkumu.
- `8940520` upravil školu, branku a parkování. `e26e52a` doplnil šest srovnání. `e1cfb9a` přidal samostatnou 3D procházku. `8abff8c` přidal kontrolu materiálů a oddělený náhled pro UE.
- Ve webovém náhledu po `2ff272c` přibyly překážky, ovládání úsporného režimu a test průchodu brankou přímo z pátého stanoviště. [Výsledky](Geo/School/walk_check.json) se týkají jen webové kamery.
- [Aktuální předání](DIGITAL_TWIN_HANDOFF.md) vychází ze scény se školou. Další průzkum má pokračovat od Z25D ke spodnímu konci parkování a mostku, z opačné strany zpět a podél Sokolské. Při kontrole průjezdnosti nezaměňovat webovou kameru s herní fyzikou.

## V0.7.5 · sestavení, porovnání a předání 14. 12. 2026

- `83c26f8` doplnil úpravy mapy a 184 položek evidence. `2e544a4` uložil editovatelnou vrstvu a první záběry. `b7074da` doplnil porovnání a kontrolu všech 59 definičních čar.
- `5997562` obsahuje 54 FBX, 12 GLB, kontrolu zpětného načtení a offline galerii. `bdd78b9` přidal volitelný náhled rozmístění do editorového importu a tři přenosné testy.
- [Jedním příkazem sestavíš scénu i galerii](DIGITAL_TWIN_HANDOFF.md). [Report](TEST_REPORT.md) odlišuje kontroly geometrie a testy herních dat od zbývajícího měření ve hře.

Další práce začíná ověřením pokračování Pivovarské a Revoluční, vchodů školy a venkovního pohledu na náměstí. U mostku neotvírat provoz jen na základě doplněného povrchu. Před nasazením přenést i změny původních vrstev a změřit kolize i výkon.

## V0.7.5 · první průchod geometrií

Na `b6c75c1` navazuje sestavení výřezu 2 016 m. V Blenderu proběhla úprava břehů osmi vodních ploch, vizuálního propojení Pivovarské a šesti hřišť, fasády školy, chodníků a vegetace. [Evidence prvků](Geo/DigitalTwin/features.json) · [sestavení](Geo/DigitalTwin/build.json). Po sestavení V0.7 spusť `python Tools/Blender/DigitalTwin/prepare.py` a `blender -b Saved/V07/Strancice_V07.blend --python-exit-code 1 -P Tools/Blender/DigitalTwin/build.py`. Exporty a kontrola výsledků navazují samostatně.

## V0.7.5 · převzetí dat 14. 12. 2026

Výchozí integrace `ff8eedf3` obsahuje obě větve V0.7. [Porovnání 17 větví](Geo/DigitalTwin/Branches.md). Převzato 87 záznamů a 147 kotev včetně všech 118 původních. Prošlo 15 scénářů, dvě nativní sady pravidel, dvě kontroly obsahu, pět testů tras a reprodukce spojů. Editor UE nebyl spuštěn.


## V0.7 · work/v07-realistic-strancice

Výchozí integrace `codex/v061-complete-integration` je na commitu `e80af9b`. Obsahuje předchozí assety, dvě jezditelná kola a náhledy veřejné dopravy. Nová práce přidává vizuální vrstvy k původním datům.

### Milník 1 · referenční scéna a povrchy

- Osm skutečných Blender renderů výchozího stavu a JSON se shodně definovanými kamerami.
- Sedm sdílených povrchů s původními mapami barvy, roughness a OpenGL normal. Zdroj i PNG jsou v repozitáři.
- Kontrolní otisk 2 984 existujících georeferencovaných meshů. Zdrojový Blender svět a původní sada fasád tvoří výchozí stav této série.
- Pokračování začíná exportem, reimportem a vrstvením fasád na stejnou scénu. Navazuje nádraží, uliční detaily a odpovídající rendery po úpravách.

Přesný commit tohoto stavu vrátí `git log -1 --format=%H -- WORK_PROGRESS.md`.

### Milník 2 · fasády

- Výchozí vizuální audit a materiály jsou v `5eaf29e`.
- Hotovo 826 modulárních fasád a čtyři veřejné detaily v 50 dlaždicích. Původní budovy se doplňují o fasádní vrstvy. Připravené dva LOD, skutečný obnovitelný zdroj Blend a 100 zpětně ověřených FBX.
- Další krok je finální audit společné scény s nádražím, mobiliářem a upravenými materiály. Pracuje se na veřejné vrstvě a párových renderech.

### Milník 3 · veřejný prostor a nádraží

- Fasády jsou v `febc557`.
- Hotovo 79 rozmístění včetně 14 označníků, 13 přístřešků, 20 lamp, 17 krátkých zahradních modulů, přístřešku nástupiště, nadchodu a trakčního vedení. 20 FBX a 7 GLB je zpětně načteno.
- Aktualizovaný svět sestaví `save_world.py`. Další krok je uložit finální páry renderů a materiálové restyly sedmi interiérů.

## Archiv V0.4.3

# Průběh V0.4.3

Větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

- V0.4.2 začíná na `61c8efa`. Kontrolní bod obnovy je `f22663b`. Z minulého běhu se obnovily poznámky. Původní výstupní scéna a WAV nebyly v dostupných souborech.
- `bb335a6` ukládá reprodukovatelný GIS plán s 959 identitami RÚIAN, 188 570 plochami komunikací před detailní korekcí Z a 5 573 instancemi vegetace. [GIS audit](Geo/CompleteWorld/geo_audit.json)
- `dfe609c` ukládá prototyp hráče s 23 kostmi a osm syntetických smyček Lípy. [Hráč](Geo/CompleteWorld/Player/rig.json) · [Lípa](Geo/CompleteWorld/LipaAudio/audio.json)
- `7269b00` ukládá profil cílového UE 5.9.0 a tři statické FBX náměstí. Umístění a meze souborů byly ověřené v Blenderu. Editorový import V0.4.2 existuje samostatně ve větvi `codex/v042-ue59`. [Umístění náměstí](Geo/CompleteWorld/SquareFBX/placement.json)
- `7f0e7c0` uložil první sjednocenou editovatelnou scénu 1:1 s nativní geometrií. `50dff68` přidává 362 kandidátů korun z ortofota ČÚZK a 63 skupin ukončení hran zpevněných ploch až k terénu. Hotová scéna má 5 985 instancí vegetace a 9 168 scénových objektů.
- Dvanáct binárních částí a SHA-256 manifest se složí do jednoho editovatelného .blend. Ověřeno 2 658 společných terénních vrcholů s rozdílem 0 m a 6 573 vzorků povrchů bez zjištěného pronikání vozovek do terénu. Dům RÚIAN 14545101 má doplněno 54 segmentů soklu. [Návod](Geo/CompleteWorld/README.md) · [Audit](Geo/CompleteWorld/reopen_audit.json)

- Kontrolní bod s tímto souborem ukládá pět dokončených renderů finální kompozice. Poslední revizi tohoto záznamu zobrazí `git log -1 -- WORK_PROGRESS.md`. [Rendery](Geo/CompleteWorld/Previews)

Přesný další krok v cílovém prostředí je spustit přípravu kopie geografické úrovně v UE 5.9.0 na Windows. Začni importem tří statických FBX náměstí podle `Geo/CompleteWorld/SquareFBX/placement.json`, porovnej kotvy s původním Landscape a zkontroluj materiály a vizuální překryv. Potom otestuj pěší trasu, kolize a jízdu Lípy podle [předání](HANDOFF.md). Zaznamenej skutečný výsledek do [zprávy o testování](TEST_REPORT.md).
