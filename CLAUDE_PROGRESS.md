# Stav prací (aktualizace 2026-12-15)

## Hotovo a zkontrolováno v tomto prostředí

- P0: 87 míst (78 v herním čtverci), 147 herních kotev, offline mapa, validátor.
- P1: modulární knihovna a 7 interiérů (GLB), 5 spawnů s náhledy, vizuální balík náměstí s porovnáním před/po.
- P2: morph targety poškození Lípy se zachovanou kostrou a koly, datový model poškození, konfigurace simulace a 11 testovacích scénářů.

- Větev `claude/v07-interiors`: interiéry vybavené (sokly, topení, závěsy, koberce, police, regály se zbožím, nářadí), průchodnost 0 chyb, pohledy z výšky očí v `Assets/StranciceLife/Previews/eye/`.
- Kompatibilita s Codexem v07: jeho portable testy prošly s novou databází po úpravě pevných počtů (patch `Integration/codex_v07_location_counts.patch`). Jeho opravy interpretu scénářů jsou převzaté beze změny. Původní obsah `TEST_REPORT.md` je obnoven (dříve ho moje zpráva přepsala).
- Review Workovy větve v07 (vlastní rendery před/po ze stejných kamer): tráva a pole splývají do bledé plochy, dlažba na náměstí zmizela, keře vypadají jako sudy, průmyslové haly u nádraží dostaly okenní řady jako panelák. Jeho soubory jsem neměnil; nálezy jsou v handoffu.

- Kontrola 13 pohledů z výšky očí našla vady: u 4 pohledů (student_home pokoj/ložnice, adult_flat obývák/ložnice) kamera stojí u příčky nebo dveří a výhled zakrývá hnědá plocha, v čekárně vypadá modrý automat nakloněný. Je to chyba pozic kamer/umístění, ne vybavení; neopraveno (render trvá ~4 min na pohled).

## Neověřeno / neuděláno

- Žádný import do Unreal Engine, kompilace, hratelnost ani výkon.
- Žádná terénní kontrola; vstupy, vnitřní body a dispozice interiérů jsou návrhy nebo fikce.
- Nenapraveno: nálezy z review Workovy v07 (viz výše) – je to jeho oblast, předáno jako seznam. Oddělitelné díly vozu, okna vzdálených domů a LOD/UCX zůstávají neudělané.
- Seznam míst není úplný (katalogy šlo načíst jen zčásti; web obce a jízdní řády se nenačetly).
- Adresy nejsou ověřené proti adresním místům RÚIAN.
- Výšky a volný prostor spawnů jsou zkontrolované jen proti vizuální scéně, ne proti kolizím v enginu.
- LOD jsou jen doporučení, samostatné LOD meshe a UCX kolize se negenerovaly (kolize jsou popsány v JSON).
- Odpadávání dílů vozu a materiály rozbitých skel/světel jsou jen v datech (plus maska prasklin).
- Výlohy (`SM_shopfront`) jsou připravené, ale na náměstí neumístěné.
- Animované dveře a zvedák v autoservisu potřebují logiku v enginu.

## v0.7.6 – opravy kamer interiérů (větev `claude/v076-interactive-buildings`)
- Kamery z výšky očí přesunuty z `render.py` do `rooms.py` (`EYE`, `LEVEL_VIEWS`); identifikátory objektů ani exporty se nezměnily.
- Opraveno (poloha kamery): `student_home/pokoj` (stála u rohu příček, zakrývaly ji dveře/skříň), `student_home/loznice` (skříň u objektivu), `adult_flat/obyvak` (u příčky za pohovkou), `adult_flat/loznice` (skříň 0,5 m od objektivu), `student_home/obyvak` (kamera stála přímo v květině `plant_18`).
- Modrý automat v čekárně: geometrie `ticket_machine` je osově zarovnaná (bez náklonu); zdánlivý náklon vzniká sklopenou kamerou s 17mm objektivem. Řešení: opravené pohledy jsou vodorovné (`LEVEL_VIEWS`, cíl ve výšce očí, `shift_y=-0.1`).
- Nové `Tools/Interiors/check_cameras.py` (bez Blenderu): kamera ne ve stěně/nábytku, žádný vysoký nábytek <1 m v zorném poli. Výsledek podle Claude: 14/14 ok; staré polohy zachytí 2 z 4 vad (ložnice). Dveře a příčky nejsou plně pokryty kontrolou.
- NEOVĚŘENO: nové rendery nevznikly (v prostředí není Blender/bpy). Spustit `blender -b -P Tools/Interiors/render.py -- --eye student_home adult_flat waiting_room` a prohlédnout 7 náhledů v `Previews/eye/`.
- Při přenosu patche 1601621 zachována původní funkce `lamp()`, kterou patch omylem odstranil a `eye_level()` ji stále volá. Nové rendery zůstávají neověřené.
