# Strančice Online V0.8.4A

Samostatná architektonická větev od 4d96015. Offline webová hra zachovává rozsah 2 016 × 2 016 m. Stále zbývají další budovy a ověření v UE.

[Galerie po stažení](index.html) · [76 úseků](lokality.csv) · [Návod pro vývoj](../../Tools/Blender/Playable/v084-architecture/README.md) · [Kontrolní součty](SHA256.txt)

## Co se změnilo

Prošel jsem všech 421 snímků na očíslovaných kontaktních arších. Pro vybrané objekty jsem otevřel také jednotlivé fotografie. Místní prohlížeč porovnává pohledy na stejný prvek s přibližnou polohou kamery. Vzdálenost, zorný úhel a orientace nejsou kalibrované. Ve veřejné galerii jsou výhradně snímky hry. Evidence má šest nadále nejistých úseků 10, 15, 25, 42, 57 a 60.

| Lokalita | Změna ve hře | Podklad a omezení |
|---|---|---|
| Ke Školce | Nový objem MŠ 14546574 podle členitého okruhu, sokl, předsazená římsa, dvě řady oken s barevnými panely, branka, průjezd k bočnímu křídlu. Dílna 121427234 má nízkou střechu a dělená vrata. | Úsek 65, půdorysy RÚIAN. Odhad počtu tabulí a výšek. Zadní fasády, vstupy mimo zorné pole i zahrada potřebují detail. |
| K Pískovně | Šest sousedních půdorysů 115265325, 108114988, 108117421, 107601869, 107603268, 115264612. Samostatné výšky, zalomení koncových domů, sedlové střechy s vikýři, okna, předstupující zábradlí a příjezdy. | Úseky 52 a 53. Rozdělení vzoru mezi domy, skutečné výšky, sklon, zadní otvory a předěly pozemků jsou odhady. |
| 8. května | Dům 14546451 má jednu zelenou pavlač, samostatné sloupky a hlubší sokl ze zahrady. | Úseky 22 a 69. Přiřazení snímku konkrétní stavbě je méně jisté, příčný profil odvozený z terénu. |
| Nádraží a Sokolská | Opravené východní průčelí západního přístavku, sokl, větrání, mříže, dlažba, přemístěné lampy a stojany. U dveří ve směru ke kolejím jsou tři schody s madly. | Úseky 33–35. Kóta podesty a poloha mříží odhadnuty. Schody jsou součástí exteriéru s pevnou obálkou, dveře nevedou do interiéru. |
| Obecní dům | Přední křídlo 14548020 s předsazeným rizalitem, okrovými rámy, podélnou a příčnou střechou. | Úsek 33, K4 a ortofoto. Geometrie doplňuje původní statické jádro. Zůstává část dřívějšího objemu ve dvoře a potřebuje kontrolu průchodů a štítů. |
| Náměstí Emila Kolbena | Tři pole prostorového podloubí, patky, klenáky a profilované hrany čtyř jižních štítů. | Audit K1 a K2, ortofoto, stávající model. Přesné členění není z fotografie potvrzeno. K3 beze změny. |
| ZŠ a Sokolovna | Uchycení a obruby střešních polí, členění svodů, dvě skupiny šikmých stání. Lemování štítů a žlaby sálu. | K5–K7, ortofoto. Počet stání a drobné stavební detaily jsou odhad. Původní hmoty zůstávají. |
| Průmyslová, U Parku a Revoluční | Výplně a sloupky v původních otvorech mezi vjezdy, červená zeď pokračuje k rohu, stupňovaná zeď u chodníku. | Snímky 4–5, 13, 17 a 40 podle čísla úseku. Směr u parku podle dříve promítnuté hranice CP, odsazení od silnice a pokračování jsou odhady. V Průmyslové zůstává dříve odvozená linie plotů. |
| Náves | Opakovaně kontrolovaný zelený klín ponechán. | Úsek 41 a ortofoto. Úsek 42 neurčuje vzhled náměstí. |

![Školka před změnou](V083/school.jpg)
![Školka po změně](V084A/school.jpg)
![K Pískovně](V084A/row.jpg)
![Pohled na schody](V084A/steps.jpg)

## Kontrola geometrie a průjezdnosti

[Devět obvodů](pudorysy.csv) ve hře souhlasí po stejné transformaci s půdorysy RÚIAN. Kontrola se týká obrysu stěn u terénu. Výšky, vikýře a veškeré vystupující prvky se z půdorysu potvrdit nedají.

- [64 polí](oblasti.csv) zahrnuje 38 534 vzorků silničních os a 10 132 pěších vzorků. Krok na úseku je nejvýše metr. [126 neúspěšných testů](okraj.csv) zopakovala celá obálka se 231 body s vynecháním pouze vnějších bodů. Všechny prošly. V samotné hře hranice zůstává.
- Z 36 [vnitřních pěších bodů](pesi.csv) je jeden opravený po posunu lampy. Zbývá 19 bodů v pásmu výtahů, pět pod lávkou, dva v půdorysu Sokolovny u konce OSM schodů 375900329 a devět na hranách masky. U posledních devíti leží průchozí bod 15 až 30 cm stranou. Samotný boční bod nedokazuje souvislou bezbariérovou trasu. Osm dalších pěších bodů leží na hranici mapy. [Šest samostatných kontrolních průchodů](pruchody.csv) prošlo včetně odbočky na mostě. Testy bodů jsou doplněny chůzí ve hře.
- [Osm původních přesahů](prekazky.csv) zahrnovalo i vybavení na dlažbě. Dnes vychází [pět přesahů](soucasne-presahy.csv), lavička a čtyři stojany na zpevněné ploše u stanice. Jejich pozici lze obejít. Ve zkoušené regionální vrstvě nebyl vykreslen žádný procedurální kmen zasahující do testovaných zpevněných trojúhelníků. Ruční výsadba a původní statické centrum nejsou tímto testem pokryté.
- [67 výškových upozornění](vysky.csv) kleslo na 53. Ze zbývajících 40 leží na nezpevněných pěšinách ve východním svahu, devět v prostoru lávky či nástupů, tři na strmém přístupu u Sokolské a jedno u Vrbové. Prah je rozdíl nad 25 cm mezi po sobě jdoucími vzorky. Nejde automaticky o schod. U Sokolské a Vrbové je třeba prověřit skutečný profil. [Kontrola mostů, podjezdu a přejezdu](napojeni.csv) samostatně měří změnu výšky po nejvýše 10 cm ve směru pohybu. Světlou výšku tento test neměří.
- [Deset parkovacích ploch](parkoviste.csv) porovnává polygony OSM a trojúhelníky regionálního povrchu. Statický model centra, pozemní značky a individuální překryvy jsou mimo tuto metriku. Jižní a severní strana trati mají nově 1 081,6 a 490,1 m² zpevněného povrchu v polygonech mimo staré trojúhelníky. Odvozeno z ortofota, osy vozovek zůstaly zachované. Neznámé povrchy ostatních parkovišť nelze považovat za asfalt. Všechny soukromé dvory dosud nejsou klasifikované.

## Provoz a přenos

[22 simulovaných jízd](jizdy.csv) využívá původní fyziku hry a řízení od rozjezdu, celkem 1 862,8 m. Maximum příčného sklonu v Březové kleslo z 6,85 na 2,61 %, při zachování celkového klesání 4,06 m. Na Vráž se RMS změn podélného sklonu zvýšilo z 0,057 na 0,120 procentního bodu. Družstevní se vrátila k původním hodnotám. [Testy v Chrome](provoz.txt) zahrnují průjezd přes Hrdinů, osm jízd výtahy, chůzi, dva cykly 73 míst a vlak s urychleným jízdním řádem. Testy jízdy a chůze proběhly před posledním vizuálním doplněním parkovišť, které nemění fyziku.

[Měření výkonu](fps.csv) proběhlo na Intel HD Graphics 4600 v Chrome s WebGL2 při profilu Low a interním rozlišení 752 × 423. Dvakrát stejných šest kamer, adaptivní rozlišení vypnuto, ve druhém běhu obrácené pořadí verzí. Aritmetický průměr 12 výsledků byl 42,3 FPS u V0.8.3 a 40,2 FPS u V0.8.4A. V0.8.4A dosáhla 25,7 až 54,6 FPS. Součet počtů vykreslovacích volání za šest scén se zvýšil z 212 na 214. Největší rozdíl je u místa 26. Stabilních 60 FPS se nepodařilo dosáhnout. Měření nezahrnuje grafickou větev.

Export GLB obsahuje 118 komponent a 25 683 trojúhelníků. Nástroj kontroluje konečné hodnoty, orientaci normál a plochu UV proti ploše trojúhelníku. Počet uzlů není počet nových domů. Materiálové sloty jsou připravené pro další zpracování. Neproběhlo kompletní rozvinutí pro světelnou mapu ani import do UE.

Zkušební spojení používá beze změny grafický generátor 4f0e24b. V galerii je devět společných pohledů. Testy samostatné architektonické verze nelze vydávat za test všech režimů spojené verze.

Půdorysy RÚIAN, ortofoto, CP a výškové podklady © ČÚZK. Silnice, pěší trasy, parkoviště a doplňkové budovy © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Referenční fotografie zůstávají místní.
