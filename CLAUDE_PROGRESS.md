# Stav prací (2026-12-13)

## Hotovo a zkontrolováno v tomto prostředí

- P0: 67 míst (64 v herním čtverci), 118 herních kotev, offline mapa, validátor.
- P1: modulární knihovna a 7 interiérů (GLB), 5 spawnů s náhledy, vizuální balík náměstí s porovnáním před/po.
- P2: morph targety poškození Lípy se zachovanou kostrou a koly, datový model poškození, konfigurace simulace a 11 testovacích scénářů.

## Neověřeno / neuděláno

- Žádný import do Unreal Engine, kompilace, hratelnost ani výkon.
- Žádná terénní kontrola; vstupy, vnitřní body a dispozice interiérů jsou návrhy nebo fikce.
- Seznam míst není úplný (katalogy šlo načíst jen zčásti; web obce a jízdní řády se nenačetly).
- Adresy nejsou ověřené proti adresním místům RÚIAN.
- Výšky a volný prostor spawnů jsou zkontrolované jen proti vizuální scéně, ne proti kolizím v enginu.
- LOD jsou jen doporučení, samostatné LOD meshe a UCX kolize se negenerovaly (kolize jsou popsány v JSON).
- Odpadávání dílů vozu a materiály rozbitých skel/světel jsou jen v datech (plus maska prasklin).
- Výlohy (`SM_shopfront`) jsou připravené, ale na náměstí neumístěné.
- Animované dveře a zvedák v autoservisu potřebují logiku v enginu.
