#!/usr/bin/env python3
"""Morph targety poškození pro původní Lípu 1.6 + damage.json. Kostra, rozměry a středy kol se nemění.

Vstup: Assets/Source/Vehicles/Lipa_16/Lipa_16.blend (nemění se). Síť se pouze zjemní a doplní o shape keys.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Tools/Spawns"), str(ROOT / "Tools/Interiors")]
import bpy  # noqa: E402  (musí být před bmesh)
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SRC = ROOT / "Assets/Source/Vehicles/Lipa_16/Lipa_16.blend"
OUT = ROOT / "Assets/StranciceLife/Damage"
INF = 9.0

# zóny ve voze (+X vpřed, +Y vlevo): meze x, |y| nebo y, z; směr vtlačení; hloubka [m]
ZONES = {
    "front_bumper": ((1.85, INF), (-INF, INF), (0, .78), (-1, 0, 0), .20),
    "rear_bumper": ((-INF, -1.85), (-INF, INF), (0, .80), (1, 0, 0), .17),
    "hood": ((.85, 2.0), (-.75, .75), (.72, 1.08), (-.25, 0, -1), .11),
    "roof": ((-1.3, .65), (-.75, .75), (1.33, 1.6), (0, 0, -1), .12),
    "door_fl": ((-.02, .90), (.68, .93), (.34, 1.0), (0, -1, 0), .14),
    "door_fr": ((-.02, .90), (-.93, -.68), (.34, 1.0), (0, 1, 0), .14),
    "door_rl": ((-.98, -.02), (.68, .93), (.34, 1.0), (0, -1, 0), .14),
    "door_rr": ((-.98, -.02), (-.93, -.68), (.34, 1.0), (0, 1, 0), .14),
    "fender_fl": ((.90, 1.85), (.62, .95), (.55, .98), (0, -1, -.3), .10),
    "fender_fr": ((.90, 1.85), (-.95, -.62), (.55, .98), (0, 1, -.3), .10),
    "fender_rl": ((-1.85, -.98), (.62, .95), (.55, .98), (0, -1, -.3), .10),
    "fender_rr": ((-1.85, -.98), (-.95, -.62), (.55, .98), (0, 1, -.3), .10),
}

PARTS = {  # část: (vizuál, dopad na jízdu při stavu 0, cena opravy v Kč herně, může odpadnout)
    "front_bumper": ("morph", {"drag_coefficient_mult": 1.08}, 9000, True),
    "rear_bumper": ("morph", {"drag_coefficient_mult": 1.03}, 8000, True),
    "hood": ("morph", {"drag_coefficient_mult": 1.10, "engine_cooling_mult": .9}, 12000, True),
    "doors": ("morph", {}, 14000, False),
    "fenders": ("morph", {}, 7000, False),
    "roof": ("morph", {}, 22000, False),
    "glass": ("material", {"driver_visibility_mult": .55}, 6000, False),
    "lights": ("material", {"headlight_intensity_mult": 0.0}, 4500, False),
    "wheels": ("runtime_transform", {"grip_mult": .55, "steering_pull_deg": 4.0, "max_speed_mult": .45}, 3500, True),
    "engine": ("vfx", {"engine_torque_mult": .15, "max_speed_mult": .35}, 45000, False),
    "brakes": ("none", {"brake_torque_mult": .3}, 8000, False),
    "suspension": ("runtime_transform", {"spring_rate_mult": .6, "damping_mult": .4, "steering_pull_deg": 2.5}, 15000, False),
}
MORPHS = {"doors": ["door_fl", "door_fr", "door_rl", "door_rr"],
          "fenders": ["fender_fl", "fender_fr", "fender_rl", "fender_rr"],
          "front_bumper": ["front_bumper"], "rear_bumper": ["rear_bumper"], "hood": ["hood"], "roof": ["roof"]}


def falloff(value, low, high, soft=.12):
    if value < low or value > high:
        return 0.0
    edge = min(value - low if low > -INF else soft, high - value if high < INF else soft)
    t = min(max(edge / soft, 0), 1)
    return .25 + .75 * t * t * (3 - 2 * t)


def refine(obj, max_edge=.16):
    """Rozdělí dlouhé hrany karoserie, aby šla deformovat; kola zůstávají beze změny."""
    chassis = obj.vertex_groups["chassis"].index
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    deform = bm.verts.layers.deform.active
    for _ in range(4):
        edges = [e for e in bm.edges if e.calc_length() > max_edge and all(chassis in v[deform] for v in e.verts)]
        if not edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def add_morphs(obj):
    chassis = obj.vertex_groups["chassis"].index
    body = {v.index for v in obj.data.vertices if any(g.group == chassis and g.weight > .99 for g in v.groups)}
    obj.shape_key_add(name="Basis", from_mix=False)
    stats = {}
    for name, (xr, yr, zr, direction, depth) in ZONES.items():
        key = obj.shape_key_add(name=f"dmg_{name}", from_mix=False)
        push = Vector(direction).normalized()
        moved = 0
        for index in body:
            co = obj.data.vertices[index].co
            weight = falloff(co.x, *xr) * falloff(co.y, *yr) * falloff(co.z, *zr)
            if weight <= 0:
                continue
            crumple = .8 + .4 * noise.noise(co * 3.2) + .07 * noise.noise(co * 9.0)
            key.data[index].co = co + push * (depth * weight * max(0, min(crumple, 1.25)))
            moved += 1
        stats[name] = moved
        key.value = 0.0  # výchozí váha musí být 0, jinak by se vůz importoval rozbitý
    return stats


def car():
    bpy.ops.wm.open_mainfile(filepath=str(SRC))
    mesh = bpy.data.objects["Lipa_16"]
    return mesh, bpy.data.objects["Armature"]


def config(stats):
    levels = [{"health_min": 75, "name": "bez poškození / škrábance", "morph_weight": 0.0},
              {"health_min": 50, "name": "promáčknuté", "morph_weight": .35},
              {"health_min": 25, "name": "silně poškozené", "morph_weight": .7},
              {"health_min": 0, "name": "zničené", "morph_weight": 1.0}]
    parts = {}
    for name, (visual, handling, price, detach) in PARTS.items():
        parts[name] = {
            "health": {"min": 0, "max": 100, "start": 100}, "visual": visual,
            "morph_targets": [f"dmg_{m}" for m in MORPHS.get(name, [])],
            "handling_at_zero": handling,
            "handling_rule": "multiplikátor = lerp(hodnota_při_0, 1, health/100); úhly = hodnota*(1-health/100)",
            "repair_full_czk_game": price,
            "detach": {"allowed": detach, "health_below": 10 if detach else None,
                       "status": "vyžaduje oddělit díl do vlastního meshe – neuděláno" if detach else "ne"},
        }
    parts["glass"]["material_variants"] = {"slot": "GlassDark", "below_60": "cracked (alfa maska z Textures/glass_cracks.png)",
                                           "below_20": "shattered (zvýšit krytí masky)"}
    parts["lights"]["material_variants"] = {"slots": ["Headlight", "Taillight", "Amber"], "below_40": "vypnout emisi, ztmavit"}
    parts["paint"] = {"note": "kovovost a drsnost laku podle průměrného stavu karoserie",
                      "parameters_at_zero": {"slot": "PaintBlue", "roughness": .7, "metallic": .25, "scratch_mask": 1.0}}
    parts["engine"]["vfx"] = {"below_40": "pára", "below_15": "kouř"}
    return {"vehicle": "Lipa_16", "status": "datovy navrh + morph targety; fyziku integruje Codex (Chaos se nemeni)",
            "prices": "orientační herní hodnoty, ne ceník servisu", "levels": levels,
            "damage_from_impact": {"formula": "ztráta = clamp((delta_v_kmh - 8) * 2.2 * váha_zóny, 0, 100)",
                                   "zone_weight": "1.0 pro zasaženou část, 0.35 pro sousední"},
            "parts": parts, "morph_vertex_counts": stats}


def crack_texture():
    """Alfa maska prasklin: deterministické paprsky a soustředné lomy."""
    import numpy as np
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(31)
    image = Image.new("L", (1024, 1024), 0)
    draw = ImageDraw.Draw(image)
    cx, cy = 420, 470
    rays = sorted(rng.uniform(0, math.tau, 17))
    for a in rays:
        x, y = cx, cy
        for step in range(9):
            a += rng.uniform(-.18, .18)
            nx, ny = x + 75 * math.cos(a), y + 75 * math.sin(a)
            draw.line((x, y, nx, ny), fill=int(235 - step * 18), width=3 if step < 3 else 2)
            x, y = nx, ny
    for radius in (45, 105, 190, 300):
        points = [(cx + radius * rng.uniform(.82, 1.18) * math.cos(a), cy + radius * rng.uniform(.82, 1.18) * math.sin(a)) for a in rays]
        for i, p in enumerate(points):
            if rng.random() < .75:
                draw.line((*p, *points[(i + 1) % len(points)]), fill=170, width=2)
    image.save(OUT / "glass_cracks.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mesh, armature = car()
    bones = {b.name: [round(v, 4) for v in b.head_local] for b in armature.data.bones}
    before = [list(mesh.dimensions), len(mesh.data.vertices)]
    refine(mesh)
    stats = add_morphs(mesh)
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.export_scene.gltf(filepath=str(OUT / "SK_Lipa_16_Damage.glb"), export_format="GLB", use_selection=True,
                              export_morph=True, export_skins=True, export_apply=False)
    bpy.ops.export_scene.fbx(filepath=str(OUT / "SK_Lipa_16_Damage.fbx"), use_selection=True,
                             object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                             use_mesh_modifiers=False, mesh_smooth_type="FACE")
    crack_texture()
    data = config(stats)
    data["source"] = {"file": str(SRC.relative_to(ROOT)), "bones": bones, "vertices_before": before[1],
                      "vertices_after": len(mesh.data.vertices), "dimensions_m": [round(v, 4) for v in before[0]]}
    (OUT / "damage.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("BUILD", data["source"]["vertices_before"], "->", data["source"]["vertices_after"], stats)
    verify(data)
    if "--render" in sys.argv:
        render()


def verify(data):
    errors = []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(OUT / "SK_Lipa_16_Damage.glb"))
    armature = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    mesh = max((o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.shape_keys), key=lambda o: len(o.data.vertices))
    for name, head in data["source"]["bones"].items():
        bone = armature.data.bones.get(name)
        if not bone or (armature.matrix_world @ bone.head_local - Vector(head)).length > .001:
            errors.append(f"kost {name}")
    pts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    size = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    if any(abs(a - b) > .002 for a, b in zip(size, data["source"]["dimensions_m"])):
        errors.append(f"rozměry {size}")
    keys = mesh.data.shape_keys.key_blocks
    wheel_groups = {g.index for g in mesh.vertex_groups if g.name.startswith("wheel")}
    wheels = [v.index for v in mesh.data.vertices if any(g.group in wheel_groups and g.weight > .5 for g in v.groups)]
    if any(abs(k.value) > 1e-6 for k in keys[1:]):
        errors.append("výchozí váhy morph targetů nejsou nulové")
    report = {}
    for name in ZONES:
        key = keys.get(f"dmg_{name}")
        if key is None:
            errors.append(f"chybí morph {name}")
            continue
        deltas = [(key.data[i].co - keys[0].data[i].co).length for i in range(len(mesh.data.vertices))]
        report[name] = {"max_m": round(max(deltas), 3), "vertices": sum(d > .002 for d in deltas)}
        if max(deltas) < .02:
            errors.append(f"morph {name} téměř nic nedeformuje")
        if any(deltas[i] > .0005 for i in wheels):
            errors.append(f"morph {name} hýbe kolem")
    result = {"errors": errors, "bones": len(armature.data.bones), "morphs": report,
              "fbx_bytes": (OUT / "SK_Lipa_16_Damage.fbx").stat().st_size,
              "glb_bytes": (OUT / "SK_Lipa_16_Damage.glb").stat().st_size,
              "unreal_import": "neovereno"}
    (OUT / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("VERIFY chyb:", len(errors), errors, report)


def render():
    import bl
    import render as R
    import scene as S
    from mathutils import Matrix
    for label, weight in (("pred", 0.0), ("po", 1.0)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(OUT / "SK_Lipa_16_Damage.glb"))
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.data.shape_keys:
                for key in o.data.shape_keys.key_blocks[1:]:
                    key.value = 0.0
                    if key.name.split("dmg_")[-1] in ("front_bumper", "hood", "door_fl", "fender_fl", "roof"):
                        key.value = weight
        R.setup(samples=32)
        bpy.ops.mesh.primitive_plane_add(size=40)
        bpy.context.object.data.materials.append(bl.material("floor_concrete"))
        sun = bpy.data.lights.new("s", "SUN")
        sun.energy = 2.5
        obj = bpy.data.objects.new("s", sun)
        obj.rotation_euler = (math.radians(40), math.radians(20), 0)
        bpy.context.scene.collection.objects.link(obj)
        S.add_camera((5.0, 3.9, 2.4), (0.2, 0, .7), 45)
        S.render(OUT / f"Previews/lipa_{label}.jpg", res=(960, 540), samples=32)


if __name__ == "__main__":
    main()
