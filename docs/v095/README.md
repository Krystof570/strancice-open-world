# Strančice Online V0.9.5 · Integrovaný svět

Offline hra má mapu 2 016 × 2 016 m. V0.9.5 spojuje herní systémy V0.9.4 s geometrií hlavní vývojové větve a s novou digitální technickou mapou.

[Interaktivní mapa](mapa.html) · [Před a po](index.html) · [Přehled 1 496 polygonů DTM](dtm.csv) · [Převzaté stavby](stavby.csv) · [Kontrola 441 sektorů](sektory.csv)

## Co bylo integrováno

| Větev a commit | Převzatá práce |
|---|---|
| `codex/v091-unified-surfaces` · `23dd04e` | Jeden společný profil povrchu, kresby, vozidel a chůze. Zachované materiály, vykreslování vrstev a výšková ochrana přístupů. |
| `codex/v092-urban-reconstruction` · `bb97e6a` | 29 uličních modelů, šest zpevněných nástupů, ověřené pěší obchůzky a prostorový index povrchů. |
| `codex/v093-living-world` · `48bb6b5` | Autobusy, cestující, přecházení, parkování, místní doprava, kontakt sběrače s trolejí, nové vybavení vlaku a sezónní prostředí. |
| `codex/v094-station-life` · `153cdaf` | Kiosek, potraviny, otevírací doba, peníze, sytost, batoh a společný formát uloženého postupu. |
| `codex/v091-public-spaces` · `2ebdd4f` | Doložené plochy u nádraží, školy, náměstí a v obytných ulicích. Zachované modely stánku, přístřešku a prodejny. Ořez vysloužilých ploch na Pivovarské a odstranění nadbytečného značení u severního nástupu. |
| `codex/v092-realistic-environment` · `7967d4d` | 42 zaměřených obvodů a střech, detaily dvou uličních fasád, ověřené úpravy oplocení a vykreslování oblohy za neprůhlednou geometrií. |

Základ je sestavený z větve V0.9.4, protože její data obsahují všechny předchozí herní systémy druhé větve. Na hlavní větvi se navíc dochovaly potvrzené modely, plochy a výkonnostní úpravy. V0.9.5 tyto části vrství nad společný herní profil terénu. Při místním sestavení z příslušných commitů vznikla nová binární podoba HTML, funkční srovnání proto vychází z místního sestavení V0.9.4.

## Digitální technická mapa

GeoPackage v EPSG:5514 obsahuje 1 496 plošných polygonů a 20 polygonů deklarovaného pokrytí REF. Ve vstupu jsou také dvě vrstvy WGS84 GeoJSON, náhled, dokumentace a veřejný JVF DTM verze 1.5.0.2. Plošné obvody JVF mají pro tento export dvourozměrné souřadnice. Výškové profily hry dál vycházejí ze stávajícího terénu, DMR a ověřených oddělených konstrukcí.

Import používá metr v EPSG:25833 s počátkem E 475 997 a N 5 533 933. X roste na východ, Z na jih. Dvojice exportů se lišila nejvýše o 5,3 cm. Jedenáct shodných půdorysů ověřilo posun, měřítko a orientaci na ploše hry. Tyto kontroly měří soulad použitých datových vrstev. [Kontrolní obrysy](transformace.csv)

Z 1 034 polygonů ležících alespoň zčásti ve hře je **252 přímo využito pro zpevněný povrch**, včetně všech 61 chodníků a 14 parkovacích ploch v hranicích mapy. Provozní plochy, nájezdy a parkoviště používají zaznamenanou třídu povrchu. Ze skutečných vrstev zeleně se odečetly části starších odvozených povrchů. U existujících plotů se import ořezal na jejich půdorys. Lávka, šachty, mosty, koleje, nástupiště a vjezdy na most zachovávají odpovídající výškovou úroveň. V místech bez technických polygonů doplnilo hru 32 vrstev z dřívějšího fotoprůzkumu a ortofota.

Rozšíření pokrytí má zhruba 23 289 m². Přibližně 49 154 m² převzalo nové členění materiálu uvnitř dřívějšího zpevnění. Přibližně 1 627 m² původního odvozeného zpevnění ustoupilo doložené zeleni nebo přesnější hranici. Mapa tato místa zobrazuje zeleně, lze je vybrat filtrem Odstraněné zpevnění. Materiál z DTM popisuje převažující druh a kresba konkrétních dlaždic je místy odhad.

## Nádraží a obrazové důkazy

Přiložený fotoarchiv obsahuje 200 anonymizovaných snímků, 13 kontaktních archů, zdrojový katalog s časem záběru a evidenci 53 úseků. Přednádraží, průchod mezi budovami a obě nástupiště se porovnávaly s fotografiemi stanice z klipu 0039, zejména s úsekem 04:03 až 04:47. Fotoporovnání je součástí místní galerie.

- Žlutý pás, tmavší výstražný povrch a světlé okrajové desky na obou nástupištích mají vlastní šířku a materiál. Půdorys, výška a průjezdný okraj zůstávají na prověřené geometrii.
- U jižního výtahu přibyly stojany, barevné panely protihlukové stěny a šrafování před zastávkou. Stěna sleduje viditelnou hranu ortofota. Výška panelů a přesná poloha stojanů jsou odvozené z perspektivy.
- Nástup u stánku, dlažba u výpravní budovy a průchod podél soklů mají souvislejší plochy. Při kontrole parkování se konec manévru posunul do skutečného stání před prodejnou na Revoluční. Jízda odpovídá aktualizovanému obrysu.

Původní fotografie, videa a archiv zůstávají místní. Veřejná galerie a vydaný balíček obsahují herní snímky.

![Nádraží ve V0.9.5](po/southlift.jpg)
![Nástupiště ve V0.9.5](po/platformnorth.jpg)

Výrobce uvádí délku třívozové soupravy 79,2 m, šířku skříně 2,820 m a výšku 4,635 m. Herní rozteč vozů je 26,4 m. Vrcholy karoserie pod hranicí sběrače jsou v modelu 4,672 / 4,625 / 4,636 m. Webový model má na čelech vnější prvky až do celkové šířky 3,09 m. Kontrola průjezdného obrysu zahrnuje i tyto výstupky. [Technické údaje Škoda Group](https://www.skodagroup.com/cs/reference/elektricka-jednotka-rady-471-cityelefant)

## Ověření a výkon

- World Integrity Validator prošel všech 441 sektorů. Samostatně měřil sdílenou výšku kolizí a vykreslených trojúhelníků, duplicity, plošné překryvy a skoky mezi povrchy. U severozápadního mostu se při prvním importu projevil výškový schod. Oprava zachovává vlastní profil navazující pěšiny. Na 465 vzorcích byl největší výškový rozdíl mezi sousedními body při kroku 12,5 cm jen 7,4 mm. Závěrečný audit eviduje stejných 27 upozornění jako V0.9.4. [Geometrie](geometrie.txt) · [Pěší profil mostu](most.txt) · [Přehled 27 původních upozornění](upozorneni.csv)
- Průjezdný obrys CityElefantu včetně horního prostoru prošel v 2 858 polohách soupravy bez průniku v obou úrovních detailu. Funkci sběrače na troleji ověřilo 8 573 dalších vzorků. Zkouška v prohlížeči prošla dvěma směry, všemi šesti nástupy, přejezdem i všemi čtyřmi výtahy. [Profil](rail-profile.json) · [Sběrač a cestující](sberac.txt) · [Praktická zkouška](hrani.txt)
- Prošlo 22 tras a praktická jízda autem přes Hrdinů. Model obsloužil zastávky na obou autobusových trasách a přejel upravený parkovací manévr v obou směrech. Pěší kontrola prověřila obchůzky. [Jízdy](jizdy.txt) · [Doprava](doprava.txt) · [Pěší kontrola](pesky.txt)
- V hardwarově akcelerovaném Chromiu prošlo všech 79 míst, pět grafických profilů, denní i noční režim, déšť a mokro. Ověřen byl nákup v obou provozovnách, konzumace, zavřený obchod, přechod ze skutečné uložené hry V0.9.4 i starší klíč V077. Uložené pozice jsou vázané na původ hry a profil prohlížeče. [Profily](profily.txt) · [Prodejny a uložený postup](obchody.txt)

Na Intel HD Graphics 4600 v profilu Medium při 1 152 × 648 px vyšel průměr tří stejných scén na **13,3 FPS ve V0.9.4 a 10,9 FPS ve V0.9.5**. Počet volání vykreslení se ve scénách změnil z 89 / 116 / 59 na 90 / 126 / 60. V0.9.5 zachovává prostorový index a nekreslí zakryté části oblohy, přesnější povrchy a nové prvky však zvýšily zátěž měřených scén. Rozlišení, dohled a nastavení všech profilů jsou shodné. Měření V0.9.5 proběhlo před posledním zásahem do pěšiny u mostu. Kontrola rozdílu prokázala pouze změnu plánu v jedné dlaždici 32 × 32 m a deseti uzlů podkladu mimo všechny tři měřené scény. [Výkon](vykon.txt) · [Tabulka FPS](fps.csv)

## Zbývající podklady

Přesné fasády domů zakrytých ploty, detailní výšky některých chodníků mimo nádraží, část obrub u vjezdů, fotografie zadní strany výpravní budovy a průběh lesních pěšin čekají na další zaměření. U os vedených přes lávku, schodiště nebo chráněnou šachtu je nutné číst výsledek spolu s praktickým testem příslušné výškové úrovně.

DTM Středočeského kraje · veřejná data ZPS z Portálu DMVS · stav 30. 11. 2026. Úprava souřadnic, výběr a herní interpretace. Půdorysy, ortofoto a výškové podklady © ČÚZK. Silnice a doplňkové podklady © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [Výdej DTM](https://cuzk.gov.cz/DMVS/Poskytovani-dat.aspx) · [Dokumentace JVF](https://cuzk.gov.cz/DMVS/JVF-DTM/platna-verze-jvf.aspx)
