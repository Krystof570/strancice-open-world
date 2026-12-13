# Strančice Open World V0.7

Vizuální větev `work/v07-realistic-strancice`, výchozí integrace `e80af9b`.

## Výchozí scéna a materiály

Z kořene repozitáře spusť přípravu zdrojového světa a render v Blenderu 4.3.2. Pokud je sestavená zdrojová scéna už přítomná, první příkaz přeskoč.

```text
python Tools/Blender/CompleteWorld/package_scene.py
python Tools/Blender/RealisticWorld/make_surfaces.py
blender -b -t 6 --python-exit-code 1 --python Tools/Blender/RealisticWorld/render_world.py -- --view Square
```

Stav před změnou obsahuje stávající scénu V0.4.3 a šest předešlých sad fasád V0.5.1. Je to audit vizuálních 3D podkladů v Blenderu. Běh Unreal projektu je samostatný krok. Všechny metry vychází ze stejného počátku UTM 33N a Bpv `[475997, 5533933, 425]`.

Sedm sdílených sad je v `Assets/Source/RealisticWorld/Materials`. V UE zapni sRGB jen pro barevnou mapu. Pro normálu použij kompresi Normalmap a převrať zelený kanál, protože je zdroj OpenGL. Pak přiřaď kanály podle `surfaces.json`.

## Modulární fasády

`Assets/Source/RealisticWorld/Facades/facades.json` mapuje 826 domů na 50 dlaždic po 192 m. Pokrývá sedm typů omítek a oken, střechy se třemi skupinami povrchů, oplechování, sokly, vybrané balkony a další vystupující detaily. Identita tří obchodů a školy vychází z evidovaných kotev. Fasády a výlohy jsou vzhledové aproximace. Půdorysy, výškový obal střech a poloha zůstávají z existujícího světa. Při integraci nanes nové materiály a u položek `original_frames` skryj staré vizuální výplně oken, aby byly vidět nové.

```text
python Tools/Blender/RealisticWorld/restore_sources.py Assets/Source/RealisticWorld/Facades/Streetscape.blend.parts.json
blender -b -t 6 --python-exit-code 1 --python Tools/Blender/RealisticWorld/audit_exports.py -- Facades
```

`Streetscape.blend` po obnově otevři přímo v Blenderu. 100 exportů FBX je připravených i pro import bez Blenderu. Každý FBX má lokální pivot své 192m dlaždice. Při umístění v UE přičti přesný `anchor_ue_cm` z manifestu, jednotky 1 m → 100 cm. Materiály sdílej mezi dlaždicemi, názvy slotů zůstávají v exportu. Importuj LOD0 a LOD1 na stejný pivot. Dlaždice s identickým počtem trojúhelníků už používají úsporný model, stačí LOD0. Použij sekce dle materiálu a po ladění vzdáleností jejich HLOD. Dekorativní FBX fasád nemají vlastní kolizi.

Pro opětovné vytvoření použij existující `Tools/Blender/CompleteWorld/prepare_scene.py`, potom spusť `build_streetscape.py` v Blenderu a případně znovu rozděl zdroj `restore_sources.py --split`.

## Ulice, nádraží a jeden společný Blend

```text
blender -b -t 6 --python-exit-code 1 --python Tools/Blender/RealisticWorld/save_world.py
blender -b -t 6 --python-exit-code 1 --python Tools/Blender/RealisticWorld/audit_exports.py -- Public
```

Otevři `Saved/V07/Strancice_V07.blend`. Ze zdrojových scén sestaví 1:1 zobrazení s původní geometrií a osmi pojmenovanými kamerami. Volba `-- --variant Night`, `Rain` nebo `Winter` uloží vzhledovou variantu. Rain nastavuje mokré povrchy a difuzní oblohu. Winter je mrazivá povrchová varianta. Tyto varianty neobsahují dynamické srážky ani simulaci.

`Assets/Source/RealisticWorld/Public/PublicRealm.blend` je editovatelná georeferencovaná sada. Pro FBX použij `groups[].anchor_ue_cm`, GLB s příponou `_Prototype` mají vlastní metrový počátek a jsou vhodné pro opakované instance. Rozmístění najdeš v `placements`, světla v `lights`. Všechna tato umístění zaznamenej jako vizuální aproximace a dekorativní objekty importuj bez kolize. Přístřešky využívají blízkost skutečných zastávek uvedených v geodatech. Pozice ani konkrétní umístění jejich vybavení se nepoužívají jako nové zdroje geodat.

Nahraď starý vizuální nadchod `Station_Footbridge` a přístřešek `Station_Canopy` podle sekce `hide_baseline_preview`. Staniční grafika využívá zděděné kotvy a referenční výšky. Trakční vedení přidává vizuální úsek nad třemi existujícími osami kolejí. Původní koleje, jejich geometrie a její rozchod 1,435 m zůstávají z předchozí etapy. Nástupiště mají zpřesněný vizuál přístřešku, hodinové a informační prvky z původní scény a nový panel. Výhybky a výšky nástupišť vyžadují podrobnější referenci.
