# Převzetí do hlavní vývojové větve

Výchozí stav této větve je V0.9.4 v commitu `153cdaf`. Generátor bere hotový herní HTML soubor jako vstup. Testuje přesné textové kotvy v kódu a zapisuje pouze samostatný výstup. Sestavování povrchů, import GIS a definice budov zůstávají záležitostí příslušné verze hry. Bez ověření nespouštěj vývojovou sestavu na veřejné doméně.

1. Převezmi nejprve automatické měření `583b7cb` a ulož výchozí výsledky z vlastní sestavy. Kód benchmarku je samostatný. Při posunutí kotvy změň výhradně adaptér ve funkci instrument v bench.py.
2. Převezmi úpravy rendereru `1aaab82`. Zkus `python Tools/Blender/Playable/performance/build.py <sestava.html> <kandidat.html> --renderer-only`. Při neshodě kotvy skript vypíše neodpovídající funkci. Slaď ji s novým rendererem, zejména frustum vlakové soupravy, obálky renderovaných postav a lokální vykreslování autobusů. Pak znovu porovnej běh.
3. Přidej `015a002` a sestav bez volby renderer-only. U verze s jiným klíčem uložené hry přizpůsob v runtime.py kontrolu formátu vlastním datům. U změněné nabídky ponech jedinečná ID prvků. Přezkoušej změnu počasí, grafiky, velikosti okna, mapu, nákup, uložení a jízdu. U změněných modelů vlaků nebo vozidel přepočítej jejich konzervativní obálky podle nových rozměrů.
4. Spusť stejný postup benchmarku a testů popsaný v README. Porovnej obraz i zátěž na stejném hardware, scéně, rozlišení, směru pohledu a webovém prohlížeči. Výkonnost při integraci posuzuj proti výsledkům z kroku 1. Distribuční kontrola má jako základ používat původní sestavu z dané větve. Tím rozezná skutečně přidané mediální soubory.
5. Připrav soukromý webový build a ověř kompresi, licence a offline HTML podle DEPLOY.md. Dokumenty a balíček obsahují naměřené údaje pouze pro konkrétní sestavení.

Před převzetím ověř GitHub příkazem `git fetch origin` a porovnej kód generátorů vůči merge base. Stav vzdálených hlav V0.9.5 a V0.9.6 nebyl během první kontroly viditelný. Kompatibilitu s otevřenými změnami druhého vývojáře zajistí až sestavení, porovnání a průjezd jeho aktuální mapou.

V průběhu práce se stav `origin/codex/v092-realistic-environment` posunul až na `7967d4d`. Porovnání změněných cest současných úprav rendereru s touto větví neukázalo překryv modulů. Obě větve mění dokumenty stavu a testů, které při sloučení spoj ručně. Testy nad sestavením V092 druhého vývojáře neproběhly, protože výchozím bodem tohoto úkolu byla V094.
