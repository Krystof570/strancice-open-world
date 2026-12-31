# Strančice Online V0.8.6

Vydání přepracovává geometrii chodníků, parkovišť a dalších zpevněných ploch v celé mapě 2 016 × 2 016 m. Největší změny jsou u nádraží, na obou P+R, na náměstí Emila Kolbena a u základní školy. Sestavení vychází z V0.8.5 na commitu `3c64bb3`.

## Spuštění a kontrola

- Rozbal ZIP a otevři **Strancice_V086.html** v aktuálním prohlížeči s WebGL 2. Zvol **Hrát / pokračovat**. Při prvním načtení se rozbaluje geometrie a překládají shadery. Hra funguje bez internetu.
- **W A S D** řídí pohyb. **T** umožní nastoupit do auta na blízké silnici, **C** přepne kameru, **mezerník** brzdí. **M** zobrazí mapu. **V** volá výtah. **J / K** vybírá směr vlaku, **E** ovládá nastupování u otevřených dveří, **G** zkracuje čekání při stání.
- Otevři **Mapa_povrchu_V086.html** pro ortofoto, hranice, obnovované oblasti, všech 441 sektorů a srovnávač záběrů. Zdroj a jistotu obrysu zobrazíš kliknutím na plochu. Vrstvu zbývajících nálezů lze zapnout zvlášť. Snímky před úpravou i po ní jsou v ZIPu také jako samostatné JPEGy.
- Pokud prohlížeč omezuje místní soubory, spusť ve složce s HTML `python -m http.server 8760 --bind 127.0.0.1` a otevři `http://127.0.0.1:8760/Strancice_V086.html`.

## Platnost podkladů

Použitý 500m výřez ortofota má krok 0,25 m na pixel. Hrany pod vegetací, přesné výšky místních obrub a složení povrchů vyžadují doplňující podklady. Pokrytí ortofota je ve hře viditelné v atlasu. Mimo výřez vychází změny z dostupných GIS atributů, výškového modelu a průběhu zděděných tras. Většina skutečných šířek cest tam nebyla ověřena.

Dřívější audit poskytl lokalizaci a katalog snímků. V přeneseném archivu V0.8 byly herní záběry a textové popisy. Archiv soukromých fotografií a videí přesáhl limit přenosu 32 MiB. Street View nebylo z prostředí dostupné. Fotografie ze soukromé sbírky ani panoramata Google nejsou v balíčku.

Ortofoto, terén a RÚIAN © ČÚZK a Zeměměřický úřad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Výřez, měření, transformace a komprese. OSM © [přispěvatelé OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Zpracování v manifestu není datem pořízení snímku. Herní záběry vznikly pro toto vydání.

## Dokumentace

- [Technický postup a sestavení](../../Tools/Blender/Playable/v086/README.md)
- [Výsledky, vizuální posouzení a hodnocení](testy.md)
- [Zbývající problémy a potřebné reference](reference.md)
- [Výsledky po sektorech](testy/sektory.csv)
- [Revize 31 upozornění z V0.8.5](testy/kontrola-31.csv)
