# Ověření a hodnocení povrchů V0.8.6

## Vizuální hodnocení

Stupnice 1–10 je součtem pěti kritérií po nejvýše dvou bodech. Hodnotí se obrys proti dostupnému podkladu, spojitost obslužných a pěších ploch, výškové napojení, rozpoznatelnost povrchů a úplnost ověření. Nula v kritériu znamená chybějící nebo výrazně chybný výsledek, jeden bod částečnou shodu, dva body shodu na dostupných měřitelných skutečnostech. Chybějící detail z úrovně ulice omezuje součet. Čísla vyjadřují posouzení z protokolu a záběrů. Přesná měření obrub a aktuálního stavu potřebují místní referenci.

| Oblast | V0.8.5 | V0.8.6 | Důkaz a zbývající nejistota |
|---|---:|---:|---|
| Nádraží a oba P+R | 5 (1+1+1+1+1) | 8 (2+2+2+1+1) | `stanice-vstup` ukazuje travnatý pás mezi vozovkou a dlažbou před stanicí ve starší verzi. V částech `p-r-sever` a `p-r-jih` jsou po úpravě souvislé plochy v odměřeném obvodu. Celá skupina eviduje přibližně 3 190 m² navíc v polygonální vrstvě. Podoba čar severního parkoviště a detail odvodnění zůstávají otevřené. |
| Náměstí a centrum | 6 (1+1+2+1+1) | 8 (2+2+2+1+1) | `namesti-horni` ukazuje zpevněný parkovací pás s vymezeným ostrůvkem. `namesti-stred` ukazuje celý obvod a kontrolované napojení podloubí. V centru se doplnilo přibližně 1 463 m² polygonálního pokrytí včetně menších ploch na Sokolské. Druh dlažby v zakrytých částech a stupně u Vrbové vyžadují snímek z chůze. |
| Základní škola | 5 (1+1+1+1+1) | 8 (2+2+2+1+1) | V `skola-predprostor` je vidět souvislý zpevněný vjezd a chodník. `skola-prijezd` umožňuje porovnat styk vozovky, pěší plochy a parkování. Pokrytí označených školních ploch vzrostlo přibližně o 602 m². Východní část malého dvora má nižší jistotu. |
| Ostatní části mapy | 5 (1+1+1+1+1) | 6 (1+2+1+1+1) | `mimo-most` a `mimo-hrdinu` dokládají zachované oddělené úrovně a stávající přechod. Mimo prioritní oblasti se u parkovišť podle GIS přidalo přibližně 1 987 m² a podél označených tras v síti chodníků dalších 328 m². Přesná šířka a povrch na většině úseků mimo dostupný snímek zůstávají nejisté. |

Plochy jsou přírůstky polygonální vrstvy po odpočtu jejího původního pokrytí. Předchozí dosud viditelné díly modelu nebyly vždy součástí polygonální vrstvy. Přímý pohled na to, co se změnilo ve vykreslení, dávají obrázky a volitelně ortofoto. Půdorysné výměry se počítají v metrech.

## Kontrolovaný rozsah a metodika

- Sektory o straně 100 m pokrývají celých 2 016 × 2 016 m. V krajních sektorech se započítává pouze plocha uvnitř mapy. CSV obsahuje měřenou výměru, počet geometrických vzorků a kontroly přístupů.
- Automatický test sestavuje skutečnou herní geometrii bez GPU. Srovná výměru všech viditelných trojúhelníků se sjednocenou plochou zkompilovaných polygonů. Vzorkuje rozdíl výšky trojúhelníku a kolize. Chráněná hodnota mostu nebo nástupiště je samostatná výšková vrstva.
- Regresní testy z V0.8.5 kontrolují půdorysné překážky, navazování pěších a silničních os, obálku vozů, podélné vedení a dveře. Podzemí, most a výtah mají samostatnou logiku. Průchodnost na jejich reálné úrovni vyžaduje praktickou zkoušku.
- Srovnávač používá 39 skutečných párů z kamery WebGL ve stejné světelné situaci a se shodnou polohou i směrem. Mezi nimi je 12 pohledů chodce, 10 z kabiny a 17 shora. Záběry mimo hlavní upravené oblasti slouží též jako kontrola zachovaných ploch.
- Grafické profily sdílí stejné půdorysy, kolize a údaje o výškách. Profil mění zobrazovací rozsah, detail okolí a efekty. Testy vykreslení používají Chromium a softwarový SwiftShader. Výkon na fyzických grafických kartách z nich nelze určit.

## Strojový výstup

- [441 sektorů](testy/sektory.csv)
- [Strojové výsledky](testy/vysledky.json)
- [Jednotlivé kandidáty ke kontrole](testy/kontrola-trasy.csv)
- [Revize původních 31 upozornění](testy/kontrola-31.csv)
- [Podklady k doplnění](reference.md)
