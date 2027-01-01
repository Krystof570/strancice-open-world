# Převzetí do hlavní vývojové větve

Tato větev vychází z `493b1ec` a její hratelná sestava z ověřeného HTML Strancice_Performance.html. Převzaté jsou stávající kolize, vozidla, logika CityElefantu, grafická nastavení, regionální provoz i výkonové úpravy. Nové zdrojové soubory jsou v Tools/Blender/Playable/gameplay. Úprava se aplikuje na hotové HTML pomocí kontrolovaných kotvicích řetězců. Nemusejí se slučovat velké vygenerované soubory.

1. V oddělené integrační pracovní větvi přenes adresář Tools/Blender/Playable/gameplay ze zdrojové větve `codex/advanced-gameplay` spolu s dokumentací a testy. Při cherry-picku začni commitem `d78b17a` a přenes i následující opravy, které opravují vstup a přidávají podporu V095. Hlavní větev ani větev druhého vývojáře během práce nepřepisuj. Větve se překrývají v dokumentech stavu, historie a testů. Obsah spoj ručně.
2. Jestliže hlavní sestava stále vychází z V094 s výkonovými úpravami, spusť `python Tools/Blender/Playable/gameplay/build.py Saved/Review/Strancice_Performance.html Saved/Review/Strancice_Gameplay.html`. Zachovej rozměry a pravidla osmi hlavních vozidel i vlastní obsah novější větve.
3. Pro surové HTML z větve `codex/v095-complete-integration` na `22d1aec` nejprve sestav V095 podle jejího generátoru se zdrojovou DTM a kontrolním GeoJSON. Poté spusť `python Tools/Blender/Playable/gameplay/build.py Saved/Review/Strancice_V095.html Saved/Review/Strancice_Gameplay095.html --v095`. Tento režim aplikuje optimalizace Performance na V095 jednou, včetně zachování jejího hloubkového testu oblohy. Pokud je vstup už obsahuje, použij běžný režim bez přepínače a předem ověř kotvy.
4. Zdrojová DTM dvojice pro úplný build V095 v tomto pracovním prostředí chyběla. Integrační zkouška proto používá runtime kód commitu 22d1aec a původní geodata V094 s prázdným rozšířením pro nové střechy. Tato zkouška ověřuje kompatibilitu kódu. Nové kolizní podklady V095 a průchodnost nástupních bodů je třeba ověřit na skutečném exportu.
5. Ověř v nové mapě obě nástupní plochy a parkovací body, snadné projití kolem budov, přechody, směry dveří autobusů a výtahy. Umístění je v places.json a vehicle.js. Změnu přizpůsob doložené geometrii nové mapy. Poté spusť stejné regresní příkazy z README. Při změnách dopravního řádu přizpůsob pouze vazby zastávek v bus.js a zachovej podmínku zastavení a volného místa pro výstup.
6. V balicím příkazu jako základ použij geodatově odpovídající verzi. Při větší změně rendereru nejdřív zkontroluj konzervativní obálky pro vyřazování geometrie, zejména přerenderování vnitřní scény a viditelnost S9, než přepíšeš kotvy.

Příklad izolovaného převzetí do checkoutu se zdrojovou DTM:

```sh
git fetch origin
git worktree add -b codex/v095-gameplay-integration ../strancice-gameplay-integration origin/codex/v095-complete-integration
cd ../strancice-gameplay-integration
git restore --source=origin/codex/advanced-gameplay -- Tools/Blender/Playable/gameplay docs/gameplay
git restore --source=493b1ec -- Tools/Blender/Playable/performance
python Tools/Blender/Playable/v095/build.py --dtm /cesta/ke/zdrojove/dtm
python Tools/Blender/Playable/gameplay/build.py Saved/Review/Strancice_V095.html Saved/Review/Strancice_Gameplay095.html --v095
```

První sestavení V095 vyžaduje připravený soubor Saved/Review/Strancice_V094.html podle jejího generátoru. Při kontrole použij i samostatné režimy testu save, jobs a transport. Ty ověří místní uložení, pracovní úkoly a zásahy do dopravy v nových podmínkách.
