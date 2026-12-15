#!/usr/bin/env python3
"""Vyrobí GLB knihovnu modulů, sedm interiérů a jejich JSON popisy. Vyžaduje bpy (pip) nebo Blender 4.3+."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bl  # noqa: E402
import modules as M  # noqa: E402
from decor import DECOR  # noqa: E402
from rooms import DECOR_ITEMS, HOMES, NO_RADIATOR, ROOMS  # noqa: E402

T = .15  # tloušťka obvodové stěny
DOOR_H, GATE_H = 2.05, 3.0


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def opening_span(kind, height):
    return {"door": (0.0, DOOR_H), "gate": (0.0, GATE_H), "window": (.9, 2.2), "shopwindow": (.45, 2.4)}[kind]


def wall_segments(part, mat, along_x, fixed, length, height, openings, thick, start=0.0, skirting=()):
    """Stěna se skutečnými otvory: pilíře, parapet a nadpraží jako samostatné kvádry.

    `skirting` jsou směry (±1) stran stěny, na kterých běží soklová lišta mimo dveře."""
    def box(a, b, z0, z1):
        if b - a <= 1e-4 or z1 - z0 <= 1e-4:
            return
        mid = start + (a + b) / 2
        if along_x:
            part.box(mat, mid, fixed, z0, b - a, thick, z1 - z0)
        else:
            part.box(mat, fixed, mid, z0, thick, b - a, z1 - z0)
        if z0 == 0:
            for side in skirting:
                face = fixed + side * (thick / 2 + .006)
                if along_x:
                    part.box("trim", mid, face, 0, b - a, .012, .07)
                else:
                    part.box("trim", face, mid, 0, .012, b - a, .07)

    cursor = 0.0
    for offset, width, kind in sorted(openings):
        a, b = offset - width / 2, offset + width / 2
        z0, z1 = opening_span(kind, height)
        box(cursor, a, 0, height)
        box(a, b, 0, z0)
        box(a, b, z1, height)
        cursor = b
    box(cursor, length, 0, height)


def module_objects(name):
    fn, _, _, _ = M.MODULES[name]
    part = bl.Part()
    fn(part)
    return part.object(name)


def build_library():
    out = bl.ASSETS / "Modules"
    catalog = {}
    for name, (fn, colliders, points, lod) in M.MODULES.items():
        bl.reset()
        obj = module_objects(name)
        bpy.context.view_layer.update()
        lo, hi = bl.bounds([obj])
        obj["interaction_points"] = json.dumps(points)
        bl.export_glb(out / f"SM_{name}.glb", [obj])
        catalog[name] = {"file": f"SM_{name}.glb", "size_m": [round(hi[i] - lo[i], 3) for i in range(3)],
                         "bounds_min": lo, "bounds_max": hi, "pivot": "střed půdorysu na podlaze",
                         "colliders_box_xyz_wdh": colliders, "interaction_points": points,
                         "materials": [m.name for m in obj.data.materials], "lod": lod}
    # stavební prvky
    for name, builder in {
        "wall_2m": lambda p: p.box("plaster_white", 0, 0, 0, 2.0, T, 3.0),
        "floor_2x2": lambda p: p.box("floor_tile", 0, 0, -.1, 2.0, 2.0, .1),
        "ceiling_2x2": lambda p: p.box("plaster_white", 0, 0, 0, 2.0, 2.0, .08),
        "window_120": lambda p: M.window(p),
    }.items():
        bl.reset()
        part = bl.Part()
        builder(part)
        obj = part.object(name)
        bpy.context.view_layer.update()
        lo, hi = bl.bounds([obj])
        bl.export_glb(out / f"SM_{name}.glb", [obj])
        catalog[name] = {"file": f"SM_{name}.glb", "size_m": [round(hi[i] - lo[i], 3) for i in range(3)],
                         "bounds_min": lo, "bounds_max": hi, "pivot": "střed v ose stěny/desky na úrovni 0",
                         "colliders_box_xyz_wdh": [] if name == "window_120" else
                         [[0, 0, lo[2], round(hi[0] - lo[0], 3), round(hi[1] - lo[1], 3), round(hi[2] - lo[2], 3)]],
                         "interaction_points": {}, "materials": [m.name for m in obj.data.materials], "lod": "bez LOD"}
    bl.reset()
    frame, leaf = M.door(None)
    f, l = frame.object("door_frame"), leaf.object("door_leaf")
    l.location.x = -.45
    l.parent = f
    bl.export_glb(out / "SM_door_090.glb", [f, l])
    catalog["door_090"] = {"file": "SM_door_090.glb", "size_m": [1.04, .2, 2.12], "pivot": "rám: střed otvoru na podlaze; "
                           "křídlo: osa pantu (x=-0,45)", "colliders_box_xyz_wdh": [[0, 0, 0, .9, .05, 2.05]],
                           "interaction_points": {"open": [0, -.6, 1.0]}, "materials": ["trim", "wood_furniture"],
                           "lod": "bez LOD; křídlo rotovat kolem Z pantu"}
    dump(out / "modules.json", {"units": "m", "up": "Z v popisu, GLB má podle glTF osu Y nahoru", "modules": catalog})
    return catalog


def build_room(key, spec, catalog):
    bl.reset()
    w, d, h = spec["w"], spec["d"], spec["h"]
    objects, placements, points, colliders = [], [], [], []

    def add(part, name):
        obj = part.object(name)
        objects.append(obj)
        return obj

    floor = bl.Part()
    floor.box(spec["floor"], w / 2, d / 2, -.1, w + 2 * T, d + 2 * T, .1)
    add(floor, "floor")
    ceiling = bl.Part()
    ceiling.box("plaster_white", w / 2, d / 2, h, w + 2 * T, d + 2 * T, .08)
    add(ceiling, "ceiling")

    walls = {"S": (True, -T / 2, w), "N": (True, d + T / 2, w), "W": (False, -T / 2, d), "E": (False, w + T / 2, d)}
    for side, (along_x, fixed, length) in walls.items():
        part = bl.Part()
        openings = spec["openings"].get(side, [])
        inward = 1 if side in "SW" else -1
        wall_segments(part, spec["wall"], along_x, fixed, length, h, openings, T,
                      skirting=() if spec["wall"] == "brick" else (inward,))
        # rohy
        for c in (-T / 2, length + T / 2):
            if along_x:
                part.box(spec["wall"], c, fixed, 0, T, T, h)
        add(part, f"wall_{side}")
        for index, (offset, width, kind) in enumerate(openings):
            x, y = (offset, fixed) if along_x else (fixed, offset)
            yaw = 0 if along_x else math.pi / 2
            name = f"{kind}_{side}{index}"
            part = bl.Part()
            z0, z1 = opening_span(kind, h)
            if kind in ("window", "shopwindow"):
                M.window(part, width, z1 - z0, z0, "trim" if kind == "window" else "metal_dark")
                obj = add(part, name)
                obj.location = (x, y, 0)
                obj.rotation_euler.z = yaw + (math.pi if side in "NW" else 0)
                colliders.append({"name": name, "center": [x, y, (z0 + z1) / 2],
                                  "size": [width, .1, z1 - z0] if along_x else [.1, width, z1 - z0]})
            elif kind == "door":
                frame, leaf = M.door(None, width - .08, DOOR_H - .08)
                f, lf = add(frame, name + "_frame"), add(leaf, name + "_leaf")
                f.location = (x, y, 0)
                f.rotation_euler.z = yaw
                lf.parent = f
                lf.location.x = -(width - .08) / 2
                lf["hinge"] = "rotace kolem lokální osy Z"
                points.append({"id": name, "action": "enter_exit", "pos": [x, y, 0]})
            else:  # vrata: vyrolovaná nahoře
                part.box("zinc", 0, 0, GATE_H - .35, width, .2, .35)
                for sx in (-width / 2 + .03, width / 2 - .03):
                    part.box("metal_dark", sx, 0, 0, .06, .12, GATE_H)
                obj = add(part, name)
                obj.location = (x, y, 0)
                points.append({"id": name, "action": "enter_exit", "pos": [x, y, 0]})

    for index, (x0, y0, x1, y1, doors) in enumerate(spec["partitions"]):
        along_x = y0 == y1
        length = (x1 - x0) if along_x else (y1 - y0)
        part = bl.Part()
        openings = [(o, 1.0, "door") for o in doors]
        wall_segments(part, spec["wall"], along_x, y0 if along_x else x0, length, h, openings, .1,
                      x0 if along_x else y0, skirting=(-1, 1))
        add(part, f"partition_{index}")

    # sdílené meshe: každý typ modulu vznikne jednou a dál se instancuje
    prototypes = {}
    for number, (name, x, y, yaw) in enumerate(spec["items"]):
        if name not in prototypes:
            prototypes[name] = obj = module_objects(name)
        else:
            obj = prototypes[name].copy()
            bpy.context.scene.collection.objects.link(obj)
        obj.name = f"{name}_{number:02d}"
        obj.location = (x, y, 0)
        a = math.radians(yaw)
        obj.rotation_euler.z = a
        objects.append(obj)
        placements.append({"id": obj.name, "module": name, "pos": [x, y, 0], "yaw_deg": yaw})

        def rot(px, py):
            return (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))

        for label, (px, py, pz) in M.MODULES[name][2].items():
            rx, ry = rot(px, py)
            points.append({"id": f"{obj.name}.{label}", "action": label, "pos": [round(rx, 3), round(ry, 3), pz]})
        for px, py, pz, cw, cd, ch in M.MODULES[name][1]:
            rx, ry = rot(px, py)
            sw, sd = abs(cw * math.cos(a)) + abs(cd * math.sin(a)), abs(cw * math.sin(a)) + abs(cd * math.cos(a))
            colliders.append({"name": obj.name, "center": [round(rx, 3), round(ry, 3), round(pz + ch / 2, 3)],
                              "size": [round(sw, 3), round(sd, 3), ch]})

    decor_items = list(DECOR_ITEMS.get(key, ()))
    # topení a závěsy k oknům, pokud před nimi nestojí nábytek
    for side, openings in spec["openings"].items():
        for offset, width, kind in openings:
            if kind != "window" or key in NO_RADIATOR:
                continue
            x, y, yaw = {"S": (offset, 0, 180), "N": (offset, d, 0), "W": (0, offset, 90), "E": (w, offset, -90)}[side]
            px, py = min(max(x, .25), w - .25), min(max(y, .25), d - .25)
            blocked = any(abs(c["center"][0] - px) < c["size"][0] / 2 + (.5 if side in "SN" else .02)
                          and abs(c["center"][1] - py) < c["size"][1] / 2 + (.02 if side in "SN" else .5)
                          for c in colliders if "window" not in c["name"])
            if not blocked:
                decor_items.append(("radiator", x, y, 0, yaw))
                if key in HOMES:
                    decor_items.append(("curtains", x, y, 0, yaw))

    decor_placements = []
    for number, (name, x, y, z, yaw) in enumerate(decor_items):
        if name not in prototypes:
            part = bl.Part()
            DECOR[name][0](part)
            prototypes[name] = obj = part.object(name)
        else:
            obj = prototypes[name].copy()
            bpy.context.scene.collection.objects.link(obj)
        obj.name = f"{name}_d{number:02d}"
        a = math.radians(yaw)
        obj.location, obj.rotation_euler.z = (x, y, z), a
        objects.append(obj)
        decor_placements.append({"id": obj.name, "prop": name, "pos": [x, y, z], "yaw_deg": yaw})
        for px, py, pz, cw, cd, ch in DECOR[name][1]:
            rx, ry = x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
            sw, sd = abs(cw * math.cos(a)) + abs(cd * math.sin(a)), abs(cw * math.sin(a)) + abs(cd * math.cos(a))
            colliders.append({"name": obj.name, "center": [round(rx, 3), round(ry, 3), round(z + pz + ch / 2, 3)],
                              "size": [round(sw, 3), round(sd, 3), ch]})

    nx, ny = max(1, round(w / 3.5)), max(1, round(d / 3.0))
    lights = []
    for i in range(nx):
        for j in range(ny):
            pos = [round(w * (i + .5) / nx, 2), round(d * (j + .5) / ny, 2), h]
            part = bl.Part()
            M.MODULES["ceiling_light"][0](part)
            obj = add(part, f"light_{i}{j}")
            obj.location = pos
            lights.append({"pos": pos, "type": "area", "size_m": [.94, .24], "suggested_lumen": 3000, "kelvin": 4000})

    bl.export_glb(bl.ASSETS / f"Interiors/{key}/{key}.glb", objects)
    meta = {"id": key, "title": spec["title"], "location_id": spec["location"], "layout_status": "fiktivni",
            "size_m": [w, d, h], "local_axes": "X délka, Y hloubka, Z nahoru; počátek v JZ rohu vnitřku",
            "glb_note": "GLB je v konvenci glTF (Y nahoru); souřadnice níže jsou Z-up jako v Blenderu",
            "openings": spec["openings"], "partitions": spec["partitions"], "placements": placements,
            "decor_placements": decor_placements,
            "interaction_points": points, "colliders": colliders, "lights": lights,
            "collision_note": "návrh: UCX kvádry z 'colliders' + stěny/podlaha jako complex-as-simple",
            "lod": "celá místnost LOD0; z exteriéru ji nenačítat (level streaming / sublevel)"}
    dump(bl.ASSETS / f"Interiors/{key}/{key}.json", meta)
    print(key, len(objects), "objektů,", len(points), "interakcí")


def main():
    catalog = build_library()
    for key, spec in ROOMS.items():
        build_room(key, spec, catalog)


if __name__ == "__main__":
    main()
