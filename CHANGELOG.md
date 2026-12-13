# Změny

## 2026-12-13 · V0.5.2 · poškození vozidel v LOD

- Všech šest civilních vozů má dvanáct deformací ve třech LOD. Zpětný import potvrzuje zachování neutrální geometrie a odezvy morphů při stejných vahách.

## 2026-12-13 · V0.5.1 · vizuální assety

- Přidáno jedenáct statických GLB a tři rigované GLB pro webové použití.
- Přidána knihovna deseti fasádních a zahradních modulů, šest georeferencovaných aproximací a dvě dvojice srovnávacích renderů.

## 2026-12-13 · V0.5 · civilní vozidla

- Přidáno šest editovatelných aut, FBX tří LOD, statické varianty pro provoz, kolizní obálky a morphy podle kontraktu poškození. [Modely](Assets/Source/LivingWorld/Vehicles)
- Dodána zvuková banka 27 původních WAV se sedmi smyčkami a reprodukčním skriptem.
- Přidáno jedenáct rigovaných obyvatel, tři LOD na postavu a devět klipů včetně pohybu, sezení a interakcí s vozem.
- Přidán autobus Pomezí, třívozová Vltava, pět doplňků a katalog zdrojů s výsledky zpětného importu.

## 2026-12-13 · V0.5 · pilot chodců a dopravy

- Přidán samostatný pilot na 495,33 m dlouhém okruhu a devíti chodníkových trasách, nezávislý Unreal plugin a přehratelný záznam. [Předání](LIVING_WORLD_HANDOFF.md)

## V0.4 · Zdrojová integrace

- Převzata dodávka `8857fcd` na `codex/visual-integration`.
- Nová vizuální mapa s filtračním pozadím, PBR, dvěma variantami stromů, referenčním mobiliářem, exteriérem Lípy 1.6 a devíti zvuky.
- Srovnávací mapa a původní kolize zůstávají dostupné. Import a sestavení v UE čekají na kompatibilní prostředí.
## 2026-12-12 · V0.4.3 · work/complete-world

- Jednotná editovatelná metrická scéna Strančic pro centrum 500 × 500 m a mapu 2 016 × 2 016 m.
- Opravy napojení terénu, vizuálního soklu a prosvítání terénu do povrchů. Modely V0.4.2 zůstávají k dispozici jako původní samostatné assety.
- Nový rigovaný prototyp hráče, osm samostatných motorových a jízdních smyček, tři statické FBX náměstí a cílový profil UE 5.9.0.
- Ověřená Blender sestava, transformace a exportní kontrola. Import, kompilace, hratelnost a výkon v UE čekají na test ve Windows.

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

## 2026-12-12 — V0.4.2 / příprava UE 5.9.0

- Spojeny historie vizuální integrace a dodávky V0.4.2, včetně původních zdrojů a licencí.
- Konfigurace cílí na UE 5.9.0 a Windows skript má samostatnou kompilaci obou cílů. Úspěšná migrace čeká na skutečnou kompilaci.
- Vizuální příprava načítá katalog nových materiálů, prostředí, domů, kolejových studií, Vltavy, vegetace, zvuků a kabiny s kamerou Lípy. Zachovává georeferenci a původní kolizní vrstvu.
- Geodata a Blender podklady prošly opakovaným ověřením v Linuxu. Stav editoru, hratelnosti a sestavení je v [testovací zprávě](TEST_REPORT.md).
