# Ověření webové sestavy V0.8.4

Testovací prostředí má dvě virtuální CPU a Chromium nad ANGLE / Vulkan SwiftShader. V tomto prostředí se vykresluje softwarově a snímky mohou trvat sekundy. Výsledky dokládají provedení testovacích scén. Plynulost na fyzických GPU, paměťové limity starých zařízení a běh na Windows vyžadují měření na cílovém počítači.

## Shoda s V0.8.3

- **[Původní datové bloky](testy/data.txt)** jsou při porovnání spec, grid a vstupních dat vlakové jednotky přesně stejné. Obsahují 240 dlaždic, 1 338 záznamů půdorysů regionu, 2 056 panelů zahrad, 4 výtahy, 8 vodních polygonů a 10 linií železnice o součtu délek 7 145,0 m včetně souběžných kolejí. Nejde o délku jedné cesty.
- **[Auto](testy/auto.txt)** dojelo ve všech 22 zkušebních trasách, dohromady 1 862,8 m v každé verzi. V logu následují po názvu ulice ujeté metry, RMS změny podélného sklonu V083 a V084, maximální příčný sklon v procentech a oba výsledky. RMS se shodují v přesnosti výpisu. Automat řídí vozidlo přes původní model pohybu, v tomto testu bez jiných aut v cestě.
- **[Vlak](testy/vlak.txt)** absolvoval čtyři simulace délky 465 s při 20, 30, 60 krocích za sekundu a proměnlivém kroku. V každé došlo ke dvěma obratům a dvěma návratům. Dveře byly při pohybu zavřené. Maximální vypočtený rozdíl ve vzorkovaných polohách náprav byl pod 0,13 mm. Jde o shodu s herní křivkou, nikoli o přesnost ve skutečné geodézii.
- Kontrola pokrývá vybrané herní scénáře a úplnou shodu vstupních bloků. Každý jednotlivý plot, strom, lampu ani interakci všech NPC s hráčem při rozličném počasí netestuje.

## Ovládání v prohlížeči

[Průchod ovládáním](testy/ovladani.txt) na profilu Ultra Low zahrnul uložení a obnovu stavu Po dešti v 16.30, chůzi, myš, výběr cíle na mapě, řízení v Průmyslové, změnu kamery, ruční brzdu, výstup a obě jízdy výtahem. Na stanici následoval nástup, výstup, druhý nástup, sezení, schodiště nahoru a dolů, přechod do sousedního vozu a odjezd. Pokus vystoupit za jízdy ponechal hráče ve vlaku. Kontrolní průchod skončil bez chyb JavaScriptu a WebGL.

Pro tento delší test browser.py omezuje počet vykreslených snímků a zrychluje naplnění fronty dlaždic. Nemění fyziku, ovládání ani jízdní řád. Čítač FPS z tohoto průchodu nelze použít jako benchmark. Snímky ovládání pocházejí z tohoto testu před přidáním reprojekce. Test smoke.py načetl neupravené HTML po opravě RGB8, před poslední úpravou hustoty mlhy.

## Grafické profily a oprava chyby

Spravovaná instance Chromia blokuje navigaci na file URL. Hra se proto ověřovala s lokálním dokumentem poskytnutým z paměti nebo z dočasné adresy 127.0.0.1. Po načtení jsou přístupy do sítě zakázané. Veřejná kopie ani žádné připojení ke službám třetích stran nejsou pro běh potřeba.

První kontrola High a Ultra odhalila chybu 1282 při kopii předchozí barvy z neprůhledného canvasu. [Izolovaná zkouška formátu](testy/format.txt) obsahuje záměrně neplatný pár jako negativní kontrolu. Trojice udávají průhlednost canvasu, volbu cíle RGBA a stav getError. Změna historie na RGB8 odstranila neplatnou kombinaci. V [kontrole sestavy](testy/profily.txt) prošlo všech pět profilů. High i Ultra aktivovaly mezibuffer HDR a opakované promítnutí historie. Ultra použila hlavní stínovou mapu 4 096 px. Všech pět úrovní bylo při této zkoušce zobrazeno v malém okně 512 × 360. Zkouška ve 4K nebyla provedena.

## Vizuální audit

[36 lokalit](kamery.txt) má protějšek v obou složkách pred a po. Vstupy kamer včetně výšky a sklonu, hashe a průměrná absolutní změna hodnot obrazových kanálů jsou v [tabulce](testy/kamery.csv). Číselný rozdíl zajišťuje kontrolu proti omylem zkopírovanému snímku. Neměří věrnost reálnému místu. Snímky vznikly v původním renderovacím průchodu s pevnou kamerou po dokončení načtení, bez HUD a bez retuše. Čas a oblačnost se ve V0.8.3 neovládaly, takže světlo v obou záběrech není identické.

Porovnání v Medium vzniklo se sestavou, která se od poslední liší formátem pomocné historie a nastavením mlhy. Medium nepoužívá historii a v obou sadách byl vypnutý režim mlhy. Přímé ukázky počasí vznikly po opravě historie. V původní ranní mlze u školy zůstávaly téměř jen obrysy. V poslední sestavě se hustota mlhy snížila a zastínění vzdálených hran se tlumí. Tuto změnu ukazují dva nové snímky v mlze. Tři největší zbývající vizuální problémy jsou schématická okna a vstupy mimo centrum, hranaté siluety blízkých korun a viditelný přechod k mlze nad otevřenými poli. Při dalším modelování doporučujeme především předlohy uličních průčelí a zahrad. Výhled z koridoru má smysl ladit podle průjezdu podél trati.

Finální HTML má 48 436 434 bajtů. SHA-256 je `847d7b647e3cd48e414245438cbdfce14ae009c849bf0273ddc0d2013c68561a`.

## Závěrečné předání

Po přepnutí všech pěti profilů prošla také sekvence J, E, G ve hře bez úpravy časového kroku. Po rozjezdu zaznamenal test pohyb cestujícího o více než metr. Vydání obsahuje 36 dvojic, 9 doplňkových záběrů atmosféry a 7 záběrů z testu ovládání. Laboratorní náhledy obou knihoven jsou oddělené. Vedle hry otevřete Srovnani_V084.html, případně v repozitáři vyberte stejné jméno v adresářích [pred](pred) a [po](po).
