# Vizuální posouzení a náměstí Emila Kolbena

Posouzeno z renderů `Geo/CompleteWorld/Previews` a z nových renderů spawnů (`Geo/RealLocations/Previews`).

| Nedostatek | Stav v tomto balíku | Co zbývá |
|---|---|---|
| Vzdálenější domy jsou hladké krabice bez oken a dveří | neřešeno | fasádní kit instancovat podle hran půdorysů RÚIAN mimo centrum |
| Jednobarevné omítky a střechy | PBR omítky, cihla, tašky, sokl na 3 domech náměstí | rozšířit na další domy, přidat masky zatékání |
| Prázdné veřejné prostranství | lampy, lavičky, koše, truhlíky, zahrádka, sloupky, stojan, vývěska | zeleň, značení, drobný odpad jako decal |
| Fasády bez detailů v parteru | markýzy, nástěnná svítidla, svody, klimatizace | skutečné výlohy (modul `shopfront` je připraven, neumístěn) |
| Ploché sklo | neřešeno | materiál skla s odrazem a parallax interiérem v Unreal |
| Ostré hrany a schody dlažby/trávníku | neřešeno | obrubníky a přechodové pásy |

## Integrace

1. Importovat `Assets/StranciceLife/Namesti/SM_*.glb` jako statické meshe (1 jednotka glTF = 1 m).
2. Instancovat podle `namesti.json` → `placements[].ue_cm` a `blender_yaw_deg` (UE yaw = −Blender yaw u osově shodného importu;
   po importu ověřit na jednom prvku podle `front_ue_yaw_deg`, tj. směru čela modelu).
3. Výměny materiálů jsou v `namesti.json` → `material_swaps`; původní `.blend` se nemění.

Rozmístění je herní návrh a neodpovídá ověřenému skutečnému mobiliáři. Import do Unreal Engine nebyl ověřen.
