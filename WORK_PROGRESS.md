# Průběh V0.4.3

Větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

- V0.4.2 začíná na `61c8efa`. Kontrolní bod obnovy je `f22663b`. Z předchozí konverzace se obnovily poznámky. Nepodařilo se obnovit původní scénu ani WAV z nedokončeného běhu.
- Tento commit ukládá reprodukovatelnou přípravu GIS pro jeden svět. Ověřený výstup přípravy má 959 identit RÚIAN, 188 570 ploch ve vrstvách komunikací a 5 573 instancí vegetace. Počet a přesné vrstvy jsou v [GIS auditu](Geo/CompleteWorld/geo_audit.json).
- Blender 4.3.2 je k dispozici. UE 5.9.0 a Windows build čekají na ověření. Existující integrační větev `codex/v042-ue59` má vlastní import V0.4.2 a profil 5.9.0.

Přesný další krok je spustit sestavení scény, otevřít výsledný .blend v nové instanci Blenderu, ověřit vazbu terénu, fasád, kolejí a materiálů a uložit vizuální výstupy.
