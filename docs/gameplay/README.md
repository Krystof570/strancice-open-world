# Strančice Online · Život v obci

Offline verze na základu V0.9.4 Performance. V Menu vyber Hrát. V dolní nabídce jsou **Potraviny na Revoluční**, **Čekárna · vstup** a **Potraviny · příjezd**. E použije předmět v dosahu, P otevře batoh, B košík v interiéru a O deník zakázek. Interiéry jsou herní odhad. Půdorysy, dopravní trasy a venkovní kolize se přebírají beze změny ze základní sestavy.

## Hraní

- V Potravinách u regálu vezmi zboží klávesou E. Košík drží nezaplacené položky. U pokladny můžeš upravit obsah, zaplatit a otevřít účtenku. Zboží se do batohu zapíše spolu s odečtením částky a skladových zásob. Kiosek prodává menší sortiment. V čekárně funguje občerstvení s jeho sortimentem, vlastní výdej z police a pokladna. Vstup do čekárny je volný i během zavřeného občerstvení. V prodejně hra kontroluje otevření u vstupu a při placení. Vyjít ven lze kdykoli.
- V batohu můžeš jíst nebo pít. Přiřazené potraviny používají klávesy 1–3. Kapacita nového batohu je 24 kusů s limitem 12 kusů jednoho druhu. Dvě zakázky odemknou 36 míst. Starý větší batoh se při přechodu zachová. Úschovní skříňka v čekárně umožňuje vkládat a vyjímat položky po kusech.
- U služeb v čekárně přijmi rozvoz zásilky nebo úklid. Po přijetí každá zakázka ukazuje další krok v deníku. Odevzdej zásilku u pokladní v potravinách. Při úklidu skutečně projdi čekárnu, seber tři papírky a dokončení potvrď u služeb. Po první odměně se u pokladní zpřístupní doplnění zásob. Vyzvedni přepravku v zadní části prodejny, přenes ji k regálu s občerstvením a práci odevzdej. Tyto tři zakázky lze splnit jednou za uloženou hru. Odměny jsou 85 Kč, 55 Kč a 70 Kč.
- T přistaví auto, pokud je v dosahu vhodný volný bod. Funguje i v příjezdovém pásu obchodního areálu. E ovládá nastupování a vystupování. W a S ovládají plyn, brzdu a zpátečku, A a D směr, mezerník ruční brzdu. L zapne světla, Z a X levý a pravý blinkr, H výstražná světla a C změní kameru. Brzdová světla reagují na brzdění. Původní řízení zachovává fyzikální kroky do 1/120 s. Zvuk motoru reaguje na rychlost a plyn.
- Stůj u dveří zastaveného autobusu a stiskni E. E při otevřených dveřích na zastávce umožní výstup na volné místo. Jízda používá již existující lokální trasy a čekání vozidel. V náhledu při jízdě je vidět svět vpředu z místa cestujícího. Samostatný autobusový interiér ani přepravní tarif zatím nejsou hotové. CityElefant zachovává původní nástup pomocí E a přípravu jízdy pomocí J nebo K. Výtahy fungují kontextově klávesou E i původním V.
- V Menu lze upravit čtyři kategorie hlasitosti, grafiku a automatické ukládání. Uložení uchovává peníze, stav zásob, batoh, skříňku, účtenku, zakázky, místo v interiéru, vůz a herní čas i nastavení. Poloha a orientace auta se obnoví v klidu. Uložení probíhá mimo jízdu veřejným spojem, nadhled a přechod dveřmi. Automatické uložení se aktualizuje přibližně po 30 sekundách aktivního času, když je bezpečné zapsat změny. Má samostatné tlačítko pro načtení.
- M otevře původní mapu mapových míst. Stávající minimapa a tachometr zůstávají venku. V interiéru se nabídka míst skryje, E zobrazí jedinou akci pro zaměřený předmět. V budově lze sedět a vstát u lavic. Při pobytu v místnosti běží herní hodiny i S9. Blízká uliční simulace čeká na návrat hráče ven.

## Stav a ověření

Dokončené systémy pokrývají oba interiéry, vstupy, kolize, košík, platbu, batoh, skříňku, úkoly, herní peníze, nástup do autobusu a oddělené kategorie zvuků. Pokročilejší fyzika vozu, autobusový interiér a další veřejné budovy zůstávají otevřené. Vydání je singleplayer. Uložení se validuje před obnovou a chrání běžné operace před duplikací nebo záporným rozpočtem. Místní úložiště prohlížeče zůstává pod kontrolou hráče a neslouží jako autoritativní stav síťové hry. Starší záznamy V094 a V077 se čtou na stejném originu, pokud chybí novější uložení.

Testy probíhají v Chromiu se softwarovým vykreslováním. Při přímém otevření souboru v jiném prohlížeči nebo profilu má aplikace jiné místní úložiště. Jestliže prohlížeč omezuje místní ukládání z disku, statický server na loopbacku dává záznamu stabilní origin. Síť mimo loopback není k hraní potřeba.

Podrobné [výsledky testů](TESTS.md) a jejich výpisy jsou přiložené.

## Reprodukce

Z kořene repozitáře po sestavení Strancice_Performance.html. Scénář používá skutečné klávesy, pohyb a běžné uživatelské ovládání. Testovací sonda nastavuje směr pohledu, kontroluje stav a v odděleném testu autobusu zkracuje čekání před zahájením jízdy. Do vydaného HTML se nezapisuje.

```sh
P=Tools/Blender/Playable/gameplay
R=Saved/Review
D=docs/gameplay
python "$P/build.py" "$R/Strancice_Performance.html" "$R/Strancice_Gameplay.html"
node "$P/model-test.cjs" "$R/Strancice_Gameplay.html"
python "$P/play.py" "$R/Strancice_Gameplay.html" "$D" --mode full
python "$P/play.py" "$R/Strancice_Gameplay.html" "$D" --mode transport
python "$P/play.py" "$R/Strancice_Gameplay.html" "$D" --mode save
python "$P/play.py" "$R/Strancice_Gameplay.html" "$D" --mode jobs
python "$P/soak.py" "$R/Strancice_Gameplay.html" "$D/stability.json"
python "$P/package.py" "$R/Strancice_Performance.html" "$R/Strancice_Gameplay.html" "$R"
```

[Licence nových podkladů](ASSETS.md) · [Převzetí do hlavní větve](INTEGRATION.md)
