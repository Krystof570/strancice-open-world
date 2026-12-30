# Geometrie V0.8.4A

Vstupem je offline webová [V0.8.3](../v083/README.md) z 4d96015. Generátor kontroluje značky zdrojové verze, upravuje podklady pro povrchy a vkládá samostatné skupiny geometrie. Nezasahuje do knihovny materiálů ani rendereru. Závislosti jsou Python 3, NumPy, SciPy, Shapely 2.1 nebo novější, Node, playwright-core a Chrome. CHROMIUM_PATH je cesta k prohlížeči. Spouštěj z kořene repozitáře.

```sh
D=Tools/Blender/Playable/v084-architecture
python "$D/build.py"
node "$D/export.cjs"
node "$D/audit.cjs" V083
node "$D/audit.cjs" V084A
node "$D/rides.cjs" Saved/Review/rides84.json
python "$D/regression.py"
node "$D/views.cjs" V083
node "$D/views.cjs" V084A
node Tools/Blender/Playable/v081/perf.cjs V083 V084A
python "$D/report.py"
python "$D/surfaces.py"
python "$D/gallery.py"
node "$D/gallery-test.cjs"
```

Soubor report.py srovnává předchozí sjednocený audit auditV083core.json nebo nově změřený auditV083.json s auditV084A.json. Měření před a po musí používat stejnou projekci, dopravní síť a konvenci vzorkování. Souřadnice X směřuje na východ, Z na jih, Y je výška nad referencí 425 m. Export ukládá modely v metrech, s lokálními pozicemi a posunem kořene. Uvnitř souboru GLB má každá součást vlastní uzel. Mapování UV je plošné s jednotkou 1 m. Barvy v exportu jsou náhradní, semantiku určuje extras.slot. GLB obsahuje nově generované komponenty, bez dřívějších objemů v centru, dopravní sítě a překryvů dlažby. Neimportovat podruhé přes stejnou geometrii ve hře.

## Spojení s grafikou

Grafické soubory lze mít v samostatné pracovní kopii. Následující příkazy zpracují stejný základ v dočasné složce, nejdřív architekturu a potom beze změny původní generátor grafiky. Další závislost je Pillow. Bez parametru hledá combine.py vedlejší adresář v084. Ověřená verze je 4f0e24b z codex/v084-visual-overhaul.

```sh
python "$D/combine.py" /path/to/graphics/Tools/Blender/Playable/v084
node "$D/views.cjs" V084_combined school estate steps square civic park passage green industry
python "$D/gallery.py"
```

Vznikne Saved/Review/Strancice_V084_combined.html. Při aktualizaci větve ověř zejména pořadí konstrukce doplňkových lamp a kolizí. Po sestavení obou variant a přípravě galerie vytvoří release.py ověřené ZIP soubory. Sestavení je oddělené od historie větví. Hlavní verzí pro samostatné ověření geometrie zůstává Strancice_V084A.html.

## Reference a distribuce

Galerie v docs používá výhradně snímky hry. Volba gallery.py --local vyžaduje místní dřívější katalog a index. Vytvoří mimo Git soukromý prohlížeč s odkazy na anonymizované fotografie. Ten ani původní obrazové podklady do archivu nepatří. Půdorysy, ortofoto a směry hran parcel © ČÚZK. Komunikace a doplňkové obrysy © OpenStreetMap contributors, ODbL. [Vyhodnocení](../../../../docs/v084-architecture/README.md)
