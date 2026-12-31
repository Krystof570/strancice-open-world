# Strančice Online V0.9 RC

Offline verze spojuje architekturu baa24cf s grafikou 4f0e24b a navazuje na V0.8.3 z 4d96015. Větve codex/v084-visual-overhaul a codex/v084-photorealistic-world ukazovaly při integraci na stejný commit. Po zveřejnění větve codex/v085-world-integrity jsem začlenil ověřený audit 3c64bb3. Starší větve codex/visual-integration a work/visual-quality obsahují samostatné mapy pro Unreal V0.4. Jejich historii do webové verze neslučuji. Rozměr mapy je 2 016 × 2 016 m. Předlohou pro snímky před úpravou je již spojené sestavení obou větví V0.8.4.

[Galerie po stažení](index.html) · [Přehled objektů](objekty.csv) · [Sestavení a testy](../../Tools/Blender/Playable/v09/README.md) · [SHA-256](SHA256.txt)

## Architektura a obraz

U severní zatáčky Ke Školce vznikly tři modely podle půdorysů RÚIAN. Červenou krytinu prvního domu člení příčný štít. Druhý dům má valbu, střešní vikýř a vlastní rytmus oken. Třetí má prosklenou verandu. Dále je doplněno sedm polí světlého plotu, červená dlažba a skupina stromů. Plot používá dříve odvozenou polohu a zachovává otvory. U domu s verandou je přiřazení pravděpodobné. Přesná výška a tvar zakrytých částí všech tří staveb jsou odhady.

Modelování využilo 421 fotografií jako index lokalit. Detail vychází z vybraných záběrů a z dodatečně dekódovaných snímků originálů 0038 a 0043, zejména průjezdu Ke Školce mezi 446 a 460 sekundami přehrávání. Oba klipy používají různou snímkovou frekvenci. V místní galerii je 20 odkazů na anonymizované fotografie bez přenosu do ZIPu či GitHubu. U veřejných staveb se místní fotografie používají jen tam, kde zachycují odpovídající prvek. Náměstí a některé zadní fasády mají pouze ortofoto a půdorys.

Omítka, kámen, beton, cihla, keramická krytina, plech, lakované díly a sklo mají samostatnou odezvu na světlo. Textury a spáry používají metrické souřadnice. Osvětlení využívá odlišnou drsnost a odrazy, stínování i gradient mikroreliéfu. Geometrie povrchů se při dešti nemění. Nasvícení interiérů oken v noci je simulované. Fotky zobrazují blízkou perspektivu, herní dvojice mají totožnou kameru, čas, počasí, profil a rozlišení. Galerie zahrnuje 14 denních dvojic a další čtyři s mokrem, deštěm, nocí a profilem Ultra.

![Ke Školce v integrované verzi](rc/bend.jpg)
![Odraz a osvětlení při dešti](rc/bend-rain.jpg)

## World Integrity

Nástupy u náměstí mají přibližně 30 m² nové zpevněné plochy. Vrstva upravuje doložené přechody, přidává jižní spojku a upravuje hranu prvního nástupiště podle průjezdného obrysu soupravy. Východní železniční most má zábradlí na vnější straně dvojkolejného svršku. Vlak vykresluje průhledné sklo po neprůhledné skříni a pohyblivých dveřích. Opravena je i krytina Sokolovny a plášť autobusu. Dvě dříve zapracované opravy u stojanů a odbočky na Rudé armády jsou ve společném sestavení použité jednou. [Podklady a metodika V0.8.5](https://github.com/Krystof570/strancice-open-world/blob/3c64bb3da3cea9c87f3f1c33b56584e65c768d6e/docs/v085/testy.md)

Čištění odstranilo 1 507 nulových trojúhelníků, celkem 2 798 přesných duplicit a původní značení uvnitř určených ploch. Blízké statické povrchy a nové nájezdy používají stejný výškový podklad. Galerie obsahuje skutečný záběr opraveného přechodu i nástupiště.

![Nástup přechodu u náměstí](rc/zebra.jpg)

## Regrese

- [Silniční testy](jizdy.csv) využívají jízdní model hry. Všech 22 tras prošlo a výsledky na 1 862,8 m souhlasí s V0.8.4. Březová má maximální příčný sklon v testu 2,61 %.
- [Plošný audit](audit.csv) vzorkoval 38 534 bodů silnic a 10 132 pěších bodů. Stejná obálka auta prošla na všech vnitřních silničních vzorcích. 126 výsledků na okraji odpovídá přesahu vozidla mimo mapu. Zůstává 53 výškových upozornění a pět přesahů vybavení na dlažbě u stanice, shodně s V0.8.4A. [Původní kategorizace](../v084-architecture/README.md)
- [Průjezdný obrys](trat.csv) v 2 858 polohách soupravy a při 884 188 kandidátních testech na každý ze dvou LOD nevykázal průnik skříní. U [šesti dveří](dvere.csv) je boční odstup od hrany 15,7–20,1 cm a průchozí plocha dostupná. Nové ověření vychází z finálního webového souboru.
- [Nové plochy](geometrie.txt) ověřují 472 bodů zpevněného předprostoru mimo půdorysy a vozovku. Oba kontrolované vstupy prošly.
- [Testy v prohlížeči](provoz.txt) zahrnují chůzi, myš, mapu, čtyři výtahy v obou směrech, dva cykly 73 míst, přejezd Hrdinů, všech šest dveří vlaku, přesuny po interiéru, obrat a návrat z obou konců kolejí. Pro tento poslední test byl urychlen jízdní řád při zachování kroků simulace.
- [Pět profilů a počasí](profily.txt) prošlo bez hlášené chyby WebGL. Na High a Ultra se ověřilo i časové vyhlazování. Úspěšně se obnovil uložený profil a počasí.
- Veřejná i místní galerie byly načtené offline v Chromu. Kontrola ověřila všech 36 herních a 20 místních obrazových odkazů.

## Výkon

Grafické profily mají zachované rozlišení, dosah, stínové mapy i efekty. Stínový průchod vynechává dynamické skupiny ležící celé mimo objem světla. Počítá s krajními body skupin a rozsahem instancí, takže šetří práci bez plošného snížení kvality. Mimo stínový průchod se hranice skupin testují proti zornému poli kamery. Regionální geometrie se načítá v blocích 32 m a střed obce má dvě úrovně detailu. Opakované plotové a dopravní prvky používají stávající instancing. Automatické snižování detailů se ovládá přepínačem v nastavení. Na výkonných počítačích používá Ultra až 3 840 pixelů interní šířky a stínovou mapu až 4 096 pixelů. [Srovnávací měření](fps.csv) proběhlo na Intel HD Graphics 4600 v Chrome. V šesti stejných scénách při profilu Medium a interním rozlišení 1 152 × 648 byl průměr 13,8 FPS u spojené V0.8.4 a 14,6 FPS u V0.9 RC po začlenění World Integrity. Rozsah V0.9 RC je 7,7 až 20,2 FPS. Součet počtů vykreslovacích volání za šest scén je 403 před změnou a 402 po změně. Jde o jeden běh na každou verzi v oddělených relacích. Výkon na novější kartě a při rozlišení 4K čeká na měření.

## Zbývající ověření

[Podrobnější audit 441 sektorů](k-overeni.csv) ponechal 29 kandidátů, z toho 20 překážek na ose pěšiny a devět skupin výškových upozornění. Zbývá terénní ověření kandidátů včetně výškových přechodů v centru a rozlišit skutečné sklony lesních pěšin od nepřesností terénu. Další obytné ulice, zadní fasády, část soukromých oplocení a průmyslové plochy zatím používají dřívější úroveň detailu. Šest nejistých úseků zůstává v evidenci V0.8.4A. Nové modely nemají zaměřené výšky ani potvrzené zadní fasády. Kandidáty je také třeba ověřit na vedlejších kolejích mimo osobní jízdní trasu. V jednom herním pohledu je za novým přechodem vidět starší parkovací značení částečně v trávě. Z těchto důvodů zůstává označení RC.

Půdorysy, ortofoto, hranice parcel a výšková data © ČÚZK. Silnice, pěší trasy, parkoviště a doplňkové budovy © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
