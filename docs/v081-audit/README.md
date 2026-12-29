# Strančice Online V0.8 · audit geografické a vizuální věrnosti

**Výsledek je částečný.** Ověřil jsem veřejnou větev [1360dda](https://github.com/Krystof570/strancice-open-world/tree/1360ddaedc0a767fbb77b7a33cbf2e725f3caf90), dodaný webový build, 76 popisů, 42 herních snímků, 12 nových pohledů z WebGL a ortofoto centra. Soukromá obrazová evidence nebyla dostupná kvůli limitu přenosu 32 MiB. Z původních 421 fotografií bylo přímo zkontrolováno **0**. Přístup do Google Maps byl blokovaný (HTTP 403). Nově vizuálně zkontrolovaných panoramat je **0**. Nejde proto o potvrzení dnešního stavu ulic. Předběžná hodnocení vyjadřují jen shodu doložitelnou z dostupných zdrojů. Souběžnou V0.8.1 ani Unreal tento audit nehodnotí.

**[Offline atlas](atlas.html) · [Seřazené zadání](zadani.md) · [CSV pro plánování](priority.csv) · [Technická příloha](technika.md) · [18 kontrol střech](mezery.md)**

Atlas stáhněte a otevřete v prohlížeči. Všechny vrstvy i herní pohledy jsou uvnitř souboru. Vyberte 39, režim **Porovnat** a vypněte **Body**. Posuvníkem přejděte od leteckého snímku k modelu, poté zvolte **Střechy**. Kliknutí na půdorys ukáže jeho ID, rozměry a odhadované výšky. K ulicím lze hledat i bez diakritiky. Překrývající se značky rozlišíte přiblížením nebo výběrem karty. Šipky posouvají mapu, + a − mění měřítko. Tlačítko ⤢ zobrazí celý výřez. Křížky jsou výpočetní varování, jejich velikost je symbolická.

## Co upravit jako první

| Pořadí pro rozpoznatelnost | Místo a odhad | Rozdíl a doporučený zásah | Jak ověřit |
|---|---|---|---|
|1|Stanice 5/10, západ 3/10|Výpravní budova drží směr i měřítko. Západně chybí výrazná hmota přibližně 17 × 10 m a příčná pěší vazba. Doplnit ji společně s přednádražím.|34, 35, 30, kamera A1 a ORT. Ověřit aktuálnost přístavku.|
|2|Obchod a křižovatka 3/10|Barevná výloha stojí pod plochou střechou místo členěných valeb a světlého křídla. Chybí jasné rozdělení nároží a dvou přechodů.|39, 37, 38, A2, A9. Porovnat siluetu a trasu chodce od Sokolské.|
|3|Náměstí 5/10|Podloubí dobře využívá délku fasády. Velké střešní roviny jsou vůči šikmým křídlům nevěrohodné. Doplnit hřebeny, příčné štíty a světlé zakončení. Opravit návaznost parkování a zeber.|K1–K3, K9 a A11. Zkontrolovat střechu při příchodu, potom oblouky v úrovni očí.|
|4|Náves 3/10|Zelený ostrůvek obklopuje další trávník, převládá geometrická řada keřů. Vymezit zpevnění po celém obvodu a vrátit nepravidelnou korunu.|41, 43, pohled 14 a srovnání shora.|
|5|Hrdinů 4/10|Rozpoznatelné dvě koleje a stěna, ale stojan zasahuje do jízdního pásu a segmenty se v oblouku rozestupují.|27, 67, 19, 68, 32 v galerii a A0. Zkontrolovat oba směry.|
|6|Severní výstup a průmysl 5–6/10|Šrafy a stojany na trávě působí nedokončeně. Zpevnit nástupní prostor a doplnit halové střechy, ponechat existující věžičku.|8, 11, 18, pohledy 16, 40 a A3.|
|7|Dolejšák 4/10|Rozdíl téměř dvou metrů na hladině je měřitelný přímo v modelu. Oddělit vodní rovinu od břehu.|24 a 33 v galerii. Identita úseku je stále odhad.|

**Technická priorita má jiné pořadí.** Před další prací nad terénem opravit neplatné vzorky výšky K10 a K11. Současně odstranit průnik závory a prověřit podestu druhého výtahu. Pak lze bezpečně vázat budovy, obrubníky a další objekty na stabilní podklad. U výtahu je prokázaný vizuální překryv. Fyzickou neprůchodnost z něj nelze vyvodit.

## Kde se dá věřit mapě

Ve všech 59 úředních ulicích jsem porovnal 19 651 vzorků os RÚIAN s osami vozovek vloženými do hry. Dobře vycházejí např. Revoluční (P95 1,5 m), Hrdinů (1,9 m), Ke Školce (1,8 m) a Spojovací (1,8 m). Rozdíly jsou mezi vrstvami projektu. Shoda nemusí potvrdit skutečné kraje asfaltu, šířku, aktuální značení ani kvalitu vykreslení.

| Pod 90 % vzorků do 4 m | Pokrytí | Maximum | Výklad |
|---|---:|---:|---|
|Okrasná|51,7 %|53,8 m|prověřit západní konec|
|V Březince|66,4 %|43,1 m|chybějící jižní část a rozpor názvů|
|K Remízku|71,1 %|66,0 m|prověřit pokračování do areálu|
|Náměstí Emila Kolbena|71,6 %|22,7 m|pěší prostor a rozdílné definice os|
|U Habrovce|74,8 %|40,9 m|jižní konec a jméno|
|Zelená|85,6 %|24,4 m|severní zakončení|

Zvlášť řešit Na Vyhlídce. Úředních 129 m je geometricky přítomno, ale herní linie nemá jméno a podmínka pro vysoký plot se nikdy nevyhodnotí kladně. Podobně je bezejmenná část Na Vráž. Nevytvářet druhou paralelní vozovku. Název či lokální styl lze přiřadit existujícím segmentům samostatným seznamem.

## Šest dosud neurčených úseků

Žádná hypotéza není povýšena na potvrzenou trasu. Šest původních nejasností najdete filtrem **Neurčeno**. K nim přibývá úsek 29, kde původní popis zahrady nestačí k určení parcely. Všech sedm má prázdnou geometrii. U ostatních 69 úseků jsou kontrolní body nebo oblasti, nikoliv rekonstruované pozice soukromých kamer.

| Úsek | Pracovní kandidát | Co rozhodne |
|---|---|---|
|10|Průmyslová 272, 14546922, zhruba 20 m od hřiště podle středu obalu. Alternativně Revoluční 22 nebo 593.|Vnější pohled na zeď, halu, vstup. Samotný interiér nestačí.|
|15|U Parku a Pražská přímo nebo přes Spojovací.|Jedno vyústění proti dvojici odboček vzdálených asi 49 m.|
|25|Konec krátké větve 8. května západně od vody, alternativně severní přístup.|Poloha kolejí za vodou, zábrana nebo konec plotu.|
|42|Rozhraní náměstí a návsi proti odbočení na Na Vráž.|Současný zákryt podloubí, balkonů a samostatného jižního domu.|
|57|Březová–Družstevní nebo úřední jižní větev V Březince.|Směr klesání vůči řadě garáží. Nepotvrzenou větev nepropojovat.|
|60|Cesta podél Revoluční nebo jižně od Družstevní.|První vede souběžně se silnicí, druhá míří do lesa. Ověřit viditelnost silnice přes porost.|

## Jak číst skóre a jistotu

- **1–2** znamená zásadní vadu nebo nedostatečnou lokalizaci. **3–4** odpovídá hrubé shodě s výraznými mezerami. **5–6** označuje rozpoznatelnou lokalitu s výhradami. **7–8** vyžaduje dobrou shodu ve více prvcích. **9–10** vyhrazuji pro ověřené proporce, detaily i pohled při zemi. U karet V znamená číslo jen doloženost. Skóre je odborný odhad, ne statistické měření. Úseky se překrývají, proto by obecní průměr zvýhodnil opakované trasy.
- **P0** má velký dopad na orientaci nebo představuje závažnou technickou vadu. **P1** je důležitá lokální úprava, **P2** běžný detail, **P3** následné doplnění a **V** požadavek dalšího ověření. Přednost má náprava jediné sdílené geometrie před násobením objektů. Z 92 karet je 13 P0, 37 P1, 32 P2, 3 P3 a 7 V.
- **ORT + hra** označuje kontrolu souvislostí ve společném výřezu, **GIS + hra** srovnání geodat, kódu či pohledu, **hypotéza** chybějící jistou lokalizaci. Ortofoto dokládá hlavně rozložení povrchů, střechy a vzájemné vztahy. Nedokládá spolehlivě fasády, výšky a průjezdnost. Návrhy barev a objektů bez opory v ORT nebo herní geometrii pocházejí z [původních popisů](../../Tools/Blender/Playable/v08/COVERAGE.md) a vyžadují fotografie.
- Sloupce původního stavu a jistoty jsou převzaté. V původním seznamu je 24 místních úprav, 31 mapových základů, 15 čekajících detailů a 6 neurčených. Názvy s orientační adresou neprokazují příslušný dům. Starší projektové zdroje [P17, R25, S25 a Z25](../../REFERENCE_AUDIT.md) jsou odkazy pro ruční kontrolu. Nové otevření Street View z atlasu hledá nejbližší dostupný záběr u bodu.
- Kontrola fotograﬁí po zpřístupnění má zaznamenat interní číslo snímku, směr, dva pevné orientační prvky, nesoulad a stav potvrzení. Do veřejné větve patří jen odvozené závěry bez snímků, osob, poznávacích značek, obsahu interiérů a údajů o autorovi. Nebyla provedena analýza metadat videí.

## Zdroje

[Manifest](../../Geo/Processed/geodata_manifest.json), [přehled zdrojů](../../DATA_SOURCES.md), [zdrojový kód V0.8](../../Tools/Blender/Playable/v08), [plán centra](../../Geo/Centre/plan.json), [starší zpracování](../../Geo/Photo/README.md), [evidence lokalit](../../LOCATION_MANIFEST.md). Ortofoto a data RÚIAN a terénu © ČÚZK a Zeměměřický úřad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), výřez, komprese, měření a transformace. OSM © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Vrstva OSM a odvozené databázové výřezy OSM jsou dostupné za ODbL. Projektová data mají odlišné datum a účel. Datum zpracování v manifestu není automaticky datem pořízení snímku. Herní pohledy jsou z webové V0.8. Žádné fotografie z osobní sbírky ani panoramata Google nejsou vloženy.
