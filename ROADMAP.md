# Roadmapa

| Etapa | Priorita a závislost | Podmínka dokončení |
|---|---|---|
| V0.0 Technická příprava | Git, UE 5.7, GIS kontrakt | Verze, pravidla, přístup, dokumentace a nástroje doložené |
| V0.1 Skutečná mapa | DMR / RÚIAN / OSM / ortofoto | Projde GIS QA a kontrola os, výšky, přiložení budov a jedné části ulic v UE |
| V0.2 Detailní zóna | V0.1 + výzkum fasád | Centrum 500 × 500 m rozpoznatelné v pohledu z ulice. Nádraží, náměstí, úřad, sokolovna, škola, Revoluční a Sokolská mají referenčně ověřené prvky a pojmenované verze modelů |
| V0.3 Hratelný průchod | V0.2 + kolize a spline | Pěší průchod a jízda autem ve stejném okruhu, kamera a kolize ověřeny ve Windows buildu |
| V0.4 Vizuální kvalita | V0.3 + PBR, osvětlení, zvuk, streaming | Materiály se správným měřítkem, přirozené světlo, navazující HLOD, profilovaný výkon na referenčním PC |
| V0.5 Živý svět | Správná topologie a navigace | Chodci, doprava, železniční provoz, počasí a den/noc fungují ve stabilní simulaci |
| V0.6 Hraní | V0.5 | Sandbox, originální mise, ekonomika, vozidla, garáže, závody a MTB aktivity po samostatných milnících |
| V0.7 Rozšíření | Plynulé streamování a opakovatelný import | Další ulice, druhá strana železnice a okolní příroda v měřítku 1:1 |
| V1.0 Multiplayer | Ověřený singleplayer a síťový prototyp | Relace s kamarády, synchronizace hráčů a vozidel, stabilní Windows distribuce |

V nejbližší iteraci ověř měřítko na krátkém úseku Revoluční a přechod k nádraží. Mosty, podchody a platformy mají samostatnou geometrii, aby šla později vyměnit bez změny výškopisu. Při dalším rozšiřování si zvol testovací hardware a měřitelný rozpočet až podle naměřeného výkonu.
