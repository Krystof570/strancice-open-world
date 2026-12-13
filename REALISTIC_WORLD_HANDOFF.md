# Strančice Open World V0.7

Vizuální větev `work/v07-realistic-strancice`, výchozí integrace `e80af9b`.

## Výchozí scéna a materiály

Z kořene repozitáře spusť přípravu zdrojového světa a render v Blenderu 4.3.2. Pokud je sestavená zdrojová scéna už přítomná, první příkaz přeskoč.

```text
python Tools/Blender/CompleteWorld/package_scene.py --help
python Tools/Blender/RealisticWorld/make_surfaces.py
blender -b -t 6 --python-exit-code 1 --python Tools/Blender/RealisticWorld/render_world.py -- --camera Square
```

Stav před změnou obsahuje stávající scénu V0.4.3 a šest předešlých sad fasád V0.5.1. Je to audit vizuálních 3D podkladů v Blenderu. Běh Unreal projektu je samostatný krok. Všechny metry vychází ze stejného počátku UTM 33N a Bpv `[475997, 5533933, 425]`.

Sedm sdílených sad je v `Assets/Source/RealisticWorld/Materials`. V UE zapni sRGB jen pro barevnou mapu. Pro normálu použij kompresi Normalmap a převrať zelený kanál, protože je zdroj OpenGL. Pak přiřaď kanály podle `surfaces.json`.
