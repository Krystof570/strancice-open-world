# Geografické zdroje

Výřez sestavený 11. prosince 2026. Úplná URL každého exportu, SHA-256 zdrojových bajtů a horizontální i vertikální referenci drží [geodata_manifest.json](Geo/Processed/geodata_manifest.json). Geometrie jsou zpracované v EPSG:25833 s pořadím východ, sever. DMR a DMP ImageServer uvádějí Bpv (EPSG:8357). Transformace těchto dvou rastrů mění vodorovný CRS. Výšky zůstávají Bpv.

| Zdroj | Použití | Licence a limity |
|---|---|---|
| DMR 5G | Skutečný terén, hlavní rastrový export služby po 2 m. ZABAGED® výškopis | © Zeměměřický úřad, CC BY 4.0. Úplná střední chyba podkladového produktu 0,18 m v odkrytém a 0,30 m v zalesněném terénu. Převzorkování detailu na 0,992 m zvyšuje hustotu vrcholů. [Metadata](https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-AGS-DMR5G) · [export](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer) |
| DMP 1G | Hrubý odhad výšek plášťů rozdílem DMP–DMR. Na dvou orientačních stavbách odhad členění střechy | © Zeměměřický úřad, CC BY 4.0. Služba nativně 2 m, detail exportovaný po 0,50 m interpolací. Snímání povrchu vychází z let 2009–2013, pozdější přestavby a stromy zkreslují hodnoty. Podkladový produkt uvádí 0,40 m u přesně vymezených objektů a 0,70 m u nejasně vymezených. Služba může po roce 2026 zmizet, při obnovení dat ověř DMP OK. [Metadata](https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-DMP1G-V) · [export](https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp1g/ImageServer) |
| RÚIAN VFR | Oficiální půdorysy, dostupná podlaží, vybrané kódy využití, hranice obce a definiční čáry ulic | © ČÚZK, CC BY 4.0. Různá úplnost podlaží a půdorysů. Zdroj je pro obec 538809, okolní obce pokrývá doplňkově OSM. K dispozici jsou dvě samostatné vrstvy budov. [VFR](https://cuzk.gov.cz/vfr) · [stav 30. 11. 2026](https://vdp.cuzk.gov.cz/vymenny_format/soucasna/20261130_OB_538809_UKSH.xml.zip) |
| Ortofoto ČR | Referenční ortofoto 500 × 500 m, export 2 000 × 2 000 px | © Zeměměřický úřad, CC BY 4.0. Produkt má původní prostorové rozlišení 0,125 m. Tento export má 0,25 m/px. Přesný den snímku převzatý výřez neuvádí. Použito pro vizuální kontrolu mapy a střech, bez detailů fasád. [Metadata](https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R) · [služba](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer) |
| OpenStreetMap | Ulice, pěší trasy, dráha a nástupiště, voda, krajinný pokryv, doplňkové budovy, omezené veřejné body | © OpenStreetMap contributors, ODbL 1.0. Úplnost závisí na značení. Chodník může být jen atribut silnice, šířky a mostní nivelety jsou neúplné. [Licence](https://www.openstreetmap.org/copyright) · [API v0.6](https://wiki.openstreetmap.org/wiki/API_v0.6) |
| DMR 4G a polohopis ZABAGED | Záloha a možná kontrola v další etapě | Aktuální výstup nevyžadoval DMR 4G. Samostatnou vektorovou sadu ZABAGED použij případně k nezávislému srovnání. [Geoportál](https://geoportal.cuzk.gov.cz/) |

## Získaná a chybějící data

- Zpracovaná OSM vrstva obsahuje dostupné atributy jednotlivých tras, mimo jiné surface, width, lanes, oneway, tunnel, bridge, layer a sidewalk.
- Výstup neobsahuje adresní ani vlastnickou vrstvu, OSM uživatelské údaje a kontaktní údaje. Budovy nesou zdrojové ID pro QA.
- Další měření jsou potřeba pro obrysy současných střech po přestavbách, fasády, výšky podchodů a nástupišť, obruby a šířky důležitých ulic, stromy, mobiliář a spolehlivou výšku mostovek.
- Pro model nádražní budovy, obecní úřad, sokolovnu a školu použij ověřené snímky z veřejně přístupného prostoru s doloženým oprávněním. Ortofoto pomůže s orientací střech a půdorysem.
