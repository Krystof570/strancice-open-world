# V0.6 a V0.6.1 Simulace života

Životní scénáře jsou součástí široké mapy `L_Strancice_CompleteWorld`. Modely, konfigurace a veřejné kotvy pocházejí z `claude/real-strancice`. Skutečná jsou veřejná místa a jejich geografické ukotvení. Dispozice místností, domácnosti, osoby, ceny, jízdní oprávnění a policejní následky jsou fiktivní herní údaje. Přesnost prahů a okolního povrchu vyžaduje kontrolu v mapě. [Podklady](CLAUDE_HANDOFF.md)

## První průchod ve Windows

Sestav nejprve editorový i herní cíl, ověř lehké centrum a spusť plnou mapu z Win64 balíku. V programu zvol **Nová hra → Student · 15 let**. Očekávaný výsledek odvozený ze zdrojů je níže. Zaznamenej skutečné pozorování u každého kroku. [Sestavení](BUILD_WINDOWS.md)

1. Hráč začíná v pondělí v 07:50 uvnitř pokoje s 300 Kč. Podívej se na kolizi podlahy, osvětlení, otáčení a průchod nábytkem. `E` u východu přesune hráče na venkovní povrch u domu. Ověř, že nedopadne na střechu nebo do uzavřeného půdorysu.
2. Telefon otevři pomocí `P`. Ukazuje směr a vzdálenost k cíli. Dojdi k ZŠ Emila Kolbena, stiskni `E` u vstupu a zkus `E` u učebního místa. Hodina má posunout čas a zapsat dnešní docházku. Další stisk může absolvovat další hodinu. Ven se vrátíš pomocí `E` u dveří.
3. Dojdi k Potravinám BALA. Uvnitř stiskni `E` u pokladny během herní otevírací doby. Zůstatek má klesnout na 296 Kč a do telefonu se má přidat rohlík. Při kontrole inventáře ho nech nesnědený až do načtení.
4. Vrať se domů do 21:30. Zkontroluj reakci a v telefonu vztah rodičů. V samostatném pokusu přijď po půlnoci téhož pobytu venku. Telefon má ukázat pozdní příchod a pokles důvěry. Pro tento pokus můžeš EXE předat `-LifeMinuteRate=5`. Výchozí rychlost je jedna herní minuta za sekundu skutečné hry.
5. Z pauzy vyber **Uložit život**, ukonči aplikaci a po novém spuštění zvol **Pokračovat v uložené hře**. Porovnej pokoj či polohu venku, čas, peníze, rohlík, docházku a důvěru s hodnotami před ukončením.

V0.6 má jeden společný uložený život. Výběr nového scénáře vyžaduje potvrzení druhým výběrem, pokud uložený život existuje. Pauza a telefon pozastavují běh hry. Lehká mapa centra je samostatná kontrola pohybu, řízení a výkonu. Plnou mapu lze spustit s `-NoLife` a pilot chodců a dopravy lze vypnout s `-NoLivingWorld`.

## Další kontroly a rozsah

- Dospělý má začínat v bytě. Ověř výchozí směnu na skutečném místě, částku k výplatě, změnu práce, konec vztahu a jednorázové přestěhování. Nový byt znovu používá připravenou fiktivní místnost. Free Life má běžný start a možnost příjezdu od nádraží.
- Ověř návrat ze všech sedmi místností, obsazenost kolem dveří a uvolnění komponent po odchodu. Při novém importu zkontroluj materiály a scénu náměstí Emila Kolbena. Změnu grafického režimu zkus i během mlhy a v noci.
- Na Lípe proveď čelní a boční náraz, zkontroluj deformaci a stav dílů, odpojení světlometů, poškození skla a změnu jízdy. Ulož, znovu načti a přijeď k autoservisu. Oprava má stát částku odpovídající uloženému poškození a druhá oprava bez nového nárazu nemá účtovat peníze.
- U studenta zkus jízdu mimo dohled, pak viditelný průjezd u kontrolního bodu na náměstí. Výzva se aktivuje po pozorování a zastavení na dohled má spustit herní kontrolu a rodičovskou reakci. Mobilní hlídky a pronásledování zůstávají otevřené.
- Herní telefon sdružuje existující stav a ukazuje přímý směr k úkolu. Samostatná mapová navigace s trasou a aplikace veřejné dopravy jsou otevřené. Počasí ve V0.6.1 přidává zvuk deště a bouřky. Vizuální srážky a změna přilnavosti podle počasí jsou otevřené.

## Nové vozy, kola a prohlídky V0.6.1

- Přistoupením k zaparkované Lípě zpřístupníš v telefonu **Přistavit vůz**. Na stávajícím parkovacím místě se použije zvolený model. Při výměně auta zůstává stav jednotlivých modelů samostatný. `F` nastupuje a vystupuje, `E` u dveří provede jejich pohyb. Zkus také výhled řidiče. Přesné usazení postavy na sedadle a ruku u kliky ověř v editoru.
- Městské kolo používá bod u okraje náměstí a horské bod u nádraží. `F` nasedá a sesedá, `W` šlape, `S` brzdí a `A/D` zatáčí. Kola jsou přístupná i studentovi. Animují se oba ráfky, řízení a kliky. Při uložení se zaznamená poloha hráče a při načtení se pokračuje pěšky.
- Dva body u nádraží otevřou prohlídku stojícího Pomezí nebo Vltavy klávesou `E`. U Vltavy další interakce projde všechny tři vozy a poté vrátí hráče k nádraží. Uložená hra použije polohu před nástupem. Prohlídky jsou oddělené od kolejiště. Mapové podklady určují polohu zastávek. Průjezdný profil a výšky nástupiště vyžadují další ověření. Jízda autobusů a vlaků a jejich jízdní řády jsou otevřené.

## Kontroly dostupné bez Unreal Enginu

```bash
python3 Tools/LifeSim/run_scenarios.py
blender -b --factory-startup --python-exit-code 1 --python Tools/Unreal/export_life_assets.py -- --out /tmp/strancice-life
python3 Tools/Tests/test_life_content.py --staged /tmp/strancice-life
g++ -std=c++17 -Wall -Wextra -Werror -pedantic \
  -I Unreal/Source/StranciceOpenWorld/Private/Life \
  Tools/Tests/life_rules_test.cpp Unreal/Source/StranciceOpenWorld/Private/Life/LifeRules.cpp \
  -o /tmp/strancice-life-rules
/tmp/strancice-life-rules
```

Referenční scénáře používají stejné vstupní soubory jako hra. Ukládání v Unreal Enginu, interakce s objekty a fyzikální průchod se ověřují v mapě a na Win64 distribuci. [Zpráva o testování](TEST_REPORT.md)
