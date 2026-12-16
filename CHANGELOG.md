# Změny

## 2026-12-16 · V0.8 Etapa 1 · Policejní systém a opravy (`antigravity/v08-gameplay`)

- Přidán přenositelný C++17 policejní systém (`Private/Life/PoliceSystem.h/.cpp`): viditelnost podle mlhy, deště, denní doby a světel, hlídky, civilní svědci, detekce rychlosti/jízdy bez oprávnění/nebezpečné jízdy/nehod, zastavení a kontrola, eskalace k pronásledování a únik mimo dohled.
- Napojení na `AStranciceLifeDirector`, `AStranciceVehiclePawn` (hlášení kolizí a stav světel/vozu), `AStranciceLivingWorld` (blízcí chodci jako svědci), `UStranciceLifeSave` (body a pokuty při zachování `Version = 1`) a `AStranciceHUD` (indikace hlídky na minimapě při aktivním zásahu).
- Opraveno zohlednění příznaku `grounded` při řízení a obnova po přespání, přidány policejní události do `Data/LifeSim/consequences.json` a `npc_reactions.json`, a opraven null check v `Tools/Unreal/Test-WindowsReadiness.ps1`.
- Přidány testy `police_system_test.cpp`, `StrancicePoliceTests.cpp`, `test_police_data.py` a policejní scénáře v `test_scenarios.json`. Podrobnosti v [ANTIGRAVITY_PROGRESS.md](ANTIGRAVITY_PROGRESS.md) a [ANTIGRAVITY_HANDOFF.md](ANTIGRAVITY_HANDOFF.md).

## 2026-12-14 · V0.7.5 · První úsek podrobné mapy

- Převzato 20 dalších míst a 29 kotev. Původních 118 kotev má zachované souřadnice.
- V Blenderu upraven terén u osmi vodních ploch, mostek Pivovarské, okraje Revoluční, okolí školy, střechy, zeleň, ploty, potoky a šest hřišť.
- Přidána [evidence ulic](STREET_COVERAGE.md), [zdrojů](REFERENCE_AUDIT.md), [17 porovnání](Geo/DigitalTwin/Previews/README.md) a [sestavení scény](DIGITAL_TWIN_HANDOFF.md).
- Doplněny samostatné modely, dvě úrovně detailu porostu a volitelný náhled pro import celé mapy. Editor ani Win64 nebyly v této etapě spuštěny.

## 2026-12-13 · V0.6.1 · Zdrojová integrace Worku

- Připravena šestice řiditelných modelů se samostatnou konfigurací kol a kolize, výběrem u zaparkovaného auta a uložením poškození pro každý model. Dopravní simulace používá jejich statické varianty.
- Přidáno jedenáct postav, devět animačních klipů, šest fasád na existujících kotvách RÚIAN, deset stavebních modulů a 27 zvuků. Zachovány původní scénáře a lehký grafický profil.
- Připojena dvě kola a samostatné prohlídky stojícího autobusu Pomezí a třívozové Vltavy. Provoz na tratích a linkách čeká na ověřené podklady.
- Sestavovací postup kontroluje správnou osu koster, všechny morphy, LOD a délku klipů ve stagingu. Testy mimo Unreal prošly. [Výsledky](TEST_REPORT.md)

## 2026-12-13 · V0.6 · Zdrojová integrace života

- Převzata dodávka `claude/real-strancice` s 67 místy, 118 kotvami, pěti startovními body, 33 moduly, sedmi interiéry, výbavou náměstí a 12 morphy karoserie.
- Plná mapa má nové scénáře, načítání interiérů na vyžádání, školní den, nákup v BALA, reakce rodičů, společný herní čas a pokračování uložené hry. Telefon zobrazuje stav hraného scénáře včetně orientace k cíli, kontaktů, rozvrhu, směny, peněz, nákupu a vozidla.
- Zdrojově připojeny denní světlo, mlha, pouliční lampy, svědecká herní kontrola a opravy Lípy podle stavu dílů. Původní síť chodců, automobilový okruh a Ultra Low zůstávají dostupné.
- Prošlo 15 referenčních scénářů, přenositelné C++ testy a kontrola GIS a Blender stagingu. UE kompilace, praktický průchod a EXE čekají na Windows ověření. [Výsledky](TEST_REPORT.md)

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

## 2026-12-13 — V0.5 pilot chodců a dopravy

- Přidán přenositelný simulační model pěších tras a automobilového okruhu, zdrojový import do hry a diagnostika.
- Přidána reprodukovatelná GIS data a kontroly navigace, parkování, překážek a deterministického přehrání.
- Kompilace v UE a praktická hratelnost čekají na Windows.
