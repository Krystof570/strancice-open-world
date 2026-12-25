# Škola Emila Kolbena a Pivovarská

![Pohled přes plot ke žluté stěně tělocvičny](Previews/Telocvicna_After.jpg)

Při kontrole z Revoluční a Pivovarské se ukázalo, že původní model přiřadil žlutou stěnu sousednímu křídlu. Nová hala má z Revoluční světlé čelo bez oken, k cestě modré panely a k parkovišti žlutou stěnu s horním prosklením. Všechny snímky v tabulce pocházejí z Blenderu.

| Pohled | Před úpravou | Po úpravě |
|---|---|---|
| Škola od Revoluční | [Branka](Previews/Branka_Before.jpg) | [Branka, pletivo a živý plot](Previews/Branka_After.jpg) |
| Boční stěna | [Původní okna](Previews/Telocvicna_Before.jpg) | [Žluté panely](Previews/Telocvicna_After.jpg) |
| Odbočení | [Křižovatka](Previews/Krizovatka_Before.jpg) | [Dlažba a značení](Previews/Krizovatka_After.jpg) |
| Směr ke vstupu | [Před budovou](Previews/Chodnik_Before.jpg) | [Pěší cesta](Previews/Chodnik_After.jpg) |
| Přístavba | [Staré umístění žluté stěny](Previews/Kridlo_Before.jpg) | [Prosklená křídla](Previews/Kridlo_After.jpg) |
| Střechy | [Původní hmota](Previews/Strechy_Before.jpg) | [Tři části a fotovoltaika](Previews/Strechy_After.jpg) |

## Co zůstalo zachováno

Z půdorysu RÚIAN 14545942 vznikly tři části, celkem 2 172,8 m². Šikmá střecha a geometrie staršího západního křídla vycházejí z výřezu stávajícího modelu. Hala a přístavba mají samostatně modelované ploché střechy. Sjednocení všech tří částí se ve výpočtu liší od zdrojového obrysu o méně než 0,00001 m². Toto číslo vyjadřuje numerickou shodu v projektu. Geodetickou přesnost skutečných zdí, výšek ani umístění vstupu z něj nelze určit.

V této vrstvě je 71 viditelných modelových objektů, 133 instancí zeleně a šest kamer. Původních 34 objektů zůstalo ve scéně skrytých včetně provizorních truhlíků. U branky je mezera pro pohyb kamery. Ukázka používá 228 modelovaných solárních modulů. Skutečné počty, přesné výšky a zadní strany budov zůstávají k ověření. Předchozí školní fotografie v galerii prvního průchodu mají historický význam.

[Reference a omezení](../../REFERENCE_AUDIT.md) · [Plán](plan.json) · [Výpis scény](build.json) · [Kontrola povrchu](check.json) · [Ověření snímků](renders.json) · [Zpětné načtení školních souborů](roundtrip.json)

## Procházka ve webovém prohlížeči

Tlačítko **Mapa** nebo klávesa **M** pozastaví procházku. Cíl lze vybrat v nabídce nebo kliknutím na bod v mapě. Uložit lze polohu na zemi, směr, cíl a grafický režim do tohoto prohlížeče. **Načíst** obnoví uložený stav a **Pokračovat** nebo **Esc** mapu zavře. Vzdálenost k cíli se měří vzdušnou čarou.

[Generátor](../../Tools/Blender/Walk) vybere přibližně 426 × 411 m kolem školy, nádraží, náměstí a rybníka. Hranice pro pohyb jsou odsazeny dovnitř. Soubor funguje offline v prohlížeči s WebGL 2 a podporou dekomprese gzip přes DecompressionStream. Umožňuje přepnout deset stanovišť, ovládat směr tažením a chodit klávesami W A S D, šipkami nebo dotykovým ovladačem. Nadhled nabízí změnu výšky kolečkem, dvěma prsty nebo Q a E. R obnoví pohled.

![Pohled přes náměstí v offline prohlídce](Previews/Prochazka.jpg)

Na slabším počítači nebo telefonu stiskni tlačítko s baterií. Sníží se rozlišení, dohled i rozlišení stínů. Dalším stisknutím vrátíš plnou kvalitu. V pohledu **Škola od Revoluční** lze po obnovení klávesou R projít brankou přímo dopředu pomocí W.

Webový model má [207 prostorových dílů](walk.json). Pro každý díl zná prohlížeč prostorové meze všech jeho vrcholů. Vyřazuje části mimo zorné pole i za hranicí dohledu. Materiály a vegetace jsou zjednodušené. Kamera sleduje terén a vybrané pochůzné plochy včetně schodů na náměstí podle výškového rastru s krokem 0,5 m.

[Kontrola pohybu](walk_check.json) čte přímo data zabalená v HTML. Mřížka překážek po 12,5 cm kombinuje 141 půdorysů budov, vodní plochy OSM, průměty vybraných plotů, zdí, vozidel a vybavení i 276 zjednodušených kmenů. Kontrola propojení stanovišť se týká volných buněk v modelu. Nezaručuje legální přístup v terénu ani průjezdnost pro auta. Drobné překážky, část zeleně a zábradlí zůstávají průchozí. V prohlídce neběží simulace života, řízení auta ani fyzika Unreal Enginu.

## Ověření a import

[Postup sestavení](../../DIGITAL_TWIN_HANDOFF.md) · [Manifest školy](../../Assets/Source/DigitalTwin/School/exports.json) · [Výsledky všech 32 přenosových souborů](interchange.json)

Škola nahrazuje celou viditelnou sestavu 14545942, tedy i znovu použité západní křídlo. Vstup a ulice tvoří samostatné skupiny. Při integraci do plného světa musí zmizet stará žlutá výplň, původní nápis a staré čáry parkování dříve, než se nové povrchy aktivují. Přesný seznam skrytých původních částí uvádí `hidden` v evidenci. V enginu je třeba zkontrolovat mapování těchto částí na spojené sítě.
