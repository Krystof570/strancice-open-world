# Strančice Online V0.8.2

Webová verze na větvi `codex/v082-realism-overhaul` spojuje V0.8.1 z `9456715` s auditem `39e68e3`. Základem pro porovnání je V0.8.1 znovu sestavená z dodaného souboru V0.8, modulů V0.8.1 a projektových geodat. Zahrnuje stejnou opravu mezí vykreslování jako V0.8.2. Při výběru základu bylo posouzeno 27 původních větví. Herní kód tohoto sestavení odpovídá commitu `f1f05b6`. Hlavní větev, souběžná práce na V0.8.1 a projekt Unreal zůstaly beze změny.

[Postup sestavení a testy](../../Tools/Blender/Playable/v082/README.md) · [Stav 92 položek](stav.csv) · [22 jízd](jizdy.json) · [40 největších zbylých změn sklonu](profily.csv)

## Co vyzkoušet

Otevři `Strancice_V082.html` v Chromu nebo Edge s WebGL 2. Ve spodní nabídce je celkem 70 míst. Osm nových pohledů je na konci seznamu. Do mapy se přepneš klávesou M. Při přechodu mezi uloženými pozicemi nejprve vystup z auta.

| Místo | Změna | Co zůstává odhadem |
|---|---|---|
| [Rudé armády nad tratí](po/rez.jpg) | Samostatná mostovka podle OSM 23038563, chodník, zábradlí, římsy a opěry. V předchozím modelu silnice klesala ke kolejím. | Niveleta a průřez nosné konstrukce. Výšková funkce hry upřednostňuje pohyb po mostě. Chůze pod ním nemá samostatnou vrstvu. |
| [Revoluční](po/revolucni.jpg) | Odstranění odstaveného auta z obou úrovní detailu a jeho kolizní masky. | Skutečná poloha stání a jejich vodorovné značení. |
| [Nádraží](po/zapad.jpg) | Západní budova OSM 367956645 na půdorysu 17,36 × 10,12 m, střecha ve dvou odstínech, pěší plocha, stojany, lavička a osvětlení. | Výška 5,25 m po římsu, okna, dveře a vybavení před budovou. |
| [Souprava](po/souprava.jpg) | Nový statický třívozový model podle uspořádání 471, 071 a 971. Dvě patra, podvozky, zapuštěná čela, dveře a sběrač. Původní krátký vůz odstraněn z obou LOD. | Tvar čel, výzbroj, nátěr a přesné rozměry. Bez pojízdného vlaku či interiéru. |
| [Rudé armády 85](po/strecha.jpg) | Hnědé valby, světlé západní křídlo, členění výlohy, střešní okna, přístřešek, napojení dlažby a přechod v Zahradní. | Sklony, střešní okna, počet skutečných otvorů a barvy. Původní vodorovná deska zůstala pod novými plochami. |
| [Náměstí Emila Kolbena](po/stity.jpg) | Samostatné střešní roviny pro 27498506, 26715023 a 26715031. Podélný hřeben, příčné štíty, lemování arkád, parkovací pruhy a přechod. | Úžlabí, detail balkonů, výšky a skutečné rozmístění parkovacích čar. |
| [Náves](po/sad.jpg) | Upravený zelený klín, světlá cesta, jednotlivé koruny, skupiny keřů, lavička a lampa. | Přesná jižní hranice zeleně, druhy dřevin a mobiliář. |
| [Přejezd Hrdinů](po/prejezd.jpg) | Oba stojany se světly mimo vozovku a chodník. Zkrácené stopčáry, výplně mezi kolejnicemi a kolize stojanů. | Rozměry zařízení. Závory jsou statické. |
| [Dolejšák](po/voda.jpg) | Všech 168 vrcholů vodních trojúhelníků leží ve stejné rovině. Tvarované podloží, lem a nepravidelně rozmístěné keře. | Hladina přibližně 402,11 m Bpv je odvozená z terénu. Odtok nebyl zaměřen. |

### Půdorysy a fasády

Z 18 kandidátů v podkladu OSM dostalo vlastní objem pět s vysokou čitelností v ortofotu. Vedle stanice jde o 86125960, 86126003, 86126471 a 86126753. Ostatních 13 čeká na rozlišení přístřešků, sousedních křídel a vegetace. OSM stopy mají v datech hry záporné ID. Přesná existence a funkce všech staveb v dnešním stavu nebyla ověřena.

Ve vnější zástavbě vybírá generátor hranu vstupu podle délky, směru k ulici, vzdálenosti a sousedních staveb. Podrobné osazení oken, svody, parapety, komíny a brány se liší podle typu domu a vzdálenosti. Převzaté řadové domy mají vlastní pravidlo garáží. Zkouška blízkého modelu vytvořila vstup u 1 175 z 1 175 budov včetně 145 s krátkou první hranou. To dokládá přítomnost geometrie dveří. Neověřuje to polohu každého skutečného vchodu, přístup z ulice ani soulad fasády s konkrétním domem.

V dostupných větvích byly modely Vltavy. Při hledání v dostupných repozitářích na GitHubu pro CityElefant a CD471 nebyl nalezen model s doloženým oprávněním k převzetí. Nová souprava je vlastní geometrie vytvořená v `unit.js`. Její jemné detaily se vykreslují do 42 m. Generátor sdružuje statickou geometrii po lokalitách a vozech. Používá stávající dlaždice a dvě úrovně detailu. Nové hardwarové instancování nebylo zavedeno.

## Výsledky kontroly

Testy pracují s vydaným souborem o 34 510 639 bytech. SHA-256 `ec8d89e5facba9ec00315628d3e430eadae4ca5507bf8da4a1f01ff04ca672eb`.

* Mřížka dostala náhradní výšku na 4 209 neplatných vzorcích. Na dvou čtyřmetrových profilech přes rozhraní po 5 cm byla největší změna 1,67 mm u K10 a 4,88 mm u K11. Na mostě vyšel největší měřený podélný sklon 1,98 %. Rozdíl mezi úrovní mostovky a původním výškovým podkladem u tratě činí asi 6,60 m.
* Zabaleno 20 158 trojúhelníků včetně malby a lemu rybníka. Po dekódování se u jízdních a pěších vrstev 0–7 nenašel plošný překryv s žádným z 1 338 obrysů ani s 3 141 generovanými obálkami plotů a bran. Tato kontrola zahrnuje místa devíti průniků a 17 překryvů z auditu. Nezahrnuje každý starý dekorativní objekt v jádru.
* Test prošel 726 vzorků po chodnících u stanice, na Průmyslové a u přejezdu. Dalších 651 příčných dvojic ověřilo střed vozovky a pěší průchod na mostě. Prošlo 3 522 dílčích kroků přes lávku, schodiště a výstupy a osm jízd čtyř výtahů. Kontrola indexů a poloměrů vykreslování prošla v obou úrovních detailu.
* Fyzika vozidla dokončila 22 z 22 tras o délce celkem 1 862,7 m. Na 17 trasách byla střední kvadratická změna sklonu nižší, čtyři vyšly po zaokrouhlení shodně. U Revoluční nebylo možné porovnat celou stejnou vzdálenost, protože V0.8.1 zastavila o překážku. Zkušební řidič nepoužívá živý provoz. Na západním mostě klesl ukazatel z 1,033 na 0,052 procentního bodu.
* V celé síti bylo prověřeno 31 020 bodů v rozestupech nejvýše metr. Na 30 783 ležela v obou verzích jízdní vrstva. [Zbývajících 237 vzorků](mimo_vzorek.csv) má v obou verzích hodnotu −1, tedy mimo tuto novou síť povrchů. Na náměstí je jich 103, na obslužných komunikacích 100 a v Pod Lipami 34. U všech 237 byl samotný bod v obou verzích průchozí. Srovnává se rozdíl sklonů dvou sousedních půlmetrových úseků, v procentních bodech. Krajní hodnoty se zlepšily. Průměr a medián se mírně zhoršily. Závěr o hladší jízdě na každém metru by nebyl podložený.

| Ukazatel na společném vzorku | V0.8.1 | V0.8.2 |
|---|---:|---:|
| Neprůchodný bod osy | 6 | 0 |
| Výškový rozdíl nad 18 cm na půl metru | 18 | 0 |
| Medián změny sklonu | 0,022 | 0,039 |
| Průměr | 0,103 | 0,106 |
| 95. percentil | 0,446 | 0,424 |
| 99. percentil | 1,186 | 0,914 |
| Maximum | 17,328 | 6,247 |

Pro další úpravy jsou nejdůležitější Pod Lipami u X 958,93 / Z 953,98, východní křížení tratě u X 1967 / Z 1259 a Kunická na jihozápadě. U východního křížení se místní hodnota zvýšila ze 4,210 na 5,944. Prověřit výškové oddělení tratě, místní sjezdy a 237 bodů mimo společný vzorek. Řízení plnou šířkou vozu je ověřené na 22 jízdách. Kontrola bodu osy sama o sobě nezaručuje průjezd celé ulice.

### Prohlížeč a balíčky

Chromium s WebGL 2 a softwarovým vykreslováním SwiftShader spustilo offline verzi z odpovědi v paměti. Chůze, rozhlížení myší, mapa a kliknutí na cíl, T pro umístění vozu, změna kamery C, rozjezd, brzda i výstup E prošly. U prvního pokusu o jízdu kabiny vypršel časový limit. Po kontrolním pokusu s omezeným vykreslováním prošla závěrečná zkouška nezměněného HTML včetně úplné jízdy výtahem nahoru i dolů. Bez hlášených chyb JS nebo WebGL. [Protokol zkoušek](zkousky.txt). Hra nebyla měřena na počítači hráče a dosažení 60 FPS zůstává neověřené.

Samostatná mapa s filtrem stavu obsahuje historický atlas V0.8, terénní podklady a dvojice snímků. V galerii lze měnit poměr předchozí a nové verze. Ověřen filtr, výběr karty K2, posuvník, zobrazení směru kamery, načtení všech dvojic a rozložení v šířce 390 px. Nové úplné sestavení z původního ZIPu dalo po bajtech stejný soubor jako vydaná hra.

## Obrazové podklady a jistota

Složky [před](pred/) a [po](po/) obsahují 28 dvojic snímků WebGL z postupných kontrol vývoje. Srovnání používá stejnou polohu X/Z, záměrný bod, sklon a profil Low. Výška očí se řídí terénem příslušné verze. Pro pořizování snímků se zrychlilo naplnění dlaždic a skrylo rozhraní. Snímky slouží k porovnání stavby a pohledu, ne k měření FPS.

Dodané soukromé fotografické reference se v prostředí nepodařilo načíst. Využity byly podklady uložené v projektu, předchozí audit, ortofoto ČÚZK, půdorysy RÚIAN, DMR a OSM. Neproběhlo nové ověření každého místa ve Street View. Žádné soukromé fotografie, videa ani panoramatické textury nejsou ve výstupu. Skóre v přehledu pochází z auditu V0.8. Ze 92 položek je pět technicky vyřešených, 18 s místní změnou, 36 se společnou úpravou, 13 převzatých, jedna funkčně kontrolovaná, 12 otevřených a sedm bez bodu včetně doplňkové hypotézy 42.

© ČÚZK a Zeměměřický úřad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Úpravy zahrnují transformaci do místní soustavy, odvozené povrchy, měření a stylizaci. Dřívější obrazové reference centra od Palickapa, Wikimedia Commons, CC BY 4.0. Podrobnosti viz [manifest zdrojů](../../Geo/Processed/geodata_manifest.json).
