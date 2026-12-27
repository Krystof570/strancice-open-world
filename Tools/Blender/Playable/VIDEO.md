# Zpracování záznamů z DJI Osmo Action 4

Vše probíhá lokálně. Zdrojová videa, záznamy polohy, výstupní adresář včetně logu a export oprav nech mimo Git i veřejná úložiště. Pro návazné modelování stačí sdílet anonymní popis jisté změny. Nesdílej tváře, registrační značky ani polohy soukromých míst.

## Při natáčení

- Zkontroluj čas v kameře a na telefonu. Na začátku si poznamenej čas prvního snímku včetně časového pásma. Pomůže krátký záběr na hodiny s vteřinami a známý roh budovy.
- V telefonu spusť záznam skutečné trasy před natáčením. Exportuj GPX s časem u jednotlivých bodů. Plánovaná navigační trasa neposkytuje čas průchodu.
- U odboček natoč obě navazující ulice, rohy a ceduli. Kolem hřiště zachyť návaznost valu na cestu a autobusové stání. U pošty oba konce průchodu. U lávky přechod podesty do schodů.
- U každého dílu videa určuj čas zvlášť, zejména po přerušení nebo automatickém rozdělení záznamu. Nespoléhej na čas kopírování souboru.

## Příprava

Rozbal balíček nebo otevři kořen projektu. Potřebuješ Python 3.11 nebo 3.12 a FFmpeg s příkazem ffmpeg na PATH. V PowerShellu v tomto adresáři spusť následující příkazy.

```powershell
python -m pip install numpy scipy pillow "shapely>=2.1" pyproj
python Tools/Blender/Playable/test_footage.py
```

Uprav názvy souborů a čas podle vlastního záznamu. Následující čas je pouze ukázka. Výstupní adresář musí být nový.

```powershell
python Tools/Blender/Playable/footage.py "D:\Zaznamy\klip.mp4" "D:\Kontrola\klip01" --interval 2 --gpx "D:\Zaznamy\stopa.gpx" --start "2026-12-28T10:00:00+01:00"
```

Přepínač `--offset 1.5` přičte 1,5 s k uvedenému začátku. Použij ho jen při ověřeném časovém posunu. Pro video bez spolehlivého záznamu trasy vynech současně `--gpx` a `--start`. Časový krok dvou sekund znamená přibližně 1 800 snímků za hodinu. Nejprve vyzkoušej krátký klip.

## Kontrola výsledků

Otevři `review.html` v novém výstupním adresáři. U každé dvojice nejdřív zkontroluj, zda se díváš stejným směrem. Zapiš konkrétní odchylku a před zavřením stránky stáhni seznam oprav. Poznámky žijí v paměti stránky do stažení. Soubory JPEG mají šířku nejvýše 1 280 px, originál zůstává beze změny.

`index.jsonl` obsahuje otisk zdroje, čas podle snímků FFmpeg, příznak možné duplicity a rozmazání a případnou polohu kamery. Práh rozptylu Laplaciánu 55 a průměrná změna jasu náhledu pod 3 jsou orientační. Nic se automaticky nemaže.

Souřadnice se interpolují jen uvnitř časově navazující dvojice jednoho úseku GPX do 8 sekund při rychlosti pod 45 m/s. Chybějící údaje zůstanou prázdné. Nejbližší silnice do 18 m, půdorys do 35 m a modelová kamera do 45 m jsou pouze kandidáti. Nástroj neumí určit orientaci kamery, automaticky rozpoznat zobrazený dům, kompenzovat drift hodin ani dopočítat 3D rozměry. Skutečné klipy DJI zatím nebyly testovány.

GIS © ČÚZK a Zeměměřický úřad (CC BY 4.0), © OpenStreetMap contributors (ODbL 1.0). Modelové záběry z V0.7.6.
