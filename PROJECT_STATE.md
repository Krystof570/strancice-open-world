# Stav projektu

Aktualizace 11. prosince 2026.

| Etapa | Stav | Doklad |
|---|---|---|
| V0.0 Technická příprava | Připravená | Pracovní větev, Git ignorování a LFS pravidla, volba UE 5.7, návody a oddělení rolí |
| V0.1 Geografická mapa | Zpracovaný a ověřený datový základ, čeká kontrola v UE | DMR 5G pro 2 016 × 2 016 m, RÚIAN + OSM ve dvou GPKG, exporty 16bit, ortofoto a 384 terénních profilů |
| V0.2 Detailní zóna | První prostorové modely | 500 × 500 m, 171 exportovaných plášťů, 3 samostatně exportované veřejné stavby a 2 sady PBR textur |
| V0.3–V1.0 | Plánované | Podmínky v [roadmapě](ROADMAP.md) |

První detailní čtverec pokrývá náměstí, nádraží, Sokolskou a centrální část Revoluční. Nádraží je zatím referenční bod, kolejové osy a mapované plochy nástupišť. Další části Revoluční jsou v širším výřezu. Oficiální správní hranice je v RÚIAN vrstvě municipality. Herní čtverec je samostatný návrh.

OSM, RÚIAN, DMR a ortofoto byly pro kontrolu zobrazeny ve společném CRS. Veřejné podklady této etapy pokrývají reliéf, povrch a polohopis. Fasády, vstupy, kolize, výšky obrubníků, mostovky, přesná šířka běžných vozovek, železniční svršek, rozložení mobiliáře a většina detailů z ulice čekají na zpracování.

| Nástroj | Zjištěná dostupnost |
|---|---|
| GitHub | Privátní repo existuje, push právo ověřené vytvořením úvodního commitu a pracovní větve |
| Git, Git LFS | 2.56.1 a 3.6.1. Konfigurace LFS je verzovaná, autentizovaný Git CLI není v tomto prostředí přihlášený |
| GDAL, QGIS | 3.10.3, 3.40.6. Produkční pipeline používá GDAL a jeho Python vazby |
| Blender | 4.3.2 headless. Export i import ověřeny |
| ČÚZK, OSM, ambientCG | Stahování ověřeno na konkrétních datech |
| Context7, webové zdroje, pracovní postup kontroly | Použity pro dokumentaci formátů a ověření výstupů |
| Unreal Editor a Windows toolchain | V prostředí nebyl dostupný UnrealEditor ani UnrealEditor-Cmd. Ověření v UE a Windows sestavení čeká |
| Firecrawl, Figma, fal a Google Drive | Nepotřebné pro předaný výřez. Data pocházejí přímo z veřejných zdrojů |

Další úkol je ověřit v UE překryv jednoho Landscape s budovami a třemi kontrolními body. Potom pokračovat proveditelným okruhem pěšky a autem v detailním čtverci.
