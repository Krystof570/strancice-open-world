# Strančice 1:1 · V0.7.6 · 26. 12. 2026

Pracovní revize pro Blender a offline WebGL. [Porovnání změn proti společnému základu](https://github.com/Krystof570/strancice-open-world/compare/9d2f59f0eeb76a530ddc0ca5ae1d22460a4ce499...codex/v076-photo-reference).

Výchozí commit `9d2f59f` ve větvi `work/parallel-gameplay-integration` obsahoval vizuální verzi `6a4622de` i mapu a ukládání. Samostatné větve s policií, herní logikou a interaktivními budovami mají odlišnou historii. Tato revize je neslučuje. Vychází z kontrolní scény centra a školy V0.7.5. Pro sestavení stačí projektové podklady bez fotografií.

## Srovnání

V každém řádku vedou odkazy na dva vlastní rendery z totožné kamery. Vzdálenosti v modelu nelze zaměňovat za přesnost zaměření v obci.

| Místo | Před | Po | Co je přibližné |
|---|---|---|---|
| [Nádraží](Previews/Stanice_Before.jpg) | Jedna mostovka dlouhá 29,73 m a krátký přístřešek | [Osa 45,522 m z OSM, čtyři ramena a dvě krytí podle ortofota](Previews/Stanice_After.jpg) | Výška mostu, sklony, rozteče a konce střech kolem 65 a 66 m |
| [Lávka](Previews/Lavka_Before.jpg) | Záběr z části trasy, kam původní most nedosahoval | [Prkna, průsvitné krytí, žebra, zábradlí a čtyři prosklené šachty](Previews/Lavka_After.jpg) | Tvar jižní zatáčky je upravený pro volný průchod. 158 stupňů je výsledek generátoru. Výtahy nejsou pohyblivé |
| [Nástupiště](Previews/Peron_Before.jpg) | Staré plochy a žlutý pás | [Schody pod zvýšenou střechou, vidlicové podpory, sedadla a značení](Previews/Peron_After.jpg) | Nosníky a tabule. Zachované koleje, původní podélné plochy a výpravní budova |
| [Náměstí Emila Kolbena](Previews/Balkony_Before.jpg) | Menší balkony, okna a podloubí už existovaly | [Tři balkony přes roh, svislé zábradlí, dolní clona, lavička, krémová fasáda a tmavší střecha](Previews/Balkony_After.jpg) | Poloměr 1,19 m, barvy a členění. Okna a oblouky zůstaly. Bez vánoční výzdoby |
| [Dvůr](Previews/Dvur_Before.jpg) | Tráva, prázdný střed | [Dlažba, osmiboká studna s kolem a květinami](Previews/Dvur_After.jpg) | Poloha a velikost studny, skladba dlažby |
| [Obecní průchod](Previews/Pruchod_Before.jpg) | Uzavřený model budovy | [Průchod k chodníku, dřevěné rámy, prosklení a vývěsky](Previews/Pruchod_After.jpg) | Otvor 2,43 m před vložením obkladu. Prostor nad ním zůstal zachovaný |
| [Revoluční a náves Četníka J. Bojase](Previews/Naves_Before.jpg) | Přechod u napojení náměstí už existoval | [Snížené obruby, odvodnění, zelená plocha 57,73 m² uvnitř rozvětvení](Previews/Naves_After.jpg) | Plocha je výsledek ořezu. Šířka 6,2 m je parametr stávající sítě |
| [Park](Previews/Park_Before.jpg) | Houpačka, pískoviště, lavička, jednoduché zábradlí | [Skluzavka, pískoviště, hrazdy, kolotoč, lavičky, koš, stůl na stolní tenis, zeď a laťky](Previews/Park_After.jpg) | Rozmístění uvnitř a okolo hřiště i devět stromů jsou odhady |
| [Průmyslový areál](Previews/Mlyn_Before.jpg) | Jednolitá světlá střecha | [Světlé a červené části pláště, věžička nad středem objektu](Previews/Mlyn_After.jpg) | Obálka nad původní střechou. Okna a další haly beze změny |

## Podklady a meze

Horizontální systém EPSG:25833, počátek 475997 E a 5533933 N. Výška 425 m Bpv, EPSG:8357. [Plán](plan.json) uvádí metry na východ, jih a nahoru. Blender používá záporný jih jako Y. Kotvy `anchor_cm` v [exportech](exports.json) jsou přímo v centimetrech UE, Y na jih. Druhý převod by model posunul.

- Lávka vychází z OSM 196689676 a schodů 196689677, 367956649, 375916696 a 375916699. Obě podélné větve leží v půdorysech nástupišť 367958157 a 367958156. Změny směru u podest a polohy výtahů jsou konstrukční odhady.
- Severní nároží náměstí odpovídá RÚIAN 27498506. U obecního komplexu RÚIAN 14548020 se shodují tři body OSM pro poštu, knihovnu a úřad. Samotný průchod není změřený.
- Přechod OSM 3792545605 leží na ose 1525239669. Ořez zeleně zohledňuje šest úseků silniční sítě.
- Hřiště OSM 156615894 leží mezi kurtem 156615895 a budovou 14546922 poblíž Průmyslové. Tvar objektu 14544644 v průmyslové ploše 367956650 odpovídá středovému výstupku a sousedství hal na ortofotu.
- Bez GPS kamer a fotogrammetrické kalibrace nelze určit absolutní chybu podle perspektivy. Referenční kamery jsou čistě modelové. Škola, Pivovarský rybník, původní interiéry a dopravní síť se neměnily. Podklady © ČÚZK a Zeměměřický úřad (CC BY 4.0), © OpenStreetMap contributors (ODbL 1.0). Viz [audit zdrojů](../../REFERENCE_AUDIT.md).

## Sestavení

Z kořene projektu s připravenou přenosnou scénou `Saved/Review/Strancice_V075_Centrum_a_skola.blend`, podklady GIS a prostředím podle [předání](../../DIGITAL_TWIN_HANDOFF.md). Blender 4.3.2, Python s NumPy, Pillow, SciPy, Shapely a pyproj, Node s Playwrightem. Přepínač `--base` přijímá i jinou cestu ke stejné výchozí scéně. Prohlížeč lze zvolit přes `CHROMIUM_PATH`.

```sh
python Tools/Blender/Photo/assemble_photo.py --render --browser
```

Bez `--render` použije galerie uložené dvojice. Změny generátoru vyžadují nový render. Při novém exportu vznikají nové kontrolní součty FBX včetně časových údajů zapisovaných Blenderem. Soubory scény a modelů jsou místní výstupy v `Saved/Photo`. Velké binární podklady v Git LFS zůstaly beze změn. Nezapisovat do Gitu adresář Saved ani osobní podklady.

## Provedené kontroly

V tomto běhu byly kroky sestavení spouštěné jednotlivě nad sestavenou přenosnou scénou a vybranými ověřenými soubory projektu. Úplná přestavba od terénu a Windows build neproběhly.

| Příkaz nebo skript | Výsledek |
|---|---|
| `python Tools/Blender/DigitalTwin/prepare.py` a `python Tools/Blender/Photo/plan.py` | Obnova podkladů, kontrola tras, půdorysů a výškového rámce |
| Blender s `Photo/build.py` a `Photo/clearance.py` | Otisk souřadnic, indexů a transformací 5 481 původních sítí se nezměnil. 54 původních objektů je skrytých a 30 nových viditelných. 3 621 svislých kontrol od 0,24 do 2 m nad trasami bez průniku |
| Blender s `Photo/export.py`, potom `python Tools/Unreal/photo_review.py` | 14 skupin, 98 197 trojúhelníků, 38 barevných vzorků. Zpětný import všech 28 FBX a GLB, shoda počtu trojúhelníků a názvů materiálů, přítomnost UV. Největší rozdíl mezí 0,000005 m |
| Blender s `Photo/views.py` a `python Tools/Blender/Photo/gallery.py` | 9 dvojic 1024 × 576 v Cycles. Shoda kamery, ohniska, světel a parametrů vzorkování. Kontrola odlišnosti snímků |
| Blender s `Walk/pack_geometry.py`, `python Tools/Blender/Walk/build_walk.py` a `python Tools/Blender/Walk/check_walk.py --photo` | 240 dlaždic, 1 297 798 trojúhelníků ve webovém výřezu. Spojené pozemní starty a konce schodů, kontrola středu hřiště, 151 vzorků průchodu, 2 361 vzorků brány školy |
| `node Tools/Blender/Photo/test_paths.cjs` | 3 522 kroků po mostě a čtyřech schodištích oběma směry. Ověřená ochrana před pádem z okraje a neplatnou výškou |
| `PHOTO=1 WALK_TEST_HTTP=1 node Tools/Blender/Walk/test_walk.cjs` | Chromium 158, šířky 1 120 a 375 px. Galerie i procházka prošly. Mapa, školní brána, úsporný režim, ovládání a návrat na uloženou lávku z nadhledu. Simulované rozměry a softwarový WebGL, bez měření FPS na cílovém počítači |
| `python Tools/Blender/School/assemble_review.py --validate-only` | Původních 14 dvojic a 32 souborů prošlo, 9 testů rozmístění v pořádku |
| `python Tools/Unreal/digital_twin_preview.py` a `python Tools/Tests/test_digital_twin_preview.py` | 3 testy prošly pro starší vrstvu, 30 skupin, 12 modelů a 85 dávek vegetace pro obě úrovně detailu |
| `python Tools/Blender/Photo/assemble_photo.py --verify-only` | Opakovaná kontrola scény, výstupů, webové geometrie a průchodnosti prošla |

Při kontrolní obnově V0.7.5 souhlasil hash geometrie se starším záznamem. Mřížka měla lokálně hash začínající `6a7e9854` místo uloženého `bb46e38a`. Původní a změněný sestavovací skript se stejnými lokálními vstupy vytvořily totožnou mřížku a prošly kontrolou. Příčina historického rozdílu není doložená. Staré protokoly zůstaly zachované.

## Unreal a další ověření

[Kontrolní import](../../Tools/Unreal/photo_review.py) dovolí rozmístění jen na samostatné mapě `/Game/Strancice/Maps/L_Strancice_Photo_Review`. Pro lokální kontrolu použij složku `Saved/Photo/Models` s exporty a jejich odpovídajícím JSON. Importuje jen vizuální části bez kolizí a neukládá úroveň. Nepřidávat návrh na původní objekty v produkční mapě. [Seznam skrytých objektů a náhrad](build.json) je vodítko pro budoucí výměnu. V UE zbývá ověřit materiál skla, kotvy, kolize, NavMesh, průchod postavy, provoz a výkon. Ruční LOD pro nové skupiny zatím chybí. Web používá zjednodušené stromy, výběr dlaždic, samostatnou výškovou vrstvu a zjednodušené překážky. Nekontroluje každý sloupek ani jízdní dráhu vlaku.

Další fotografování má největší hodnotu u jižní podesty, obou ústí průchodu a valu u hřiště. Z veřejně přístupného místa zachytit celek a oba směry se společným pevným bodem, například rohem domu. U valu zahrnout také napojení cesty na autobusové stání. Pro obytné ulice doplnit záběry křižovatek s názvy ulic a souvislou řadu mezi nimi. Pro metrickou kontrolu pomůže změřená šířka otvoru nebo délka přístupného úseku dlažby. Dosud chybí ověření tras v parku, umístění tunelu, stání autobusů, bočních fasád a přesné lokalizace obytných záběrů.
