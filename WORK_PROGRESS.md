# Průběh V0.4.3

Větev `work/complete-world` · cílový Unreal Engine 5.9.0 pro Windows · 12. prosince 2026.

- V0.4.2 začíná na `61c8efa`. Kontrolní bod obnovy je `f22663b`. Z minulého běhu se obnovily poznámky. Původní výstupní scéna a WAV nebyly v dostupných souborech.
- `bb335a6` ukládá reprodukovatelný GIS plán s 959 identitami RÚIAN, 188 570 plochami komunikací před detailní korekcí Z a 5 573 instancemi vegetace. [GIS audit](Geo/CompleteWorld/geo_audit.json)
- `dfe609c` ukládá prototyp hráče s 23 kostmi a osm syntetických smyček Lípy. [Hráč](Geo/CompleteWorld/Player/rig.json) · [Lípa](Geo/CompleteWorld/LipaAudio/audio.json)
- `7269b00` ukládá profil cílového UE 5.9.0 a tři statické FBX náměstí. Umístění a meze souborů byly ověřené v Blenderu. Editorový import V0.4.2 existuje samostatně ve větvi `codex/v042-ue59`. [Umístění náměstí](Geo/CompleteWorld/SquareFBX/placement.json)
- `7f0e7c0` uložil první sjednocenou editovatelnou scénu 1:1 s nativní geometrií. `50dff68` přidává 362 kandidátů korun z ortofota ČÚZK a 63 skupin ukončení hran zpevněných ploch až k terénu. Hotová scéna má 5 985 instancí vegetace a 9 168 scénových objektů.
- Dvanáct binárních částí a SHA-256 manifest se složí do jednoho editovatelného .blend. Ověřeno 2 658 společných terénních vrcholů s rozdílem 0 m a 6 573 vzorků povrchů bez zjištěného pronikání vozovek do terénu. Dům RÚIAN 14545101 má doplněno 54 segmentů soklu. [Návod](Geo/CompleteWorld/README.md) · [Audit](Geo/CompleteWorld/reopen_audit.json)

- Kontrolní bod s tímto souborem ukládá pět dokončených renderů finální kompozice. Poslední revizi tohoto záznamu zobrazí `git log -1 -- WORK_PROGRESS.md`. [Rendery](Geo/CompleteWorld/Previews)

Přesný další krok v cílovém prostředí je spustit přípravu kopie geografické úrovně v UE 5.9.0 na Windows. Začni importem tří statických FBX náměstí podle `Geo/CompleteWorld/SquareFBX/placement.json`, porovnej kotvy s původním Landscape a zkontroluj materiály a vizuální překryv. Potom otestuj pěší trasu, kolize a jízdu Lípy podle [předání](HANDOFF.md). Zaznamenej skutečný výsledek do [zprávy o testování](TEST_REPORT.md).

## V0.5 · Living World Assets

Větev `work/v05-living-assets` vychází z ověřeného `11d8ab3` na `codex/v043-complete-world`. Výroba je zaměřená na vizuální a zvukové assety. Herní integrace probíhá samostatně v Codexu. Přebíráme metry, X vpřed, Y doleva a Z vzhůru v Blenderu, 23kostrovou hierarchii hráče a relativní nulu Vltavy ve výšce temene kolejnice.
- Priorita změněna na pilot chodců a osobní dopravy. Převzat a připnut vstup tras Codexu z `445779a`. Samostatné C++ jádro projelo 360 sekund testu se 16 auty a 9 chodci. Ověřen bezpečný rozestup v modelu, zastavení před překážkou, rozjezd po uvolnění a výměna chůze a čekání.
- Jádro je uložené v `e39fb63`. Aktuální kontrolní bod přidává nezávislý UE plugin a editorový skript pro umístění pilotního aktoru. Prošly přenositelné C++ testy a syntaxe Pythonu a JSON. Kompilace pluginu a Play In Editor v UE 5.9.0 čekají na Windows.
- UE adaptér a instalační skript jsou v `48d68ed`. Větev obsahuje přehratelný záznam vyrobený z téhož C++ jádra. Chromium ověřilo vykreslení a ovládání na desktopu i v mobilním rozměru.
- Výstupy jsou v [předání](LIVING_WORLD_HANDOFF.md) a v [záznamu testu](Tools/LivingWorldPilot/Strancice_Pilot_Dopravy.html). Poslední revizi tohoto souboru zobrazí `git log -1 -- WORK_PROGRESS.md`. Přesný další krok je první kompilace pluginu ve Windows a Play In Editor na vygenerované mapě podle předání.

## V0.5 · Produkce náhradních modelů

Výchozí kontrolní bod je `de2e231`. Samostatný dopravní pilot je uzavřený. Nové zdrojové soubory ukládáme do `Assets/Source/LivingWorld`. Podkladem rozhraní poškození je větev Claude v revizi `9762a54`, hlavní simulace je na větvi Codexu `codex/v05-living-world`.

- Tento milník obsahuje sdílené sady laku, polymeru, textilu a pneumatik, 12 ověřených PNG 512² a jejich reprodukční skript.
- Přesný další krok je dokončit ověření kostry, oddělených dílů, LOD a morphů prvních dvou aut v Blenderu a uložit studiové rendery.

### Civilní auta

- Po materiálovém milníku `d5bc384` přibyly Jiskra City, Morava Touring, Vela Executive, Boreal Cross, Atlas Cargo a Mlýn Classic. Každý vůz má editovatelnou scénu, tři skeletální LOD, statickou variantu pro dopravu a dva kolizní podklady.
- Blender znovu načetl všech 30 FBX a v každém LOD0 ověřil všech 12 morphů podle kontraktu poškození. Uloženo devět studiových pohledů. [Modely a kontroly](Assets/Source/LivingWorld/Vehicles) · [Rendery](Assets/Source/LivingWorld/Previews)
- Přesný další krok je ověřit FBX obyvatel a animační smyčky. U aut jako první v UE ověř import Jiskry, materiálová ID a změnu tvaru předního nárazníku.

### Zvuk

- Milník aut `2972a99` je na GitHubu. Zvukový milník přidává 27 originálních WAV o celkové délce 96,24 sekund, včetně sedmi ověřených smyček. [Zvukový katalog](Assets/Source/LivingWorld/Audio/audio.json)
- Přesný další krok je uložit postavy s opraveným zakončením oděvů, nové rendery a ověřené klipy. Pro integraci zvuku přiřaď motorové a povrchové smyčky v UE podle [předání](LIVING_WORLD_HANDOFF.md).

### Obyvatelé

- Po zvukovém milníku `930bd73` je hotových jedenáct fiktivních postav s jednou společnou 23kostrovou hierarchií, 33 modelových FBX, devět animačních FBX a vyrenderované portréty. Zpětný import a kontrola animací proběhly v Blenderu. [Předání](LIVING_WORLD_HANDOFF.md) · [Postavy](Assets/Source/LivingWorld/People)
- Přesný další krok je uložit autobus, Vltavu a vybavení se studiovými snímky. V UE použij nejprve kostru Player_30. Vyzkoušej chůzi a sezení, pak vyrovnej úchop telefonu, kliku a sedadlo.

### Veřejná doprava a vybavení

- Po postavách v `d013778` přibývá regionální autobus Pomezí, nový řídicí a vložený vůz Vltava, sestava tří vozů, městské a horské kolo, školní batoh, mobil a klíč. Převzaté výstupy mají nativní Blender scény, ověřené FBX a rendery. [Katalog](Assets/Source/LivingWorld/catalog.json)
- Další krok V0.5.1 je doplnit modulární fasády pro zástavbu s existujícími půdorysy RÚIAN a připravit lehké GLB pro web.

## V0.5.1 · webové modely a fasády

Vstupem je `930bd73`. Výstupy V0.5 se obnovily z pracovního prostředí a navázaly commity `d013778` a `91c0718`.

- Přidáno jedenáct GLB pro web, šest aut pro okolní provoz a pět doplňků. Praktická kontrola znovu načetla všechny exporty v Blenderu. [Webové soubory](Assets/Source/LivingWorld/Web)
- Fasádní knihovna a georeferencované ukázky se připravují nad shodnými záběry Claude. Přesný další krok je ověřit geometrii modulů a dokončit snímky před a po na obou výchozích stanovištích.
- Webový milník je v `f043044`. Přidána fasádní knihovna s deseti moduly ve dvou LOD, šest georeferencovaných fasád a dvě dvojice skutečných renderů ze shodných kamer. [Fasády a srovnání](Assets/Source/LivingWorld/Architecture/README.md)
- Přesný další krok v UE je použít prvně Jiskru jako zkušební Chaos Vehicle, zkontrolovat osy kol a morphy, potom zkušebně umístit fasádu `14546485_0` podle kotvy v `facades.json`. Viz [předání](LIVING_WORLD_HANDOFF.md). Poslední revizi tohoto záznamu zobrazí `git log -1 -- WORK_PROGRESS.md`.
- Fasádní milník je v `89af16c`. Pro web přibyly tři rigované varianty. Jiskra City obsahuje dvanáct morphů poškození. Dospělý a student obsahují po devíti klipech. Nativní scény a výchozí FBX zůstávají hlavním podkladem pro integraci UE. [Rigované GLB](Assets/Source/LivingWorld/Web/Rigged/rigged.json)

## V0.5.2 · poškození vozidel ve všech LOD

Navazuje na `d4c5752`. Všech šest aut nyní obsahuje dvanáct morphů v LOD0, LOD1 a LOD2. Uložené změny tvoří dvanáct FBX pro LOD1 a LOD2 a šest nativních scén. Zpětný import a test zachování neutrální geometrie proběhly v Blenderu.

Modelový milník je v `294b56f`. Větev obsahuje také šest ověřených srovnávacích renderů Jiskry a Atlasu. Přesný další krok je v Unreal Editoru otestovat `dmg_front_bumper` na Jiskře při vynucení všech tří LOD. [Rendery](Assets/Source/LivingWorld/Previews/Damage/README.md) · [Předání](LIVING_WORLD_HANDOFF.md)
