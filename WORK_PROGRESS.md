# Průběh V0.4.3

Pracovní větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

## Obnovení

- Před zahájením byly obě větve na stejném commitu `61c8efa41b71b51aaabfcf6859bb280c9604de58` (V0.4.2).
- Z předchozí konverzace se podařilo dohledat popis rozpracované scény, výškového auditu a zvuku. Ve větvi, v dostupných pracovních souborech, uložených přílohách ani v GitHub Actions se odpovídající výstupy nenašly. Používáme tedy existující assety a podklady V0.4.2.
- Ve větvi je původní 500 m Blender export se stavebními plášti, samostatné scény fasád a V0.4.2, DMR a AOI pro oba výřezy, GeoPackage RÚIAN a OSM. Souřadnice zůstávají EPSG:25833 s výškou Bpv, viz [HANDOFF.md](HANDOFF.md).
- Blender 4.3.2 je dostupný. UE 5.9.0 a Windows build čekají na ověření v cílovém prostředí.

## Pokračování

Poslední základ scény: `61c8efa`. Aktuální kontrolní bod je commit obsahující tento soubor.

Přesný další krok: načíst terén a geografické vrstvy v Blenderu, spojit existující detailní fasády se zástavbou bez duplicit RÚIAN, připojit silnice, chodníky, náměstí a nádražní vrstvy v metrických kotvách a vyexportovat ověřenou scénu. V dalším milníku přidat audit a kamery, poté rig a smyčky vozu.
