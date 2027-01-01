# Strančice Online V0.9.3 · doprava a prostředí

Samostatné HTML s WebGL 2. Navazuje na [V0.9.2](../v092/README.md). V menu vyber Hrát, pak J nebo K pro nádraží, E pro nástup a G pro dřívější odjezd. Vystoupit lze při zastavení. T přistaví auto, M otevře mapu. Předvolbu nastav v menu. Záběry [před](pred/) a [po](po/) jsou ze stejné kamery. [Procházka a interiér](obrazy/) zachycují i ovládání. Obrazová data slouží pouze k porovnání herních verzí.

## Co přibylo

- Větev veřejných prostorů přispěla kódem z 61618e3. Její generátor je zachovaný v samostatném adresáři v091-public. Novější 2ebdd4f balí a popisuje jejich odlišnou sestavu, proto jsme její protokoly ani build nepřevzali. V centru zůstala geometrie naší V091. Mimo centrum prošlo filtrem 14 návrhů, 13 přidalo plochu po odečtu stávající sítě, vod, budov, železnice a plotů. MŠ, obchody, Hrdinů, sportoviště, rybník a západní průmysl získaly celkem 7 413,33 m². Polygonální síť teď měří 221 881,98 m², o 15 343,41 m² více než obnovený RC. U čtyř os prošlo opravou 76 buněk průchodu. Přibyly modely prodejny 93906404, kiosku a přístřešku u nádraží a upravené rozmístění lavičky a stojanů. Poloha okna, dveří a zařízení střech je interpretace.
- Všechny nové větvené kmeny mají zužující se šestiboké větve. Materiál rozlišuje kůru, průsvit listí, poryvy větru a jemnou trávu. Východní část ortofota dodala [57 odhadnutých středů korun](../../Tools/Blender/Playable/v093/green.json). [Test](zelen.txt) ověřil vznik geometrie u všech 57, odstup půdorysu od dlažby a konečnost souřadnic. Výšky a druhy jsou výtvarný odhad. Původní detektor kvádrových kmenů nerozpoznává celý objem nových větví. Test nevylučuje veškeré kolize korun.
- Asfalt napříč mapou na Medium a vyšších využívá druhou vrstvu kameniva, místní změny drsnosti a smáčení. Od High do 11 m přidává sedm kroků paralaxy. Jsou to procedurální materiály v dosavadní grafické pipeline. Nepřibyla knihovna fotografických textur, vzdálené fasády a vegetace jsou stále zjednodušené.
- S9 má doplněné větrací mřížky, madla, světelné pásy a svarové rázy náprav, ventilaci a pneumatiku. Dva cestující při stání vycházejí na nástupiště a vracejí se k vlaku i při zkrácení pobytu. Překryvy s hráčem a lidmi se potlačují při vykreslování. Vertikální posun hlavy sběrače bere v úvahu oblouk a sklon. Podvozek, délka vozů a trať zůstaly stejné.
- Tři nové trasy aut kopírují osy Březové, Ke Skále a Úzké. Lokální doprava sleduje obsazení přechodu a vzájemný odstup. U obchodů jedno vozidlo parkuje a vycouvá. Dva místní autobusy otevírají dveře a čekají 7,5 s. Zastavení na komunikaci je 4,09 m, 7,30 m a 2,96 m od bodů OSM u školy, obchodů a nádraží. Jde o herní linky bez skutečného jízdního řádu, přestupů či přepravy hráče autobusem. Přednost na všech křižovatkách a vyloučení všech překryvů v hustém provozu nejsou zaručeny.

## Kontroly a zbývající práce

- [441 sektorů](sektory.csv), [souhrn](geometrie.txt), [výsledky](vysledky.json). Celkem 1 092 846 fyzických trojúhelníků a 196 362 porovnání výšek. Bez chybějícího pokrytí v testu a bez rozdílu nad 12 mm. Řezy vlaku v obou úrovních detailu bez seskupených kolizí. Z původních [31 upozornění](kontrola-31.csv) nadále 18 průchodů a 9 výšek. U os 3156 a 3157 klesly kolize pod práh. Pro další práci použij [rozlišení původních os a obchozích tras](../v092/revize.csv), ověř místně zejména pěší napojení a průchody mimo lávku. Ze 787 úseků pěšího grafu test otevřel 757 ve 28 komponentách.
- [22 řízených jízd](auta.txt) na 1 862,8 m, [530 poloh nových tras, parkování, přechod a zastávky](doprava.txt), [průchody, čtyři výtahy oběma směry a 29 domů](test.txt). [Herní ovládání](hrani.txt) prošlo přes všech 77 míst, [zrychlená jízda](vlak.txt) přes šest dveří s oběma obraty a návraty. V testu je upravena četnost kreslení a počet kroků simulace mezi snímky.
- [Čtyři časové režimy](train.txt), [teoretický kontakt a výměna osob](sberac.txt). V 8 573 řezech se chyba výšky středu hlavy oproti spodní hraně vodiče zmenšila z maxima 21,20 mm na numerickou přesnost modelu. Největší boční posun kontaktu byl 13,37 mm. Jde o výpočet v modelu, nezahrnuje průhyb skutečného vodiče. Při devíti průbězích včetně zkrácení pobytu bylo zkontrolováno 30 514 poloh obou cestujících.
- [Pět profilů a počasí v nezměněném HTML](profily.txt) používá Chromium se softwarovým vykreslením. Údaje nevyjadřují výkon na fyzickém GPU. [SHA-256](SHA256.txt) patří ke zde testovanému souboru.

Při dalším vývoji vyžádat přístupné části referenčního archivu a parcelní podklady. Ani tato verze nepřidává neověřené obvodové ploty. Veřejný generátor nese dřívější interpretace ze své větve. V této práci se nepodařilo přímo otevřít 421 snímků, DJI ani Street View. Žádné privátní médium není součástí výstupu. Zdrojová data © ČÚZK a © OpenStreetMap contributors (ODbL) zůstávají oddělená. Před veřejnou distribucí zkontrolovat licence podle projektu.

## Reprodukce po sestavení V092

```sh
P=Tools/Blender/Playable
D=$P/v093
G=Saved/Review/Strancice_V093.html
python "$D/build.py"
node "$D/contact.cjs"
node "$D/traffic.cjs"
node "$D/trees.cjs"
node "$P/v092/inspect.cjs" V093
node "$P/v084/train.cjs" "$G"
node "$P/v086/regress.cjs" docs/v093/jizdy.json V092 V093
python "$P/v086/validate.py" --before Saved/Review/Strancice_V09_RC.html --after "$G" --work Saved/Review/qa093 --out docs/v093
python "$P/v092/plans.py" 093
python "$P/v092/play.py" 093
python "$P/v085/ride.py" "$G" Saved/Review/qa093
python "$P/v084/smoke.py" "$G"
python "$D/shots.py" 092
python "$D/shots.py" 093
python "$D/gallery.py" Saved/Review/Srovnani_V093.html
```
