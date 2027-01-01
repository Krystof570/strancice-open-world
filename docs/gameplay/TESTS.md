# Kontroly hratelnosti

## Automatizovaný průchod hrou

Výchozí V094 Performance v Chromiu prošla před úpravou ovládáním, nástupem a rozjezdem S9, nákupem, šesti obnovami uložené polohy, změnami profilů a řízenou ztrátou WebGL. Nové ověření spouští vlastní hratelnou sestavu s testovací sondou přidávající odečet stavu a nastavení směru kamery.

| Scénář | Výsledný stav |
|---|---|
| Příjezd k potravinám | Na parkovišti byl spuštěn vůz v poloze 308,50 / 1 199,54 m, zapnula se světla a výstražná signalizace. Vůz vlastní jízdou dojel k 323,14 m, zabrzdil a hráč vystoupil. |
| Nákup a použití | Hráč pěšky přešel od auta do prodejny. Odebral jablko z regálu. Zůstatek se změnil z 300 na 290 Kč teprve na pokladně. Účtenka měla jeden řádek za 10 Kč. Zboží šlo použít z batohu. Změna času na 23.00 zablokovala nový vstup do prodejny. |
| Práce, kontrolní uložení a restart | Zakázka na úklid byla přijata u služeb. Hra uložila stav s jedním sebraným papírkem a po restartu jej obnovila na stejném místě. Po celé zakázce připsala 55 Kč. Po druhém načtení měla hra 345 Kč a úkol mezi dokončenými. |
| Automatické uložení a migrace | Test vynutil uplynutí intervalu uložení a znovu načetl pozici v prodejně. Poškozené hodnoty peněz, polohy a zakázky byly odmítnuté. V původním klíči V094 se zachovalo všech 60 kusů z původního plného batohu. |
| Rozvoz a zásoby | Zásilka byla předána u pokladní. Hráč si poté vyzvedl přepravku, doplnil správný regál a odevzdal práci. Obě odměny zvýšily zůstatek z 300 na 455 Kč a odemkly kapacitu 36 kusů. |
| Autobus, výtah a S9 | Zkouška nastavila výchozí autobus na zastávku u obchodů. Hráč nastoupil klávesou E. Autobus projel původní trasu se zrychlenými simulačními kroky a hráč vystoupil u školy. Pak výtahem vyjel z ulice na lávku, nastoupil do S9 a souprava se rozjela. |

[Prodejna](prodejna.jpg) · [Účtenka](uctenka.jpg) · [Čekárna](cekarna.jpg) · [Dokončená zakázka](zakazka.jpg)

## Opakovaný běh bez zásahů do herního kódu

[Protokol stability](stability.json) zachycuje 19 cyklů za 86,66 sekundy mezi návštěvami dvou budov. Prošly všechny grafické profily, změna na úzké okno, zobrazení batohu, ukládání a znovunačtení v budovách, otáčení myší a otevření východu. Mezi prvním a posledním cyklem měl prohlížeč přesně 1 000 evidovaných WebGL bufferů a 20 860 724 B jejich alokací. Špička byla 21 585 136 B. V kontrolovaném běhu je evidováno nula chyb z konzole nebo JavaScriptu. Jde o krátký zátěžový vzorek. Skutečná VRAM a několikahodinové hraní nebyly měřené.

Druhý [protokol](v095-fixture.json) spouští stejnou zkoušku na kombinaci runtime V095, výkonového adaptéru a předchozí mapy. Pět profilů a první úplný cyklus prošly za 9,98 sekundy bez chyb. Plná V095 s novými DTM daty nebyla sestavena. Podrobnosti jsou v INTEGRATION.md.

## Regresní modely

- [Ekonomika a kolize místností](model.txt) ověřují atomické nákupy, uzavřenou provozovnu, limity, účtenku, přesuny předmětů, odemčení další práce, odevzdání a výhled na předmět v místnosti.
- [Jízdní model S9](train.txt) ověřil oba směry a všechny časové konfigurace z V094. [Samostatná zkouška](contact.txt) kontroluje sběrač a výměnu cestujících.
- [22 tras auta](driving.txt) má stejný výsledek jako ve výchozí Performance sestavě.
- [Pěší trasy a výtahy](world.txt) otestovaly čtyři výtahy v obou směrech a detaily 29 budov. Geometrie a kolizní mřížka se porovnávají bajtově se základní hrou.
