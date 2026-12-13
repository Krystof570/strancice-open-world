# Testovací zpráva (2026-12-13, Linux, bez Unreal Engine)

| Kontrola | Nástroj | Výsledek |
|---|---|---|
| Databáze míst: ID, JSON/GeoJSON, transformace, budovy, herní mapa, zdroje, časy, kotvy | `validate_locations.py` | 1542 kontrol, 0 chyb |
| HTML mapa: načtení, hledání, detail, šířky 1200 a 390 px | Playwright/Chromium (jednorázově) | bez chyb v konzoli |
| 33 modulů a 7 interiérů: nové načtení GLB, rozměry, vložené textury, překryvy nábytku, dosažitelnost interakcí | `Tools/Interiors/verify.py` | 0 chyb (první běh našel 2 vadné dispozice, opraveno) |
| Spawny: povrch a volný prostor proti vizuální scéně | `spawns.py` | 5 bodů; bezpečnost kolizí čeká na engine |
| Poškození: kostra, rozměry, kola, nulové výchozí váhy, posun morphů | `build_damage.py` | 0 chyb |
| Konfigurace: odkazy a 11 scénářů | `run_scenarios.py` | 0 chyb |

## Interiéry

| Interiér | Trojúhelníky | Interakce | Průchozí plocha m² | GLB |
|---|---|---|---|---|
| grocery | 10352 | 22 | 79.5 | 507 kB |
| classroom | 2960 | 30 | 32.2 | 385 kB |
| waiting_room | 1412 | 13 | 34.1 | 390 kB |
| student_home | 3248 | 24 | 38.9 | 596 kB |
| adult_flat | 2072 | 17 | 24.2 | 510 kB |
| workplace | 2280 | 14 | 28.0 | 399 kB |
| garage | 2996 | 10 | 62.0 | 402 kB |

Scénáře ověřuje referenční interpret v Pythonu; chování herního kódu tím ověřeno není.
Import do Blenderu je ověřen přes `bpy` (glTF importér), import do Unreal Engine ověřen není.
