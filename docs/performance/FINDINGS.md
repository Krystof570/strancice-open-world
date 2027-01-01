# Technické nálezy

| Priorita | Projev a místo | Řešení a stav |
|---|---|---|
| P1 | SwiftShader v Chromiu saturuje přidělená CPU vlákna při běžné scéně u nádraží. Ultra při této konfiguraci vykresluje zlomek cílových 60 FPS. | V testované větvi je možné snížit jen rozlišení, dohled nebo stínovou mapu. Pro potvrzení 60 FPS je potřeba herní GPU a měření na jeho ovladači. |
| P1 | Při výpadku kontextu zůstával původní snímkový cyklus aktivní a hráč dostal pouze text o obnově. | Pozastavit simulaci, uvolnit ovládání a zobrazit tlačítko pro čistý restart. Rozpracovaný neuložený postup se při obnově ztratí. |
| P1 | Původní načítání odmítnutého souboru resetovalo vlak ještě před kontrolou formátu. Nevhodné hodnoty mohly projít na hranicích formátu pozice. | Kontrola před změnou vlaku, hráče a stavu batohu. Zpětný formát V0.9.4 zachován. |
| P2 | Sektor při výměně detailu mohl zmizet po chybě dekódování. Opakování bez omezení mohlo zatěžovat vykreslování. | Starý buffer zůstává, dokud není připraven nový. Vadná velikost se zachytí. Retry nejvýše po 30 s, při opuštění sektoru se stav zahodí. |
| P2 | Velikost hlavního skriptu dominuje prvnímu stažení. Sektory mají i nadále společnou statickou zásilku. | Cache verze skriptu a gzip na HTTP. Samostatnou síťovou segmentaci zvážit až proti měření skutečné sítě. |
| P2 | Načtení výchozí mapy z prostředí pro psaní stránky vyžaduje WebGL 2, DecompressionStream a funkční místní úložiště pro ukládání. | Ověřit konkrétní Chrome, Microsoft Edge a Firefox na GPU. Download Playwright Firefox v pracovním prostředí vracel 403. Edge zde nebyl nainstalovaný. |
| P2 | Pěší graf V0.9.4 evidoval 18 upozornění na kolize a 9 na výšky. Část označuje dvouúrovňové úseky v okolí lávky. | Předat [souřadnice a návrhy](../v093/kontrola-31.csv) hlavnímu vývojáři. Výškové kontinuity ověřit v jednotlivých úrovních grafu. |
| P3 | Dynamická geometrie a hloubkový buffer zůstávají uvnitř WebGL. Prohlížeč neposkytuje přenosný součet skutečné VRAM. | Pro odvození paměti měřit deklarovanou velikost bufferů, rezidentní paměť procesů a snímky v GPU nástrojích na cílovém PC. |
