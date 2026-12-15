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
