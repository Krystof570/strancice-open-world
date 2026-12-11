# Zpráva o testování

11. prosince 2026 · Linux · Python 3, GDAL 3.10.3, Blender 4.3.2.

| Kontrola | Výsledek |
|---|---|
| Skutečné stažení zdrojů | Výškové TIFF DMR 5G a DMP 1G, RÚIAN VFR ZIP z 30. 11., OSM XML, ortofoto JPG. Formáty, vstupní velikosti a SHA-256 v manifestu. |
| Široký terén | 1009 × 1009, 2 m krok, rozsah 381,077–470,481 m Bpv. Ověřená pozice krajních vzorků i EPSG:25833. |
| Terén centra | 505 × 505, krok 0,99206349 m, rozsah 407,633–450,220 m Bpv. Krok rastru vznikl interpolací zdroje po 2 m. |
| Kódování pro Unreal | 16bit grayscale PNG = little-endian R16 vzorek po vzorku. Největší numerická chyba převodu výšky 0,977 mm. Číslo odpovídá kvantizaci souboru. |
| GeoPackage | Dvě databáze prošly SQLite integrity check a kontrolou platné neprázdné geometrie. Tři zadané ulice v pojmenovaných vrstvách. Železnice a nádražní bod v detailu. |
| Půdorysy a silniční síť | 959 RÚIAN stavebních objektů v širším výřezu, z nich 195 zasahuje do detailu. OSM obsahuje 57 silničních, 52 pěších a 10 kolejových objektů zasahujících do detailu. V širší oblasti prošlo kontrolou 384 výškových profilů. |
| Registrace na ortofoto | Ortofoto 2 000 × 2 000, 0,25 m na pixel; souřadnice a orientace ověřeny. Vizuálně zkontrolovány souběh trati, průběh Revoluční a Sokolské a obrysy budov. |
| Výškové kontrolní body | Nádražní bod 409,622 m Bpv a náměstí 413,561 m Bpv v modelu centra. Široký a lokální rastr mají na těchto pozicích rozdíl menší než 1 m při výběru nejbližšího vzorku. |
| 3D export a import zpět | 19 FBX otevřeno v čistých Blender scénách. Měřené hranice zpětně importovaných skupin se vešly do tolerance 1 cm. GLB a Blender scéna mají 171 individuálních plášťů; všechny pláště uzavřené, s UV, střecha odpovídá ploše půdorysu v toleranci testu. |
| Textury | Načteno a ověřeno 6 JPEG 1 024² pro 2 materiály |
| Unreal Editor a Windows | Neověřené. V prostředí nebyla dostupná binárka editoru ani Windows toolchain. Neověřen import Landscape, FBX do UE, kolize, hratelnost a .exe. |

Automatickou kontrolu spouští Tools/GIS/verify.py a Tools/Blender/verify_exports.py.
