# Sestavení a integrace

Větev `codex/realistic-player-vehicles` vychází z `codex/advanced-gameplay` na `3eeac3a`. Všechny nové moduly jsou v `Tools/Blender/Playable/experience/`. Adaptér kontroluje, že každý nahrazovaný úsek původní aplikace existuje právě jednou. Při změně rozhraní se sestavení zastaví u neodpovídajícího úseku.

## Tvorba aktuálního offline HTML

Z kořenové složky repozitáře spusťte následující příkaz nad sestavou Gameplay odpovídající výchozímu commitu.

```bash
python Tools/Blender/Playable/experience/build.py \
  Saved/Review/Strancice_Gameplay.html Saved/Review/Strancice_Experience.html
```

JSON se světem, komprimovaná kolizní mřížka, původní vykreslovací podklady a modely vložené v HTML jsou binárně shodné. `gameplay` stále vlastní ekonomiku, objekty místností, zakázky a smlouvu uloženého postupu. Nastavení pohledu má vlastní klíč `strancice-experience-view`.

## V0.9.5 z účtu hlavního vývojáře

Prověřený vzdálený commit je `b1bb4c6b79055f73c762d656c893e99798adfd56` v `codex/v095-complete-integration`. Repozitář obsahuje import, údaje o výsledku a kontrolní součet hotového HTML. Samotné HTML s DTM a příslušný zdrojový GeoPackage nebyly v tomto prostředí dostupné.

V dočasném prostoru byl stejný kód V0.9.5 aplikovaný nad prověřenými daty V0.9.4 s 42 modely střech z větve V0.9.5. Nad takto připravenou sestavou se úspěšně provedlo přidání výkonových změn, Gameplay a zážitkových modulů. První běh odhalil rozdílné pořadí vykreslení oblohy a soupravy. Vrstva skel nyní před kreslením znovu volí shader scény. V Chromiu následně prošlo všech pět grafických profilů, obě místnosti a cyklus uložení a načtení. [Protokol běhu nad náhradní geometrií](v095-runtime-smoke.json) Kontrolu kontaktu chodce, autobusu a vlaku s plným importem DTM spusťte na hotovém HTML vlastníka.

Na integračním pracovním výstupu použijte tento sled. První příkaz očekává původní sestavení V0.9.5 před přidáním výkonových vrstev a Gameplay.

```bash
python Tools/Blender/Playable/gameplay/build.py \
  Saved/Review/Strancice_V095.html Saved/Review/Strancice_V095_Gameplay.html --v095
python Tools/Blender/Playable/experience/build.py \
  Saved/Review/Strancice_V095_Gameplay.html Saved/Review/Strancice_V095_Experience.html
python Tools/Blender/Playable/gameplay/soak.py \
  Saved/Review/Strancice_V095_Experience.html Saved/Review/v095-experience-smoke.json --seconds 80
```

Po kontrole pěti profilů zopakujte praktický průjezd autem, nástup a výstup v obou směrech autobusové trasy i v každém místě vlaku. Použijte [regresní postup](TESTS.md) a původní kontrolu průjezdného obrysu V0.9.5 nad její geometrií.
