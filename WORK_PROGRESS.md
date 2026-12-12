# Průběh V0.4.3

Větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

- V0.4.2 začíná na `61c8efa`. Kontrolní bod obnovy je `f22663b`. Z minulého běhu se obnovily poznámky. Původní výstupní scéna a WAV nebyly v dostupných souborech.
- `bb335a6` ukládá reprodukovatelný GIS plán s 959 identitami RÚIAN, 188 570 plochami komunikací před detailní korekcí Z a 5 573 instancemi vegetace. [GIS audit](Geo/CompleteWorld/geo_audit.json)
- `dfe609c` ukládá prototyp hráče s 23 kostmi a osm syntetických smyček Lípy. [Hráč](Geo/CompleteWorld/Player/rig.json) · [Lípa](Geo/CompleteWorld/LipaAudio/audio.json)
- `7269b00` ukládá profil cílového UE 5.9.0 a tři statické FBX náměstí. Umístění a meze souborů byly ověřené v Blenderu. Editorový import V0.4.2 existuje samostatně ve větvi `codex/v042-ue59`. [Umístění náměstí](Geo/CompleteWorld/SquareFBX/placement.json)
- `7f0e7c0` uložil první sjednocenou editovatelnou scénu 1:1 s nativní geometrií. Tento kontrolní bod přidává 362 kandidátů korun z ortofota ČÚZK a 63 skupin ukončení hran zpevněných ploch až k terénu. Hotová scéna má 5 985 instancí vegetace a 9 168 scénových objektů.
- Dvanáct binárních částí a SHA-256 manifest se složí do jednoho editovatelného .blend. Ověřeno 2 658 společných terénních vrcholů s rozdílem 0 m a 6 573 vzorků povrchů bez zjištěného pronikání vozovek do terénu. Dům RÚIAN 14545101 má doplněno 54 segmentů soklu. [Návod](Geo/CompleteWorld/README.md) · [Audit](Geo/CompleteWorld/reopen_audit.json)

Přesný další krok je uložit vykreslené snímky z finální kompozice a uzavřít vizuální předání. Engine, editorový import, hratelnost a Windows build čekají na ověření.
