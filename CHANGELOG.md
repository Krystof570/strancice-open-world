# Změny

## V0.4 · Zdrojová integrace

- Převzata dodávka `8857fcd` na `codex/visual-integration`.
- Nová vizuální mapa s filtračním pozadím, PBR, dvěma variantami stromů, referenčním mobiliářem, exteriérem Lípy 1.6 a devíti zvuky.
- Srovnávací mapa a původní kolize zůstávají dostupné. Import a sestavení v UE čekají na kompatibilní prostředí.

## 2026-12-11 · Zdrojová iterace V0.3

- Přidán C++ projekt pro Unreal Engine 5.7 a cíle hry a editoru.
- Přidán editorový příkaz pro vytvoření a kontrolu detailního a širokého Landscape v oddělených mapách.
- Rozšířen import FBX o přidělení materiálů, kolizí a kontrolu opakovatelnosti. Přidána reprodukovatelná příprava silničních povrchů a minimapy.
- Přidána zdrojová implementace pohybu, kamer, interakcí, vozidla, českého rozhraní a nastavení.
- Přidán skript přípravy a sestavení Win64 Development, sestavovací postup a zadání pro Work.
- Znovu prošly GIS a Blender testy vstupních dat. Kompilace UE, import, grafická kontrola, hratelnost a Windows distribuce čekají na ověření. [Testovací zpráva](TEST_REPORT.md)

## 2026-12-11 · Geografický základ

- Připravená struktura pro Unreal, zdrojová data, výstupy GIS, 3D assety, reprodukci a QA.
- Zpracovaný terén DMR 5G o rozměru 2 016 × 2 016 m a detail 500 × 500 m. Produkce 32bit GeoTIFF a 16bit PNG/R16 ve sjednoceném systému.
- Přidané RÚIAN a OSM mapové vrstvy, ortofoto detailu, husté terénní profily a kontrolní mapa.
- Vytvořeno 171 plášťů budov podle RÚIAN. Ověřený export 19 skupin FBX, Blender a GLB. Přiloženy dvě sady PBR textur.
- Přidán editorový skript pro přípravu importu budov a kontrolu os. Ověření Unreal Editoru a sestavení pro Windows čeká.

## 2026-12-11 · work/visual-quality

- Modely sedmi exteriérů na přesných půdorysech RÚIAN. Oddělené viditelné části nádraží a vstup sokolovny.
- Česká okna, dveře, parapet, svod, komín, dřevěná fasáda a šest kusů veřejného mobiliáře.
- Dvě listnaté modelové varianty s LOD, tráva a mapa kandidátních kmenů.
- Tři PBR sady 2K, listový atlas s alfou a lak vozu. Originální Lípa 1.6 se skinnovaným FBX a kompatibilními předepsanými rozměry kol.
- Zvukový podkres a kroky z licencovaných terénních nahrávek. Editorové předání, reference, metodika exportu a kontrola v Blenderu.
