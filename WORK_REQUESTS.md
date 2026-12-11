# Zadání pro ChatGPT Work

## Následující dodávka po integraci V0.4

1. **Prahy a napojení základů.** Z veřejného prostoru zdokumentuj výšky prahů a spodní hrany fasád sokolovny, nádraží a jižního bloku náměstí. Ulož body v EPSG:25833 s výškou Bpv, datem, zdrojem a odhadem nejistoty. Ke každému bodu přidej fotografii či přípustný odkaz a odpovídající RÚIAN ID. Cílem je odlišit pracovní pivot od skutečné pochozí plochy.
2. **Samostatné kolizní díly.** Po geometrické kontrole připrav pro ověřené schody, přístřešky, arkády a průchody jednotlivé zjednodušené meshe. Zachovej pivot příslušného exteriéru a přidej seznam průchodů, minimální světlou šířku, výšku stupňů a odpovídající referenci. Stávající hrubé obálky zůstávají kontrolní.
3. **Přístup k nádraží a mobiliář.** Ověř v EPSG:25833 polohu paty stožáru v Sokolské, lavičky a květináče na náměstí a stromu u pěší trasy. U každé položky zaznamenej natočení, vztah k obrubě a nejmenší volnou šířku chodníku. Přidej současné veřejné snímky uliční i nástupištní strany.
4. **Nasazení kvalitní postavy.** Dodej původní či redistribuovatelný humanoidní skeletální FBX v měřítku 1:1, PBR kanály a klipy pro klid, chůzi, běh, sprint, skok a nástup. Přilož rozměry kolizní kapsle, kontrakt názvů kostí a původ všech částí.
5. **Vegetace a lokální zvuk.** Doplň ověřené body kmenů a druhy tam, kde to lze doložit. Připrav další úsporný LOD vzdálených korun a původní nebo výslovně licencovanou místní celodenní zvukovou smyčku. Pořiď samostatné mono kroky pro dlažbu a trávu, se seznamem kanálů, formátu a místa pořízení.
6. **Fyzikální podklady Lípy.** Připrav jednoduché kolizní díly karoserie s popsanými rozměry a porovnáním vůči stávajícímu Physics Assetu. Dolož čtyři dosedy, volné podběhy při řízení a rozsah propružení. Kabina a kamera z interiéru mají vlastní podmínky převzetí.

## Původní zadání a formáty předání

Pořadí odpovídá přínosu pro detailní zónu 500 × 500 m. Používej stávající výškopis DMR, půdorysy RÚIAN, vrstvy OSM a ortofoto. Geografický a výškový kontrakt je v [předání](HANDOFF.md).

Ke každému přírůstku přidej záznam s autorem, zdrojovou URL či identifikátorem, datem pořízení, verzí, licencí, požadovanou atribucí, změnami a jistotou jednotlivých prvků. Odděl ověřený rozměr, odvozenou hodnotu a pracovní odhad. U fotek uveď stanoviště na veřejně přístupném místě, přibližný směr a použitou metriku. Do repozitáře ukládej jen snímky s právem další distribuce. Veřejně dostupné snímky s jinými podmínkami eviduj odkazem a poznámkou o použití. Při pořízení vlastních snímků zachovej soukromí osob, registračních značek a interiérů.

### 1. Fasády charakteristických budov centra

- **Chybějící podklad a priorita.** Pro pohled z ulice jsou nejdůležitější sokolovna, obecní úřad s poštou a knihovnou, škola a fasády na prvním úseku kolem náměstí. Začni veřejně viditelnými průčelími. Zpracuj okna, rámy, dveře, parapety, sokly, krytinu, okapy, svody a komíny podle doložených podkladů.
- **Formát a měřítko.** Jeden editovatelný `.blend` na budovu, samostatný FBX a PBR textury PNG/TGA, strojový JSON s ID objektu, lokálním pivotem a ukotvením v UE cm. Geometrie 1:1, metr v Blenderu, X východ, Y sever, Z nahoru. Půdorysy vyvaž podle existujících obrysů RÚIAN 14544661, 14548020 a 14545942. Výšku a rozměry otvorů dolož v metrech.
- **Kvalita a reference.** Fotografie průčelí a veřejně viditelných stran, ortofoto pro střechy, současný plášť jako metrický základ. Připrav UV v reálném měřítku a sdílej běžné materiály. U architektonicky významných detailů dolož zdroj a nejistotu.
- **Umístění a licence.** `Assets/Source/Landmarks/<id>/`, metadata a odkazy `Geo/References/Facade/<id>/`. Vlastní či výslovně licencovaná geometrie a podklady. Zachovej atribuci RÚIAN a ortofota.
- **Převzetí.** Ověřit půdorys proti existující kontrolní mapě, porovnat pohledy proti referencím, zkontrolovat význam pivotu, přenos jednotek, UV, normály a samostatnost kolizních prvků. Evidovat toleranci podle přesnosti konkrétního vstupu.

### 2. Nádražní budova

- **Chybějící podklad a priorita.** Věrný model veřejného exteriéru nádraží Strančice včetně rozdílu mezi stranou od ulice a od nástupiště. Jde o první orientační bod po příchodu k nádraží.
- **Formát a měřítko.** Editovatelný `.blend`, FBX po budovách a volně stojících prvcích, PBR PNG/TGA, JSON s ukotvením v UE cm. Model v měřítku 1:1. Pozici odvoď ze současných mapových vrstev a dokumentuj skutečný půdorys, římsu, hřeben, šířku vstupů a úroveň prahů.
- **Kvalita a reference.** Veřejné exteriéry ze stran přístupných veřejnosti, letecký pohled na střechu, doložené umístění přístřešku a označení. Schody, nástupiště a zdi modeluj samostatně až po výškovém ověření. Pokud je značení chráněné, dolož oprávnění nebo připrav původní variantu pro hru.
- **Umístění a licence.** `Assets/Source/Landmarks/Station/` a `Geo/References/Facade/Station/`. Vlastní model a materiály s povolením úprav a distribuce. U veřejných podkladů uveď podmínky kopírování a použití.
- **Převzetí.** Poloha doložena půdorysem a několika pohledy, střechy a veřejné fasády odpovídají doloženým proporcím. Pivot, vstupní prahy, materiály a volné stavební prvky lze zkontrolovat samostatně.

### 3. Veřejné referenční podklady pro centrum

- **Chybějící podklad a priorita.** Aktuální a metrické reference z výšky očí pro náměstí, Revoluční, Sokolskou, pěší příchod k nádraží a styk se zástavbou. Umožní přesně umístit povrchy, přechody, značení, mobiliář a vegetaci.
- **Formát a měřítko.** JPEG/PNG pro povolené snímky a GeoJSON s body stanovišť v EPSG:25833, orientací a odkazem na obrázek. Zdrojovou vzdálenost nebo velikost měřítka uveď v metrech. Preferuj alespoň 3 000 px na delší straně u zdrojů určených pro čtení detailů.
- **Kvalita a reference.** Pro každý úsek přehled na obě strany, detail významného přechodu a šířkových změn, datum záznamu, převýšení či měřítko a nejistota. Překryj údaje se stávajícím ortofotem a označ rozdíly v datech.
- **Umístění a licence.** `Geo/References/Street/`. Použij veřejné zdroje, jejich dovolené odkazy nebo vlastní licencované snímky. Samotné veřejné zobrazení zdroje nepřevádí práva k dalšímu šíření.
- **Převzetí.** Lze dohledat pozici, směr, zobrazený úsek, referenční rozměr, stav změn a oprávnění. Překryv objasňuje alespoň trasu přes hlavní křižovatku a přechod k nádraží.

### 4. Výšky komplikovaných komunikací

- **Chybějící podklad a priorita.** Výšky mostovek, podchodů, nástupišť, ramp, schodů a navázání na sousední povrch. U kritických úseků brání chybějící niveleta bezpečnému napojení na herní okruh.
- **Formát a měřítko.** GeoPackage v EPSG:25833 s výškou Bpv, případně CSV s `E_m`, `N_m`, `H_Bpv_m`, ID objektu, příčným odsazením, datem, zdrojem a nejistotou. V měřítku 1:1 zaznamenej horní a spodní úroveň, sklon, nástupy a příčné profily. Ke stávajícímu OSM ID přidej samostatnou vrstvu korekcí.
- **Kvalita a reference.** Zaměření nebo ověřené veřejné technické podklady s výškovou referencí, případně zdroj s vyčíslenou přesností. Vzorky na všech zlomech nivelety a při obou napojeních. Odděl výšku podloží, horní pochozí plochu a světlou výšku.
- **Umístění a licence.** `Geo/References/Grades/`. Dolož právo k odvození a redistribuci nebo ulož popis metodiky a přípustný odkaz.
- **Převzetí.** Nivelita je reprodukovatelná v UE převodem do cm, obě napojení mají uvedenou výškovou odchylku a nejistotu. Každý úsek má stav ověřeno, pracovní odhad nebo chybějící údaj.

### 5. České architektonické prvky

- **Chybějící podklad a priorita.** Modulární okna a rámy, dveře, dešťové svody, parapety, sokly, komíny, krytiny a jednoduchý veřejný mobiliář. Podklady pro typy skutečně doložené v centru.
- **Formát a měřítko.** Editovatelná Blender knihovna, jednotlivá FBX, atlasy PNG/TGA a katalog s rozměry v metrech. Pivoty na rovině uchycení a konzistentní UV pro sdílené sady.
- **Kvalita a reference.** Ověřené typy z veřejných průčelí a zdokumentované materiály. Ověřitelné rozměry, správná tloušťka viditelných hran, úsporná geometrie pro opakovanou instanci.
- **Umístění a licence.** `Assets/Source/Architecture/`. Vlastní nebo redistribuovatelné modely a textury. Ke katalogu přidej licenci každé externí sady a přípustné zdrojové odkazy.
- **Převzetí.** Detail lze opakovat s jednotným pivotem a materiálem, katalog spojuje každý typ s rozměrem i referencí a popisuje použitelnost ve výšce očí.

### 6. Vegetace

- **Chybějící podklad a priorita.** Ověřené rozmístění výrazných stromů, trav a veřejné zeleně u náměstí a pěší trasy. Doplní měřítko, stín a čitelnost skutečného místa.
- **Formát a měřítko.** Strojový GeoJSON s pozicí kmene v EPSG:25833, odhadovanou výškou a průměrem koruny v m a datem pozorování. Editovatelný model, FBX a textury s alfa kanálem podle typu. Pivot stromu umísti k patě kmene.
- **Kvalita a reference.** Rozliš doložený druh, pravděpodobný rod a neurčený typ. Použij současné veřejné snímky a ortofoto, připrav úsporné varianty pro instancování a sdílené materiály.
- **Umístění a licence.** `Assets/Source/Vegetation/`, rozmístění `Geo/References/Vegetation/`. U hotové knihovny ověř práva pro výsledný build i práva k verzování samotného zdroje a podle toho ulož model nebo jeho identifikátor.
- **Převzetí.** Metrické rozměry a pivot umožní opakovanou instanci. Referenční koruny a polohy mají datum a nejistotu. Přidej seznam materiálů, očekávané chování větru a případné požadavky na editor.

### 7. Osobní automobil

- **Chybějící podklad a priorita.** Produkční model jednoho fiktivního osobního auta pro Chaos Vehicles. Potřebná čitelná silueta, kola, exterior a volitelně kabina pro první osobu.
- **Formát a měřítko.** Editovatelný `.blend`, skeletal FBX, PBR textury PNG/TGA a JSON s rozměry karoserie, rozvorem, rozchody, poloměrem a šířkou pneumatik. Export ověř v centimetrech UE, X vpřed, Y doprava, Z nahoru. Uveď kostru, lokální osy a polohu každé osy kol vůči kořeni, včetně použitého výchozího skeletonu prototypu.
- **Kvalita a reference.** Originální design bez převzatých značek. Kola oddělená od karoserie, podporované otáčení a řízení, konzistentní UV, rozumný materiálový rozpočet. Pro kabinu doplň pozici očí a čitelné zasklení. Dolož rozměry a hmotnostní předpoklady.
- **Umístění a licence.** `Assets/Source/Vehicles/`. Vlastní nebo výslovně licencovaná geometrie a materiály. Zdroje z obchodů eviduj se smluvními podmínkami jejich konkrétní licence.
- **Převzetí.** Jednotky, skelet, orientace kol a poloměr odpovídají fyzikální konfiguraci. Pohyb kol a hloubka zavěšení projdou testem v editoru, materiály a kamera mají reprodukovatelné přiřazení.

### 8. Zvuky prostředí

- **Chybějící podklad a priorita.** Místní podkres obce, kroky po asfaltu a štěrku, případně samostatné vrstvy motoru a pneumatik pro první vozidlo.
- **Formát a měřítko.** WAV PCM 48 kHz/24 bit a pracovní manifest CSV/JSON. Pro prostorové efekty mono, stereo pro podkres. Uveď délku, návaznost smyčky v sekundách, předpokládanou vzdálenost a u motoru rozsah otáček.
- **Kvalita a reference.** Vlastní nebo licencovaná nahrávka, přirozené prostředí bez přebuzení, s čitelným nástupem u kroků a plynulou smyčkou u podkresu. Referenční charakter urči podle místa, povrchu a denní doby. Segmenty s rozpoznatelnými soukromými rozhovory ponech mimo dodávku.
- **Umístění a licence.** `Assets/Source/Audio/`. Dolož autora, datum, licenci a souhlas s použitím v distribuované hře, případně s převodem, smyčkováním a vrstvením.
- **Převzetí.** Vzorky lze importovat se správnou frekvencí a kanály, slyšitelná kvalita a návaznost odpovídají metadatům, užití v herních poděkováních lze reprodukovat z manifestu.
