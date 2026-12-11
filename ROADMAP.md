# Roadmapa

| Etapa | Priorita a závislost | Podmínka dokončení |
|---|---|---|
| V0.0 Technická příprava | Git, UE 5.7, GIS kontrakt | Verze, pravidla, přístup, dokumentace a nástroje doložené |
| V0.1 Skutečná mapa | DMR / RÚIAN / OSM / ortofoto | Projde GIS QA a kontrola os, výšky, přiložení budov a jedné části ulic v UE |
| V0.2 Detailní zóna | V0.1 + výzkum fasád | Centrum 500 × 500 m rozpoznatelné v pohledu z ulice. Nádraží, náměstí, úřad, sokolovna, škola, Revoluční a Sokolská mají referenčně ověřené prvky a pojmenované verze modelů |
| V0.3 Hratelný průchod | Zdrojová implementace připravená k ověření. Geografická kontrola v UE, kolize a spline. | Pěší průchod a jízda autem ve stejném okruhu, kamera a kolize ověřeny ve Windows buildu |
| V0.4 Vizuální kvalita | V0.3 + PBR, osvětlení, zvuk, streaming | Materiály se správným měřítkem, přirozené světlo, navazující HLOD, profilovaný výkon na referenčním PC |
| V0.5 Živý svět | Správná topologie a navigace | Chodci, doprava, železniční provoz, počasí a den/noc fungují ve stabilní simulaci |
| V0.6 Hraní | V0.5 | Sandbox, originální mise, ekonomika, vozidla, garáže, závody a MTB aktivity po samostatných milnících |
| V0.7 Rozšíření | Plynulé streamování a opakovatelný import | Další ulice, druhá strana železnice a okolní příroda v měřítku 1:1 |
| V1.0 Multiplayer | Ověřený singleplayer a síťový prototyp | Relace s kamarády, synchronizace hráčů a vozidel, stabilní Windows distribuce |

Nejdřív ověř geografické zarovnání centra v UE a sjízdnost vybraného průjezdu přes Revoluční, Sokolskou a okolí náměstí. Pokračuj přechodem k nádraží, nastoupením a bezpečným vystoupením. Aktuální kontrolní postup je v [předání](HANDOFF.md).

Po ověření V0.3 navážou doložené fasády, správné nivelety mostovek a podchodů, zelené plochy a výkonnostní měření. World Partition, HLOD a PCG mají samostatnou kontrolu chování při rozšiřování území. Referenční hardware a rozpočet kvality vyber podle skutečně naměřeného výkonu.