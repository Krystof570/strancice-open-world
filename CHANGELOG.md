# Změny

## Hráč a vozidla

Přibylo vozidlo s fyzikou v pevném kroku, nová geometrie autobusů a vozů, řízené dveře, použitelná kabina s přístroji, postupný přechod po schodech a artikulované postavy. Samostatně lze nastavit zorné pole i pohupování. [Předání](docs/experience/README.md)

## Život v obci · hratelnost

Do hry přibyly vstupy do vybavených místností, odebírání zboží a účtenka, tři zakázky, sytost a rychlé volby, automatické uložení, světla vozu a procedurální prostorový zvuk. [Podrobnosti](docs/gameplay/README.md)

## V0.9.4 · performance a stabilita

Snížen počet odesílaných trojúhelníků při průjezdu a ve stínových průchodech. S9 kreslí karoserii a skla odděleně. Přidány rozlišení, limit FPS, dohled, stíny, odrazy, fullscreen a validace uloženého stavu před obnovou. [Technický přehled](docs/performance/README.md)

## V0.9.4 · webová hra

Volby 78 a 79 zpřístupňují prodej u kiosku a na Revoluční. E otevírá prodej, P batoh. Offline technická mapa má 441 sektorů a původních 31 hlášení. [Podklady a omezení](docs/v094/README.md)

## V0.9.3 · webová hra

Přibylo 7 413,33 m² v polygonální síti, 57 stromů, tři uliční trasy, dvě místní autobusové služby, parkování u obchodu, pohyb cestujících, interiér a řízení výšky sběrače S9. [Podklady a omezení](docs/v093/README.md)

## V0.9.2 · webová hra

29 vlastních půdorysných řešení, šest vjezdů, pět pěších tras v mapě a na radaru, dílčí index povrchů a čtyři nová stanoviště. [Podklady a omezení](docs/v092/README.md)

## V0.9.1 · webová hra

Samostatné materiálové pozice budov a povrchů, společná výšková síť a odstranění nadbytečné vrstvy obou P+R. [Podklady a omezení](docs/v091/README.md)

## V0.8.6 · povrchy a chodníky

- Společné polygonální pokrytí vozovek, chodníků a prostranství. Viditelná plocha, vrstva značení a kolizní kontakt používají společnou výškovou síť.
- Odměřené obrysy u nádraží, na obou P+R, na náměstí a u ZŠ. Odlišené materiály asfaltu, betonu, dlažby a štěrku. Místní ostrůvky zachované podle viditelného obrysu.
- [Offline atlas, 39 dvojic záběrů a kontrola 441 sektorů](docs/v086/README.md).

## V0.8.5 · kontrola světa

Přestavěné zebry a nástupy, přemístěné překážky, upravený průjezdný obrys u nástupiště a východního mostu. Opravené překryvy a pořadí vrstvy skel CityElefantu. Součástí vydání je opakovatelný validator a offline atlas.

## V0.8.4 · grafika celé mapy

- Samostatný offline export nad společným základem 4d96015. Pět profilů od Ultra Low po Ultra, denní cyklus, ovládání počasí a vlhkosti v menu a v uložené pozici.
- Detailní povrchy, nové skupiny listů, lokální světla, denní obloha, odrazy, kontaktní zastínění a dvě měřítka stínů v horních profilech. Drobné úpravy tří fasád v centru. Původní polohy a kolizní data zůstávají zachované.
- Srovnávací galerie se stejnými kamerami, [katalog materiálů](docs/v084/materialy.md) a [oddělené prototypy](docs/v084/renderer.md).

## V0.8.3 · sjednocená větev

Sloučeny d67b812 a 1a80fa4. Jeden generátor webové hry kombinuje trať s instancovanými pražci, dopravní trasy a plynulé profily s geometrií nástupišť, obousměrným nástupem J/K, terénem pod mosty, opravou sloupků na náměstí a dvěma průčelími podle místních podkladů. Výchozí režim je Low. Předchozí zprávy popisují samostatné větve.
Přidáno vyřazování celých skupin geometrie podle polohy kamery a úspornější dynamický detail interiéru. Kontrola obsahuje 29 srovnávacích dvojic, 64 výřezů mapy a zkoušku průjezdu přes obě koleje.

## V0.8.3 · web

Průběžný svršek, provoz CityElefantu v obou směrech, nástup do dvou pater, dynamický přejezd, profily cest, podjezdy, odhadované oplocení a místní architektura. Přibylo měření F3 a porovnání 28 dvojic záběrů. [Výsledky, původ a omezení](docs/v083/README.md)

## V0.8.2 · web

- Samostatná mostovka Rudé armády nad tratí, opravené okraje K10 a K11, vyhlazení profilů, úpravy chodníků, odstranění kolizí s domy a ploty.
- Západní budova u stanice a čtyři další objemy podle OSM a ortofota. Nové střechy obchodu a náměstí, výsadba na návsi, úpravy přejezdu Hrdinů, vodorovná hladina Dolejšáku.
- Třívozová statická jednotka inspirovaná řadou 471 místo krátkého vozu. Výběr fasády pro dveře, nové detaily blízkých staveb, bran a veřejných ploch.
- Osm nových výchozích pohledů. [Výsledky, srovnání a omezení](docs/v082/README.md).

## Samostatná větev auditu V0.8

Přidán [atlas V0.8 a zadání pro modelování](docs/v081-audit/README.md) pro 76 evidovaných úseků a 16 dalších kontrol. Součástí jsou lokální přepínání ortofota a modelu, geometrické výpočty a samostatné vrstvy GIS. Herní kód beze změny.

## V0.8.1 · web

- Oddělené vozovky, vyrovnání terénu, chodníky, obruby a zvýšené polštáře. Klávesa T pro jízdu po místních komunikacích.
- Přidané detaily u nádraží, v parcích, u škol, v průmyslovém areálu, na návsi a na konkrétních domech. Dvacet dalších míst pro kontrolu vzhledu obce.
- Odstranění původního statického vozu z obou úrovní detailu. CityElefant 471, 071 a 971 s dvoupodlažním interiérem, řízenými dveřmi, sezením, přechody mezi vozy a syntetickými zvuky. Další tři předvolby kamery S9.
- Souvislá osa z původních geodat, pohyb šesti podvozků, pružné spojení průchodů a výstraha na přejezdu v Hrdinů. Nové automatické jízdní a vykreslovací testy.

## V0.8 · web · 29. 12. 2026

- Čtyři výtahy s přivoláním, automatickým nástupem a dveřmi. Úpravy lávky, nástupišť, trolejí, vybavení stanice a podloubí na náměstí.
- Mapový podklad 2 016 × 2 016 m, načítání okolí po 32 m, přesnější napojení asfaltu na svahy, chodníky, stromy, oplocení, doplňkové domy a vodní plochy.
- Nové místní prvky na Průmyslové, u školky, na Partyzánské, u výlohy, v parku a u přejezdu. Cíl lze nastavit kliknutím na celou mapu.
- Indexované vykreslování a vynechání částí scény mimo záběr. Oprava zastaralých atributů WebGL při přechodu mezi scénami. Výchozí profil Low používá nižší vnitřní rozlišení.
- [Podklady a omezení](Tools/Blender/Playable/v08/README.md). Změny jsou omezené na samostatnou webovou větev.

## Paralelní vývoj · webová procházka

- Mapa centra v pauze zobrazuje polohu, směr a volitelný cíl. Ukazatel v procházce měří vzdálenost vzdušnou čarou.
- Uložení v prohlížeči obnoví polohu, pohled, kvalitu a cíl. Neplatné pozice se odmítnou.
- WebGL po prvním snímku používá uložené odkazy na shaderové proměnné.

## 2026-12-18 · V0.7.5 · Centrum, nádraží a škola

- Přepracovaná tři průčelí náměstí s hodinami, výlohami, schodišti, zábradlím a zelení. Opravený vstup do nádraží ze Sokolské.
- Samostatná školní hala, přístavba a zachované západní křídlo. Žluté panely přesunuty podle nových pohledů z Pivovarské. Doplněna branka, cesta a úpravy u stání.
- Offline 3D prohlídka deseti míst a posuvné porovnání 14 dvojic. Přenosná scéna s přibalenými texturami.
- Úsporný režim prohlídky, překážky podle scény, nastavení pohledu ke školní brance a test průchodu.
- Šestnáct částí pro import ve dvou formátech. Oprava prázdného slotu materiálu po výřezu školy a zachování číselných přípon definovaných v manifestu.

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

## V0.8.4A · Samostatná architektura

Nová vrstva mění devět regionálních budov, detailem doplňuje nádraží, obecní dům, náměstí, školu a Sokolovnu. Upravuje příčný profil Březové, oplocení a plochy parkovišť. [Změny a omezení](docs/v084-architecture/README.md)

## V0.9 RC · Sjednocený svět

V0.9 RC slučuje architekturu a grafiku V0.8.4. Přidává tři stavby Ke Školce, výplně plotu, příjezdovou dlažbu a materiálové vlastnosti pro individuální modely. [Předání V0.9 RC](docs/v09/README.md)
