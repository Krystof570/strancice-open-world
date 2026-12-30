# Strančice Online V0.8.5

Vydání opravuje přechody, průjezdný obrys soupravy a konkrétní překryvy geometrie v celé webové mapě 2 016 × 2 016 m. Vychází z V0.8.4 na commitu 4f0e24b a používá její WebGL 2, počasí, pět profilů a uložené pozice.

## Spuštění

1. Rozbal ZIP a otevři **Strancice_V085.html** v aktuálním prohlížeči s WebGL 2. Při prvním spuštění probíhá dekomprese geometrie a překlad shaderů. Zvol **Hrát / pokračovat**.
2. **W A S D** řídí pohyb, myš pohled. Klávesou **M** otevřeš mapu. **T** nastartuje auto na nejbližší volné silnici. **V** ovládá výtah.
3. Pro jízdu CityElefantem vyber **J** ve směru Mnichovice nebo **K** ve směru Světice. **E** nastupuje a vystupuje u otevřených dveří. **G** zkrátí čekání na odjezd.
4. Odlišné denní doby, počasí a grafické profily najdeš v menu pod **Esc**. High a Ultra lze použít s hardwarovou akcelerací.

Spravovaný prohlížeč může přímé otevírání místních souborů blokovat. Ze složky se souborem lze spustit `python -m http.server 8760 --bind 127.0.0.1` a otevřít `http://127.0.0.1:8760/Strancice_V085.html`. Připojení k internetu hra nevyžaduje.

## Kontrola změn

Otevři **Mapa_integrity_V085.html** z úplného balíčku. Filtr *opraveno* ukáže potvrzené změny. Položka *k ověření* zahrnuje automatickou výstrahu nebo místo, pro které schází důkaz. Ve srovnávači jsou označeny oba skutečné snímky v odpovídajících kamerách. Vybraná poloha na mapě zobrazí počty vzorků i dostupné obrazové pohledy.

- [Zkoušky a hodnocení](testy.md)
- [Sektory kontroly](sektory.csv)
- [Nálezy a stav](nalez-a-stav.csv)
- [Validator a sestavení](../../Tools/Blender/Playable/v085/README.md)

Půdorysy, trasy a výškový základ vycházejí z podkladů © ČÚZK a Zeměměřický úřad a © přispěvatelé OpenStreetMap. Dřívější externí fotografie jsou evidované v původním auditu. Poskytnutý balík V0.8 obsahoval katalog LOKALITY.md a herní záběry. Soukromý archiv fotografií a videí přesahuje 32 MiB a přenos selhal. Externí přístup ke Street View z prostředí nebyl dostupný. Vydání obsahuje původní geodata a nově pořízené herní snímky. Podrobnější porovnání původu vrstev je v Geo/Processed/geodata_manifest.json a docs/v081-audit/README.md.
