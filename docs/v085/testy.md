# Kontrola a technická přejímka V0.8.5

Výchozí sestava je V0.8.4 z commitu 4f0e24b. V okamžiku kontroly byla na GitHubu navíc větev codex/v084-real-architecture s commitem d3640b3. Pro V0.8.5 jsem převzal a ověřil dva lokální kandidáty z této větve, uvolnění místa u stojanů a otvor v zábradlí. Grafická V0.8.4 je základem sestavení. Geografický původ jsem dohledal v katalogu V0.8, auditu V0.8.1, místním ortofotu ČÚZK, RÚIAN a vrstvě OSM.

## Přechody a komunikace

| Kontrola | Výsledek |
|---|---|
| Příjezd k parkování u náměstí | Osový úhel pásů −0,76 rad místo −1,052 rad. Střed 925,69 / 953,25 m. Osm pásů. Odstraněné překryvy a zpevněné oba nástupy. |
| Severní a jižní zebra Revoluční u náměstí | Středy, rozteč, natočení a šířka pásů zpřesněné podle ČÚZK. Napojení obruby a podkladu používá stejnou výšku jako fyzika. |
| Zahradní, Rudé armády u obchodu, Pivovarská, přednádraží | Úprava doložených pruhů a posunu. Bílé pásy z červeného školního vstupu a z ramene u obchodu jsou odstraněné podle dostupného snímku. |
| Jižní spojka | Nově doplněná zebra 823,14 / 1273,65, viditelná na ortofotu u bodu OSM 3727287337. |
| Dvě východní zebry | Kontrola průchozího zpevnění a použití existující polohy z místních dat. Dnešní vzhled cílů vyžaduje místní podklad. |
| Datový inventář | [20 bodů přechodů a 10 bodů přejezdů](prechody-osm.csv) z OSM. Některé body popisují tentýž přechod nebo dvě koleje v jednom přejezdu. Štítek OSM sám neprokazuje existenci bílé zebry. |
| Auto v CPU testu | 22/22 tras, 1 862,8 m ve vzorku, stejná pravidla řízení a kolizí. Automat sleduje trasu přes herní model jízdy. |
| Auto v Chromium | Rozjezd na Průmyslové, změna kamery, ruční brzda a výstup. |
| Geometrie | Odebráno 1 507 nulových trojúhelníků v LOD 0 a celkem 2 798 shodných trojúhelníků v obou LOD. Krytina sokolovny a plášť autobusu používají průběžnou plochu bez původních koplanárních vložek. |

Detailní barvy a délky pásů jsou měřené na ortofotu s pixelem 0,25 m. V místech stínu mají nejistotu. Rozhraní nové plochy zabírá přibližně 30 m². Polygonální doplnění je omezené na tři přístupy u náměstí. Geometrie zbývající sítě komunikací, terénní mřížka a zdrojové souřadnice budov používají původní data. Vydání nezavádí nové provozní předpisy pro chodce ani řidiče.

## Stanice a CityElefant

- Staničení vlakové osy má 2 231,17 m. Pro trojvozovou jednotku vypočítává kontrola průjezdný obrys po 0,75 m, celkem ve 2 858 polohách. Oba koncové vozy mají v modelu šířku do 3,09 m a délku 26,4 m. Vrch skříně má nejvýše 4,672 m nad hlavou kolejnice, sběrač sahá k 5,817 m. Osi kolejnic mají odstup 1,505 m a šířka každé hlavy je 70 mm. Světlý rozchod vychází na 1 435 mm.
- Ortograficky vyhodnocenou hranu nástupiště stanovuje nejmenší boční prostor podél pohybu skutečných vozů. Východní most má zábradlí na vnějších hranách dvojkolejného svršku. V prostoru mezi kolejemi už druhý pás nevstupuje do prostoru projíždějícího vozu.
- Odstup dveří je měřen od hrany modelu v místě zastavení. Výškové navázání šesti dveří vychází z herního profilu. Jednotka používá původní rozměry a jízdní dráhu. Funkční výstup se testoval i při návratu od obou konců.
- Opakovatelný průchod v Chromium prošel všemi šesti dveřmi, odjezdem v obou směrech, výstrahou přejezdu Hrdinů, koncovými obraty, návraty a výstupem. Test zrychlil jízdní řád opakováním původního fyzikálního kroku a zřídil pevné body u dveří. Fotografie ze zkoušky zachycují skutečný průjezd v takto urychlené simulaci. Rozjezd se ověřil i v běžném hratelném HTML.
- Kovové vedení a pantograf mají stejnou podkladovou výšku jako ve V0.8.4. Konzervativní 3D test používá skříně nad oblastí kol a pod úrovní pantografu. Dílčí prověření nádražních střech, sloupů, zábradlí a bočních částí soupravy nepředstavuje statické ani normové posouzení skutečného železničního zařízení.
- Rozlišení jednotlivých vjezdů a přístupů vychází z [inventáře OSM](prechody-osm.csv). Body na vedlejších a zaniklých kolejích mimo osobní jízdní trasu potřebují další vizuální a provozní kontrolu. U bodů 1046,04 / 889,97 a 1122,47 / 908,11 ortofoto ukazuje zpevněnou plochu, ale nesvědčí přesvědčivě o aktivním přejezdu.

## Rozsah kontroly

- Automat projel 441 sektorů včetně zbytkových okrajových sektorů, 254 016 výškových vzorků, 45 206 vzorků na silničních osách, 11 998 na pěších osách a 8 665 na železničních osách. Stavební půdorysy, panely oplocení a generované stromy mají další samostatné zkoušky. Hraniční body mimo použitelnou část mapy zůstávají zahrnuté v pokrytí, ale nejsou počítané jako závady průjezdnosti.
- Pozemní snímky jsou ve výšce chodce nebo řidiče v reprezentativním prostorovém vzorku. Nadhled u daného sektoru znamená přidruženou kameru shora, případně i s okolními sektory ve stejném snímku. Čitelnost snižuje sklon terénu, vzrostlá zeleň a mlha na okraji dohledu. [CSV](sektory.csv) eviduje jednotlivé vrstvy skutečně provedené kontroly.
- Model má více výškových úrovní. Výstraha na OSM ose u lávky či schodů může vycházet z porovnání 2D osy s povrchem pod ní. Ořezaná cesta na hranici mapy ani běžný kontakt domu se soklem se nepovažují automaticky za chybu.
- Testovací Chromium používá SwiftShader. Výsledky dokládají ovládání, čitelnost a vykreslení v tomto prostředí. Na fyzickém GPU, ve 4K a na široké škále systémů se výkon neměřil.

## Zbývající problémy

1. Prověřit přetrvávající upozornění na pěších osách kolem stanice, na jihovýchodě a u přístupů do dvorů. Městská pěší síť má více úrovní a některé OSM osy se liší od herního přístupového koridoru.
2. U nalezených výškových skoků odlišit schody, prudký skutečný svah a nesoulad vrstev. Rozsáhlé vyhlazení terénu bez společného měření by mohlo porušit návaznosti.
3. Potvrdit druh a umístění přechodů mimo dostupný ortofotový výřez. To platí i pro některé body železničních křížení a kratší boční komunikace.
4. Proměřit celý pohyb sběrače, normovou montáž trakce, polohy vysokých objektů v dynamickém obrysu a fyzické okraje všech kolejnic. Doplnit ruční test pozdního dojezdu na všech koncových kusech mapy.
5. Překryvy, které vznikají mezi odlišně triangulovanými plochami nebo závisí na rychlých změnách LOD a konkrétním GPU, vyžadují podrobnější přímou vizuální kontrolu v sektorech označených v atlasu. Řazení prosklení ve vlaku v této verzi probíhá po vozech. Prosklení ve staničních stavbách používá původní maskovaný materiál.

## Hodnocení kontrolovaného vzorku

| Kritérium | Váha | V0.8.4 | V0.8.5 |
|---|---:|---:|---:|
| Průjezdnost a čitelnost železnice ve zkoušeném rozsahu | 30 % | 5 | 9 |
| Přechody, přístupy a místní orientace | 25 % | 5 | 8 |
| Stabilita ověřené geometrie a průhlednosti | 20 % | 6 | 8 |
| Průchod a jízda auto/pěší ve vzorku | 15 % | 8 | 8 |
| Geografická shoda dostupných podkladů | 10 % | 7 | 7 |
| Vážený redakční odhad | 100 % | **5,9/10** | **8,2/10** |

Pro stupnici platí 1 jako nepoužitelná zkoušená část, 5 jako hratelná část s doloženým závažným problémem, 8 jako funkční hlavní scénář s dílčími neověřenými kandidáty a 10 jako úplně prověřený rozsah. Výsledná známka shrnuje měřený vzorek a ruční zkoušky. Vypočtené počty, rozdíly a průchody jsou oddělené od odborného odhadu v [záznamech testů](testy/).
