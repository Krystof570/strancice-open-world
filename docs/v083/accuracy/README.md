# Sjednocená V0.8.3

Větev `codex/v083-world-accuracy` obsahuje obě původní větve 0.8.3 včetně `1a80fa4`, `d318261`, `f596a5b`, `39e68e3` a `9456715`. Hra je samostatné HTML pro Chrome nebo Edge s WebGL 2. [Postup sestavení](../../../Tools/Blender/Playable/v083/README.md).

![Příjezd k prvnímu nástupišti](approach.jpg)

## Jízdní zkoušky

- [22 tras ve fyzice hry](jizdy.csv) dosáhlo cíle po 1 862,8 m bez dynamického provozu. Každá trasa má nižší RMS změn podélného sklonu než v 0.8.2. Příčný sklon dosahuje v Březové 6,85 % a vyžaduje místní kontrolu.
- [Rozjezdy s provozem](auto_chrome.csv) proběhly v offline Chromu. Při prvním pokusu překonalo 11 z 12 rozjezdů 13 m. U přejezdu nastalo zastavení po 4,53 m, příčina není potvrzena. Opakování bez řízení vybočilo ze zatáčky. [Řízený průjezd](through83.txt) po projetí protijedoucího auta překonal obě koleje pod zvednutými závorami. Přímá vzdálenost mezi startem a cílem je 35,03 m a maximální odchylka od zvolené stopy 0,39 m.
- [Výtahy a lávka](walk83.txt) zahrnují obousměrnou jízdu všemi čtyřmi výtahy, chůzi po lávce a ulicemi, dvakrát všech 73 míst. Vícehodinová stabilita nebyla ověřena.
- [Výkon](vykon.csv) při 752 × 423 px na Intel HD 4600 v Low bez automatických změn kvality dosáhl v šesti scénách 23,5 až 49,3 FPS. Průměr průměrů je 38,4 FPS oproti 37,3 ve V0.8.2. Rozdíl je menší než variabilita opakovaných měření. Cíl 60 FPS zůstává otevřený. [Podmínky a měření](perf83.txt).

## Nástupiště a provoz

Stisk J nastaví odjezd na Mnichovice, K na Světice. E slouží k nástupu a výstupu, C k sezení, Q u schodů mění patro a G zkracuje čekání. S9 sdílí v obou směrech jedno nástupiště. Délka třívozové soupravy činí 79,2 m podle [Škoda Group](https://admin.skodagroup.com/wp-content/uploads/2021/06/City-Elefant-cz_en.pdf). Obraty jsou 44 m od okrajů dráhy. Střed jednotky projede mezi obraty 2 143,17 m. Průběh trati je řízený geometrií mapy. Nejde o simulaci skutečného zabezpečovacího zařízení.

[První](https://www.openstreetmap.org/way/367958157) a [druhé](https://www.openstreetmap.org/way/367958156) nástupiště mají podle OSM podélný rozsah v X 206,27 a 205,43 m. U X 930 mají ve hře šířku 6,68 a 5,57 m. První hrana je korigována vůči trati. Výška 550 mm nad kolejnicí je návrhová. Skutečné hrany a jejich výška nejsou zaměřeny. [Výpočty u dveří](nastupiste.csv) udávají mezeru 11,89 až 15,70 cm v modelu. [Kontrola uložené geometrie](clearance83.txt) neukázala žádný trojúhelník původní scény v kontrolovaném pásu stojící soupravy. Tento test nepokrývá veškeré dynamické objekty. [Průchod vlaku](ride83.txt) používá nastavení výchozí pozice u dveří, ovládání klávesami a vícenásobný krok simulace při jízdě. [Test při čtyřech časových krocích](train-83.txt).

![Patro](patro.jpg)
![Přejezd](prejezd.jpg)

## Kontrolní pole

[Mapa](mapa.svg) má 8 × 8 polí o straně 252 m. Zelená označuje hlavní zásahy, oranžová otevřené podněty. [Oblasti](oblasti.csv) shrnují počty vzorků podle pole. [Evidence](problemy.csv) udává lokální metry X na východ a Z na jih, závažnost a výsledek. Kontrola celé šířky vozu po nejvýše 1 m rozlišuje kolizní masky a orientované obdélníky. V Uličce a u školky byla upravena stopa mezi překážkami, na náměstí se posunuly sloupky s kolizní maskou. Počet nevyhovujících vnitřních vzorků klesl z 16 na 0. Zůstává 126 okrajových vzorků auta.

K prověření zbývá 36 vnitřních bodů pěších os, 8 přesahů obálek pevných prvků a 67 výškových upozornění na pěších cestách a polní cestě. Část pěších bodů leží na lávce nebo u výtahů, kde rovinná kontrola nerozlišuje patra. Další podnět je první zastavení u přejezdu. Vizuální porovnání tvoří 29 dvojic míst ve vydaném balíčku, automatickou kontrolu doplňuje samostatný pohled z každého pole. Každý snímek zachycuje jen výsek území.

[76 katalogizovaných úseků](lokality.csv) zachovává počty všech 421 snímků i šest nejistých identifikací. V této iteraci byly znovu prohlédnuty vybrané série. Směry hran u červené zdi U Parku a u živého plotu v 8. května vycházejí z [ČÚZK INSPIRE CP](https://services.cuzk.gov.cz/doc/inspire-cp-download.pdf). Odsazení, průchody a přiřazení zelených galerií k domu jsou odhady. V ostatních ulicích jsou modulární ploty odvozené od mapových os s kontrolou kolizí. Soukromé záznamy a panoramata nejsou publikovány.

![U Parku](park.jpg)
![8. května](fence.jpg)
![Podjezd](d1.jpg)
![Most](bore.jpg)

SHA-256 HTML z místního sestavení je `831c1a97cfc4cb531252da25ab952f1781e5d137042e5b6440c5a4da28adb01e`. Časová razítka komprese mohou změnit kontrolní součet při dalším sestavení.
