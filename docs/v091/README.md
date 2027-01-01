# Strančice Online V0.9.1

Offline vydání navazuje na V0.9 RC z commitu 94b4fd4. Mapa má 2 016 × 2 016 m. Iterace se soustředí na zpevněné veřejné plochy, jejich napojení a modelování objektů, které do nich přímo zasahují.

[Mapa opravených ploch](mapa.html) · [Herní srovnání po stažení](index.html) · [Přehled ploch](plochy.csv) · [Sestavení](../../Tools/Blender/Playable/v091/README.md)

## Co se změnilo

V herní vrstvě je 43 zakreslených ploch. Přibližně 14 281 m² leží mimo dosavadní regionální polygony zpevnění. Kolem 121 m² původní vrstvy bylo přeloženo jiným povrchem. Měření je vůči regionální vrstvě. Část těchto ploch byla dříve vidět ve statické síti bez návaznosti na průchozí povrch.

| Lokalita | Změna |
|---|---|
| Nádraží | Souvislá dlažba od budov k výtahům a podél kolejí, nástupní prostor na severu, asfalt před stanicí a obě východní parkoviště. Pod točitým schodištěm zůstává dříve fotografovaný propustný pás. Žluté pruhy v trávě u severního vstupu byly odstraněny. |
| Náměstí a náves | Dlážděné plochy mezi fasádami, podloubí, souvislé stání u Revoluční a jižní dvůr. Původní parkovací čáry v trávě byly odstraněny. Vysazené ostrůvky a zelený klín návsi zůstávají. |
| Základní škola | Souvislý nástup a parkoviště na Pivovarské a dlážděný vstup k tělocvičně. Pruh mezi budovami a venkovní sportovní trávník mají vlastní hranice. Staré ploché trojúhelníky uvnitř vozovky jsou oříznuté v obou úrovních detailu. |
| Mateřská škola | Stání a nástup u branky, spojení podél školních křídel a zadní parkoviště. Herní objekty školky a výškový profil vozovky zůstávají. |
| Obchody, hala a hřiště | Zpevněný prostor u výloh Rudé armády, příjezdy a stání okolo prodejny na západě, manipulační plochy Průmyslové a Hrdinů, samostatné plochy u hřiště. |

U prodejny RÚIAN 93906404 je nová plochá střecha, atika a sestava na střeše. Tvar odpovídá půdorysu a vzdušnému pohledu. Výška a dispozice pod přístřeškem zůstávají modelové. U jižního výtahu přibyly dřevěný stánek a přístřešek podle fotografií. Jejich orientace a rozměry jsou odhadnuté z okolních objektů. Stojany a lavička byly přisazeny k západnímu přístavku, aby zůstal průchozí hlavní pás.

![Přednádraží ve V0.9.1](rc/forecourt.jpg)
![Náměstí ve V0.9.1](rc/squaretop.jpg)
![Pivovarská ve V0.9.1](rc/primary.jpg)

## Podklady a rozsah

Všech 64 sektorů prošlo přehledem ortofota a kontrolou mapových os ve hře. Tabulka sektorů uvádí zvlášť, kde vznikly nové plochy. Dvojice herních screenshotů mají totožnou kameru, čas, profil a počasí. V galerii je 20 denních pohledů a další dvojice za mokra a v noci. [Sektory](sektory.csv)

Z katalogu 421 fotografií se pro detail použily zejména úseky 31 až 35, 39 až 41 a 65. Návaznost povrchů u stanice se ověřovala i na dodatečně dekódovaných záběrech z původního klipu 0039 v čase 04:03 až 04:47. Místní prohlížeč využívá anonymizované fotografie. Veřejná galerie a ZIP obsahují pouze snímky hry.

Asfalt, beton, štěrk, kamenná a zámková dlažba používají oddělené materiálové vlastnosti z V0.9 s metrickým měřítkem, mikroreliéfem, drsností a proměnnou vlhkostí. Některé světlé dvory jsou podle leteckého snímku čitelné jako zpevněné. Jejich přesná skladba zůstává odhadem. [Ortofoto ČÚZK](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer)

## Regrese a otevřené body

- Prošlo 22 simulovaných jízd, průjezd autem přes Hrdinů, osm jízd výtahy, chůze a opakované načtení 73 míst. U všech 38 534 silničních vzorků zůstaly vnitřní jízdní osy bez nové kolize. 126 okrajových výsledků odpovídá části vozidla mimo mapu. [Jízdy](jizdy.csv) · [Průjezdnost](prujezdnost.csv) · [Prohlížeč](provoz.txt)
- Šest kontrolovaných tras, včetně prostoru stojanů, přednádraží, podél stanice a uličky, mělo v jednotlivých vzorcích volný průchod. Plošný test zároveň vidí 31 obálek na zpevněné ploše. Patří mezi ně zábradlí při severní obrubě, sloupky přístřešku, stánek, schody a stojany. Jde o geometrický překryv se zpevněním, který se hodnotí samostatně od průchodu. [Trasy](pruchody.csv)
- Všech 29 původních kandidátů je jednotlivě klasifikováno. Ze čtyř koridorů opravených v překážkové masce se při přísnější rozteči plně otevřely dva úseky na Partyzánské. U průchodu mezi domy na náměstí a u obecního domu se krátké body na původní ose stále hlásí. Lávka, točité schodiště a výtah mají samostatnou výšku nebo chráněnou šachtu. Do obvodové stěny Sokolovny se nezasahovalo. [Původní kandidáti](kandidati.csv)
- Plošná kontrola nahlásila 55 výškových vzorků nad prahem místo 53. Dvě nová hlášení jsou v půdorysu lávky nebo točitého schodiště při měření spodní úrovně. Jejich povrch se při chůzi po lávce nepoužívá. Přesná niveleta ve stínu u Vrbové, Sokolovny a na lesních úsecích čeká na podrobnější podklad.
- CityElefant prošel všemi šesti dveřmi, přejezdem a obratem v obou směrech. V 2 858 polohách soupravy nebyl v žádné ze dvou úrovní detailu nalezen průnik skříní. Terénní rastr, osy kolejí a silnic, výtahy a data soupravy se shodují se základem. Překážková maska se změnila v 72 místních buňkách. [Železniční kontrola](trat.csv) · [Dveře](dvere.csv) · [Simulace](vlak.txt)
- Pět grafických profilů prošlo ve hře s jasnem, zatažením, mlhou, mokrem a deštěm. High i Ultra ověřily časové vyhlazování, Ultra využilo stínovou mapu 4 096 px. [Profily](profily.txt)

V šesti scénách na Intel HD Graphics 4600, při 1 152 × 648 px a profilu Medium, hra naměřila 11,0 až 27,7 FPS. Průměr šesti měření byl 20,8 FPS. Vyšší profily prošly funkčním testem. Výkon na novější grafické kartě se neměřil. [Měření FPS](fps.txt)

Pokrytí má hranice. Zavřené dvory, některá stání v zástavbě a všechny jednotlivé obruby mimo doložené plochy čekají na další detailní kontrolu. U nových modelů zůstávají nepozorované strany a přibližné kóty otevřené.

Územní půdorysy, ortofoto a výšková data © ČÚZK. Silnice, pěší trasy, koleje a doplňkové budovy © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
