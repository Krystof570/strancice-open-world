# Zdroje a přesnost Strančic V0.7.5

Kontrola provedena 14. 12. 2026. [Přehled ulic](STREET_COVERAGE.md) · [Vizuální prvky](Geo/DigitalTwin/features.json) · [Snímky modelu](Geo/DigitalTwin/Previews/README.md)

## Co je doložené

| Stupeň | Význam v tomto výřezu | Příklad |
|---|---|---|
| A | Geometrie převzatá z identifikovatelného úředního podkladu v uvedeném referenčním systému. Platí jen pro danou vlastnost. | Definiční čára ulice RÚIAN. Šířka jízdního pruhu z ní nevyplývá. |
| B | Doložený obrys nebo typ prvku doplněný odvozenou vlastností. | Obrys rybníka z OSM, hladina z terénu. Přibližná skupina barvy střechy podle ortofota. |
| C | Vizuální odhad, který ještě vyžaduje místní kontrolu. | Rozteče oken, výška a průběh plotu, výsadba, odstín povrchu hřiště, konkrétní koš. |

Evidence zahrnuje 184 prvků a skupin této úpravy, z nich 131 B a 53 C. Žádnému novému prvku jako celku nebyl přidělen stupeň A. Hodnocení se nevztahuje na každý starší objekt V0.7. Jednotlivé instance zeleně mají v [exportech](Assets/Source/DigitalTwin/exports.json) vlastní polohu a přesnost C. Souřadnice `point_es_m` jsou těžiště a `bounds_es_m` jsou meze v lokálních metrech. Zdrojové klíče níže doplňují datum a oprávnění k použití. Při dalším ověření měň také generátor evidence.

## Registr zdrojů

| Klíč | Podklad a datum | Použití a omezení |
|---|---|---|
| RU | [ČÚZK, RÚIAN 538809](https://vdp.cuzk.gov.cz/vymenny_format/soucasna/20261130_OB_538809_UKSH.xml.zip), stav 30. 11. 2026, CC BY 4.0 | Půdorysy budov a definiční čáry ulic. Neurčují skutečný vchod ani materiály. |
| DMR | [DMR 5G](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer), výřez 11. 12. 2026, © Zeměměřický úřad, CC BY 4.0 | Terén a výškové profily Bpv. Vrstva po 2 m. Hustší síť u břehu nezvyšuje přesnost podkladů. Výška mostovky je odhad. |
| DMP | [DMP 1G](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp1g/ImageServer), výřez 11. 12. 2026, © Zeměměřický úřad, CC BY 4.0 | Starší odhad výšek v podkladové scéně. Snímání povrchu z let 2009–2013 může obsahovat stromy i překonané stavební stavy. |
| ORT | [Ortofoto ČR](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer), export 11. 12. 2026, © Zeměměřický úřad, CC BY 4.0 | Výřez 500 × 500 m, 0,25 m na pixel. Vzorky uvnitř půdorysů pro 116 střech a kandidáti zeleně podle kontrastu. Přesné datum pořízení snímku chybí. |
| OSM | [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), data zpracována 11. 12. 2026, ODbL 1.0 | Osy silnic, pěší vazby, vodní plochy a toky, sportoviště. U chybějících parametrů se používají odhady. Původní vrstvy OSM a ČÚZK zůstávají oddělené. |
| HR | [Rekonstrukce sportoviště 2025](https://www.vhodne-uverejneni.cz/zakazka/strancice-rekonstrukce-sportoviste-2025-1), nahlédnuto 14. 12. 2026 | Záměr obnovy sportoviště u Hrdinů, blízko plochy OSM 156615895. Referenční odkaz bez kopírování podkladů. Dokončení ani výsledný odstín povrchu tím nejsou potvrzeny. |
| SV-P, SV-S, SV-R | Google Maps, Street View, v zobrazených místech srpen 2025, kontrola 14. 12. 2026 | Ruční vizuální kontrola z veřejné komunikace. Odkazy vedou k nejbližšímu dostupnému panoramatu, které se může časem změnit. Snímky ani textury nejsou součástí výstupu. Metrická data vycházejí z GIS. |

[Zdrojové URL a kontrolní součty](Geo/Processed/geodata_manifest.json) · [Záznam vstupů prostředí](Geo/Environment/sources.json) · [Podrobnosti a atribuce](DATA_SOURCES.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Tři vizuální kontroly na dvou ulicích

| Bod | Co je vidět | Co zůstává k ověření |
|---|---|---|
| [SV-P · Pivovarská, rybník](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.9468347,14.6769711&heading=340) | Tráva, skupiny pobřežních rostlin, odrazy, kámen a dřevo na protějším břehu, světlá dlažba od vody. | Výška vody v různých obdobích, profil břehu, mostek OSM 706995355 a přesné umístění oplocení. |
| [SV-S · Pivovarská u školy](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.9471967,14.6759779&heading=221) | Světlá fasáda s okrovou výplní a tmavými rámy, pletivo, upravený svah, značené stání. | Počet a velikost oken, členění vstupu, rozteče parkovacích míst. |
| [SV-R · Revoluční](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.9483444,14.6768843&heading=306) | Úsek OSM 122861819. Zídka a dřevo vlevo, pletivo a živý plot vpravo, chodníky, vodicí čáry při okrajích. V tomto záběru není přerušovaná středová čára. | Dopravní značky, jednotlivé vjezdy, konce čar a pokračování za zatáčkou. |

U náměstí se otevřel starší interiér obchodu z roku 2017, takže se do ověření exteriéru nepočítá. Předchozí kontrola u nádraží se v tomto průchodu nezapočítává znovu. Nezávislou 3D fotogrammetrickou mapu se nepodařilo ověřit. Letecká kamera v galerii ukazuje model v Blenderu.

## Další ověření

Začít oběma konci Pivovarské a pokračováním Revoluční. Ověřit napojení u školy, nádraží a náměstí po obou stranách ulic. U každé zbývající části uložit bod pohledu, datum, dostupný zdroj a rozpory s geometrií. Kontrolovat stejnou kamerou před úpravou i po ní. Na vyšší stupeň převádět jen konkrétní doloženou vlastnost. Pro další fasády používat oprávněné snímky z veřejného prostoru bez osobních údajů.
