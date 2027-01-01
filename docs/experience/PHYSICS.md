# Fyzika a pohyb

`motion.js` řídí vozidlo hráče pevným krokem 120 Hz. Používá rozvor 2,68 m, kalibrační hmotnost 1 280 kg, natočení přední nápravy podle rychlosti a adheze, podélný sklon, odpor a plynulý náběh pohonu a řízení. Ruční brzda a provozní brzda používají různé limity, mokro mění adhezi na 79 %. Zpátečka se aktivuje při téměř nulové rychlosti po krátké prodlevě. Pohon běžné dopravy využívá původní jízdní model.

Jde o kinematický model s koeficienty kalibrovanými pro ovládání ve hře. Síla motoru je odvozená od zvolené hmotnosti a cílového zrychlení. Pérování, podélný náklon a náklon v zatáčce jsou vizuální odezvy. Tvrdý kontakt zastaví řízený vůz. Stávající kolizní pravidla určují průjezdnost podle povrchu, pevných překážek a obálky provozu. Při nastoupení a vystoupení se kontroluje postup od dveří k volnému místu. Pokud je bezpečná opačná strana, použije se.

Při chůzi a běhu se vstupy integrují analyticky. Volná chůze míří na 2,55 m/s, běh na 5,15 m/s. Posun se dělí na úseky do 9,5 cm a pokračuje po volné ose při kontaktu. Výška očí sleduje terén nebo lávku, pohupování podle ušlé vzdálenosti má amplitudu nejvýš 2,4 cm. Myš se zpracovává bez vyhlazování. Nastavitelný vertikální rozsah je 50–94° v širokém okně.

Při deterministické zkoušce v testu `test-motion.cjs` byla odezva řízení a vzdálenost shodná při 30, 60 a 144 Hz a při kolísání vstupních intervalů. Po třech sekundách z klidu dosáhl vůz 8,28 m/s na rovině a 6,60 m/s ve zkušebním stoupání. Brzdná dráha ruční brzdou ve stejném vstupu byla 5,40 m na suchu a 5,61 m na mokru. Rozdíl polohy při analytické chůzi byl 4,44 × 10⁻¹⁵ m. [Výstup testu](physics.txt)
