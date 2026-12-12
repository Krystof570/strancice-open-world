# Průběh V0.4.3

Větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

- V0.4.2 začíná na `61c8efa`. Kontrolní bod obnovy je `f22663b`. Z minulého běhu se obnovily poznámky. Původní výstupní scéna a WAV nebyly v dostupných souborech.
- `bb335a6` ukládá reprodukovatelný GIS plán s 959 identitami RÚIAN, 188 570 plochami komunikací a 5 573 instancemi vegetace. [GIS audit](Geo/CompleteWorld/geo_audit.json)
- `dfe609c` ukládá funkční prototyp kostry hráče a osm syntetických smyček Lípy. Blender znovu načetl FBX s 23 kostmi a 1 450 váženými vrcholy. U WAV prošel formát PCM mono 48 kHz/24 bit a kontrola skoku mezi krajními vzorky. [Hráč](Geo/CompleteWorld/Player/rig.json) · [Lípa](Geo/CompleteWorld/LipaAudio/audio.json)
- Tento commit ukládá profil projektu a build skriptu pro 5.9.0 a tři statické FBX z náměstí. V Blenderu prošla kontrola kotev, lokálních mezí a opětovného importu všech tří exportů. Další editorový import V0.4.2 existuje samostatně ve větvi `codex/v042-ue59`. Kompilace a import v UE čekají na Windows. [Umístění náměstí](Geo/CompleteWorld/SquareFBX/placement.json)

Přesný další krok je zveřejnit ověřený kompletní Blender soubor, skripty sestavení a rendery.
