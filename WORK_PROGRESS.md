# WORK_PROGRESS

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
