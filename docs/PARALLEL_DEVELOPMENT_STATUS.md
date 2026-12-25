# Strančice Open World · paralelní vývoj

Výchozí větev je `work/v075-realistic-digital-twin` na `6a4622de91e246a8b3e192c9225fc01f1275ce65`. Pracovní větev je `work/parallel-gameplay-integration`.

## Audit větví

Porovnal jsem vzdálené reference, stromy souborů všech 21 větví, historii souběžných větví a zdroje testů, webového sestavení a UE. `main` obsahuje pouze prezentační README. Rozhodnutí vychází z těchto rozdílů.

| Linie | Obsah a stav |
| --- | --- |
| `work/geodata-foundation`, `work/visual-quality`, `work/environment-expansion`, `work/complete-world`, `work/v05-living-assets`, `work/v07-realistic-strancice` | Postupný GIS a vizuální základ, zdrojové modely, vozidla, exporty, LOD a kontroly Blenderu. |
| `codex/first-playable`, `codex/visual-integration`, `codex/v042-ue59`, `codex/v043-complete-world`, `codex/v05-living-world`, `codex/v06-life-simulation`, `codex/v061-complete-integration`, `codex/v07-advanced-living-world` | Postupná integrace UE a testů simulace. V0.7 spojuje mapované kotevní body, pilotní dopravu, chodce, jízdní řády a scénáře. Tato historie je také součástí V0.7.5. |
| `claude/real-strancice`, `claude/v07-interiors`, `claude/v076-interactive-buildings` | Údaje o místech a fiktivních interiérech. Poslední větev mění kamery a osvětlení interiérových renderů, jejich fyzické začlenění do herní úrovně vyžaduje samostatnou kontrolu. |
| `antigravity/v08-gameplay` a `chatgpt/v08-police-qa` | Nad společným předkem `a5a0852` přidávají policejní systém, dál QA jeho stavů a obnovy. QA mění policii, testy a napojení Life Directoru. Neobsahují navazující školu ani WebGL procházku. |
| `work/v075-realistic-digital-twin` | Nejvhodnější základ pro web. Obsahuje školní vrstvu a skutečnou offline WebGL scénu 426 × 411 m s deseti stanovišti, terénem, bariérami, dotykovým pohybem, nadhledem a úsporným režimem. |

Ve zdrojích UE jsou třídy hráče, kamery a animací, Chaos vozidel, nástupu, herního módu, menu, HUD, ukládání, denního času, počasí, zvuku, provozu a života. Obsah interiérů a doprava jsou napojené přes importní skripty a data, přenositelné testy však kontrolují pravidla a podklady. Provoz vybraného pilotního okruhu nepokrývá automaticky celou obec. Přítomnost kódu ani editorových testů neověřuje hratelný balík.

`Unreal/StranciceOpenWorld.uproject` a `BUILD_WINDOWS.md` cílí na UE 5.9.0. Lokální Unreal Editor, UBT ani Win64 toolchain nejsou k dispozici. Oficiální web a dokumentace Epic v této instanci vrátily HTTP 403, vydání 5.9 ani kompatibilita projektu tedy zůstávají nepotvrzené. Historické doklady UE v `TEST_REPORT.md` uvádějí vlastní verze a omezení.

## Webový přírůstek

- `Tools/Blender/Walk/walk.js` a `walk.html` přidávají mapu s polohou, směrem a cílem mezi existujícími stanovišti, pozastavení pohybu při otevření a místní uložení a obnovu. Mapa je orientována na sever a vychází ze stejného rastru terénu a bariér jako procházka. Vzdálenost je vzdušnou čarou. Uložená poloha před obnovením prochází stejnou kolizní kontrolou jako pohyb.
- `Tools/Blender/Walk/test_walk.cjs` ověřuje mapu, pauzu, uložení po obnovení stránky a odmítnutí polohy mimo herní prostor.
- Místa shaderových proměnných se ukládají do paměti po prvním dotazu. Culling dlaždic, kvalita stínů a rozlišení využívají stávající WebGL implementaci. Stávající balení přenáší a dekomprimuje celý výřez najednou, takže prostorové vyřazování není streamováním dat.

Pro tento rozsah dává smysl ponechat stávající WebGL 2 renderer bez dalších závislostí. Three.js nabízí přímý import glTF a rozšířený ekosystém. Babylon.js nabízí navíc provázané herní nástroje včetně integrace fyziky. Přechod posuď po prototypu s jedním místním GLB a jízdní trasou, protože zatím by duplikoval export, vykreslování a kolizní pravidla fungující procházky.

## Pokračování a koordinace

1. Zachovej změny webového rozhraní v `Tools/Blender/Walk`. Nové revize geometrie sestav z jejich příslušných vrstev a znovu ověř masku, cíl, uložení a všech deset startů. Pokud se změní souřadnice nebo pořadí stanovišť, promysli migraci uložených dat.
2. Jako další webový přírůstek exportuj jeden existující pilotní silniční okruh do metrických souřadnic WebGL. Ověř návaznost na výškový rastr a skutečné vjezdy. Připoj jeden existující GLB vozu se samostatnou kolizní obálkou a bezpečným výstupem na volnou buňku. Pak přidej omezený provoz z existujících dat tras, chodníků a přechodů.
3. Pro streamování rozděl zabalené dlaždice do samostatně načitatelných bloků a zachovej současný offline export. Porovnej velikost, čas do prvního pohybu, paměť a časy snímků na stejné trase a stejném GPU. Plná scéna má nyní přibližně 1,19 mil. trojúhelníků a 207 prostorových dílů podle referenčního manifestu.
4. Výuku hry, interiéry, vozidla, fyziku, uložení, provoz a výkon zkontroluj v sestavené UE úrovni až po potvrzení dostupného SDK a verze. Policejní QA a interiérové změny integruj jako samostatné dodávky. Očekávej překryv v Unreal Life Directoru, importu, dokumentaci a sdílených mapových kotvách. Aktuální webový přírůstek nemění zdrojové modely, GIS ani UE runtime.

## Ověření v cloudu

- `python Tools/Tests/run_portable_checks.py --gis` prošel. Dvě samostatné sady C++ s UBSan pokryly pravidla života a dopravy. Prošlo všech 15 scénářů a osm testů podkladů, tras a silničního grafu. GIS testy při běhu na Pythonu 3.13 hlásí upozornění na neuzavřená SQLite připojení. Výsledky kontroly to neovlivnilo.
- Pro opakování webového ověření spusť z kořene `python Tools/Blender/School/assemble_review.py` podle [návodu](../DIGITAL_TWIN_HANDOFF.md), poté `node Tools/Blender/Walk/test_walk.cjs`. V řízeném Chromiu, které blokuje `file:`, nastav `WALK_TEST_HTTP=1`. Test poskytne oba HTML soubory přímo prohlížeči a zůstane offline. `CHROMIUM_PATH` může ukazovat na systémový Chromium.
- Blender 4.3.2 sestavil webový výřez. Prošlo ověření 14 dvojic snímků, 32 přenosových souborů a devět testů přípravy kontrolního importu UE. Webová geometrie má stejný kontrolní součet jako výchozí dodávka. Nově sestavený rastr má odlišný kontrolní součet, průchodnost všech deseti stanovišť, 2 361 vzorků u branky a pět blokovaných sond u plotu prošly. Uložené manifesty popisují tento běh.
- Chromium 156 a Playwright spustily sestavenou galerii i WebGL výřez offline při šířkách 1 120 a 375 px. Prošly pohyb, nadhled, průchod školní brankou, úsporný režim, výběr cíle kliknutím i dotykové otevření mapy, pozastavení pohybu, načtení po obnovení stránky a odmítnutí uložené polohy mimo mapu. Test nehlásil chyby WebGL ani výjimky stránky.
- Na stejné geometrii při deseti vynucených překresleních po startu klesl počet volání `getUniformLocation` z 90 na 0. Počáteční snímek měl 16 volání v obou případech. FPS ani zatížení skutečného GPU nebyly měřené.
