#!/usr/bin/env python3
"""Referenční vizuální balík pro náměstí Emila Kolbena.

Vyrobí modulární fasádní a uliční prvky (GLB), rozmístí je proti skutečné geometrii scény (paprsky),
uloží samostatný overlay GLB + JSON s UE souřadnicemi a s --render porovnání před/po.
Původní scéna se nemění.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Tools/Spawns"), str(ROOT / "Tools/Interiors"), str(ROOT / "Tools/RealLocations")]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bl  # noqa: E402
import geo  # noqa: E402
import modules as M  # noqa: E402
import scene as S  # noqa: E402

OUT = bl.ASSETS / "Namesti"
SQUARE = (915.9, -970.0)  # střed prostranství (Blender m), poblíž spawn-free-life
BUILDINGS = ("Namesti_Sever", "Namesti_Jih", "Namesti_Vychod")

# barvy FLAT doplněné pro exteriér
bl.FLAT.update({"awning_red": ((150, 44, 40), .85, 0, 1), "awning_green": ((44, 88, 66), .85, 0, 1),
                "lamp_glass": ((250, 226, 170), .2, 0, 1)})


def bollard(p):
    p.cyl("metal_dark", 0, 0, 0, .065, .9, 12)
    p.cyl("zinc", 0, 0, .78, .072, .05, 12)


def litter_bin(p):
    p.cyl("metal_dark", 0, 0, .08, .23, .78, 16)
    p.cyl("zinc", 0, 0, .86, .25, .05, 16)
    p.cyl("metal_dark", 0, 0, 0, .06, .1, 8)


def planter(p):
    p.box("plinth_stone", 0, 0, 0, 1.2, .5, .48)
    p.box("frame_brown", 0, 0, .46, 1.08, .38, .03)
    for i in range(7):
        x = -.45 + i * .15
        p.cyl("leaf", x, .04 * (i % 3 - 1), .48, .12, .16 + .05 * (i % 2), 7)
        p.cyl(("red", "yellow", "cream")[i % 3], x + .03, -.08 + .05 * (i % 2), .6, .035, .05, 6)


def bike_rack(p):
    for i in range(5):
        x = -1.0 + i * .5
        for y in (-.3, .3):
            p.cyl("zinc", x, y, 0, .022, .75, 8)
        p.cyl("zinc", x, 0, .75, .022, .62, 8, axis="Y")


def cafe_set(p):
    p.cyl("metal_dark", 0, 0, 0, .22, .03, 12)
    p.cyl("metal_dark", 0, 0, .03, .025, .7, 8)
    p.cyl("metal", 0, 0, .72, .36, .025, 20)
    p.cyl("metal_dark", 0, 0, .74, .02, 1.45, 8)
    seg = 8
    ring = [(1.15 * math.cos(i * math.tau / seg), 1.15 * math.sin(i * math.tau / seg), 2.05) for i in range(seg)]
    p.poly("awning_red", ring + [(0, 0, 2.4)], [(i, (i + 1) % seg, seg) for i in range(seg)])
    for side in (-1, 1):
        y = side * .68
        for x in (-.18, .18):
            for dy in (-.18, .18):
                p.box("metal_dark", x, y + dy, 0, .03, .03, .44)
        p.box("wood_furniture", 0, y, .44, .42, .42, .03)
        p.box("wood_furniture", 0, y + side * .19, .47, .4, .03, .4)


def street_lamp(p):
    p.cyl("metal_dark", 0, 0, 0, .11, .5, 12)
    p.cyl("metal_dark", 0, 0, .5, .055, 3.3, 12)
    p.cyl("lamp_glass", 0, 0, 3.8, .17, .34, 8)
    p.cyl("metal_dark", 0, 0, 4.14, .24, .06, 8)
    p.cyl("metal_dark", 0, 0, 4.2, .09, .12, 8)


def wall_lamp(p):  # pivot na líci stěny, svítidlo vyčnívá k −Y
    p.box("metal_dark", 0, -.015, -.12, .12, .03, .24)
    p.box("metal_dark", 0, -.11, .06, .03, .2, .025)
    p.box("lamp_glass", 0, -.21, -.11, .14, .14, .18)
    p.box("metal_dark", 0, -.21, .07, .2, .2, .04)


def awning(p):  # pivot na líci stěny v úrovni horního závěsu, šířka 1,8 m
    n, w, depth, drop = 9, 1.8, .95, .42
    for i in range(n):
        x0, x1 = -w / 2 + i * w / n, -w / 2 + (i + 1) * w / n
        mat = "awning_red" if i % 2 else "cream"
        p.poly(mat, [(x0, 0, 0), (x1, 0, 0), (x1, -depth, -drop), (x0, -depth, -drop)], [(0, 1, 2, 3)])
        p.poly(mat, [(x0, -depth, -drop), (x1, -depth, -drop), (x1, -depth, -drop - .16), (x0, -depth, -drop - .16)],
               [(0, 1, 2, 3)])
    for x in (-w / 2, w / 2):
        p.cyl("metal_dark", x, -depth / 2, -drop, .015, depth, 6, axis="Y")


def ac_unit(p):
    p.box("plastic_white", 0, -.16, 0, .85, .3, .55)
    p.cyl("metal_dark", -.14, -.315, .28, .2, .012, 18, axis="Y")
    for x in (-.3, .3):
        p.box("metal", x, -.15, -.05, .04, .3, .05)


def notice_board(p):
    for x in (-.65, .65):
        p.box("metal_dark", x, 0, 0, .07, .07, 1.95)
    p.box("wood_furniture", 0, 0, .9, 1.3, .05, .95)
    for i, (x, z, w, h) in enumerate(((-.38, 1.45, .38, .3), (.12, 1.38, .46, .37), (-.3, 1.0, .5, .3), (.4, .99, .3, .32))):
        p.box("trim" if i % 2 == 0 else "yellow", x, -.03, z, w, .006, h)
    p.box("roof_tile", 0, 0, 1.95, 1.55, .3, .09)


def shopfront(p):  # výkladní modul 2,4 m; pivot na líci stěny na podlaze
    p.box("plinth_stone", 0, -.06, 0, 2.4, .12, .42)
    for x in (-1.17, -.4, 1.17):
        p.box("metal_dark", x, -.05, .42, .07, .1, 2.08)
    p.box("metal_dark", 0, -.05, 2.5, 2.4, .1, .09)
    p.box("glass_dark", .385, -.02, .42, 1.5, .02, 2.08)
    p.box("glass_dark", -.785, -.02, .42, .7, .02, 2.08)
    p.box("metal", -.5, -.11, 1.0, .03, .03, .5)
    p.box("frame_brown", 0, -.07, 2.59, 2.4, .08, .36)


def downpipe(p):
    p.cyl("zinc", 0, -.08, 0, .05, 3.0, 10)
    for z in (.4, 1.5, 2.6):
        p.box("metal_dark", 0, -.04, z, .13, .1, .035)
    p.box("zinc", 0, -.15, 0, .12, .2, .09)


KIT = {f.__name__: f for f in (bollard, litter_bin, planter, bike_rack, cafe_set, street_lamp, wall_lamp, awning,
                               ac_unit, notice_board, shopfront, downpipe)}
KIT["bench"] = M.MODULES["bench"][0]


def make(name):
    part = bl.Part()
    KIT[name](part)
    return part.object(name)


def build_kit():
    catalog = {}
    for name in KIT:
        bl.reset()
        obj = make(name)
        bpy.context.view_layer.update()
        lo, hi = bl.bounds([obj])
        path = OUT / f"SM_{name}.glb"
        bl.export_glb(path, [obj])
        catalog[name] = {"file": path.name, "bounds_min": lo, "bounds_max": hi,
                         "triangles": sum(len(p.vertices) - 2 for p in obj.data.polygons),
                         "materials": [m.name for m in obj.data.materials],
                         "collision": "kapsle/kvádr" if name in ("bollard", "litter_bin", "planter", "bench",
                                                                  "notice_board", "street_lamp", "bike_rack") else "bez kolize",
                         "lod": "LOD1 od 25 m vypustit detaily < 5 cm; cull od 120 m"}
    return catalog


def flat_spot(x, y, radius):
    """Volné a rovné místo: paprsky dolů ve středu a po obvodu; jen dlažba/terén, nic nad hlavou."""
    heights = []
    for dx, dy in [(0, 0)] + [(radius * math.cos(k * math.tau / 8), radius * math.sin(k * math.tau / 8)) for k in range(8)]:
        hit, obj = S.cast((x + dx, y + dy, 80), (0, 0, -1))
        if hit is None or not (obj.name.startswith(("SM_Walk", "DMR")) or "Paving" in obj.name):
            return None
        heights.append(hit.z)
    if max(heights) - min(heights) > .18:
        return None
    for k in range(12):
        hit, _ = S.cast((x, y, heights[0] + .6), (math.cos(k * math.tau / 12), math.sin(k * math.tau / 12), 0), radius + .35)
        if hit:
            return None
    return heights[0]


def furniture():
    wanted = [("street_lamp", .4, 6), ("bench", 1.0, 5), ("litter_bin", .4, 4), ("planter", .75, 8),
              ("cafe_set", 1.3, 3), ("bollard", .25, 10), ("bike_rack", 1.2, 1), ("notice_board", .8, 1)]
    taken, placed = [(915.947, -980.847, 3.0), (912.4, -987.9, 5.0), (914.5, -983.5, 3.5)], []  # spawn a jeho kamera volné
    for name, radius, count in wanted:
        found = 0
        candidates = sorted(((SQUARE[0] + i * 1.1, SQUARE[1] + j * 1.1) for i in range(-24, 25) for j in range(-24, 25)),
                            key=lambda c: (math.dist(c, SQUARE) // 6, (c[0] * 7.13 + c[1] * 3.71) % 1))
        for x, y in candidates:
            if found >= count:
                break
            gap = {"street_lamp": 9.0, "bollard": 1.5}.get(name, 2.6)
            if any(math.dist((x, y), (a, b)) < radius + r + (gap if n == name else .7)
                   for a, b, r, n in ((*t, "") if len(t) == 3 else t for t in taken)):
                continue
            z = flat_spot(x, y, radius)
            if z is None:
                continue
            yaw = math.atan2(SQUARE[1] - y, SQUARE[0] - x) + math.pi / 2  # čelo (−Y) ke středu
            taken.append((x, y, radius, name))
            placed.append((name, (x, y, z), yaw))
            found += 1
        print(name, found, "/", count)
    return placed


def facade_hits(collection):
    """Vodorovnými paprsky z prostranství najde líc fasády a jeho normálu."""
    objects = set(bpy.data.collections[collection].all_objects)
    pts = [o.matrix_world @ Vector(c) for o in objects if o.type == "MESH" for c in o.bound_box]
    center = sum(pts, Vector()) / len(pts)
    direction = Vector((center.x - SQUARE[0], center.y - SQUARE[1], 0)).normalized()
    side = Vector((-direction.y, direction.x, 0))
    ground, _ = S.cast((center.x - direction.x * 22, center.y - direction.y * 22, 80), (0, 0, -1))
    hits = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for step in range(-12, 13):
        origin = Vector((center.x, center.y, 0)) - direction * 30 + side * (step * 1.3)
        g, _ = S.cast((origin.x + direction.x * 14, origin.y + direction.y * 14, 80), (0, 0, -1))
        base = g.z if g else ground.z
        ok, location, normal, _, obj, _ = bpy.context.scene.ray_cast(depsgraph, Vector((origin.x, origin.y, base + 3.15)),
                                                                     direction, distance=60)
        if ok and obj in objects and abs(normal.z) < .1 and normal.dot(direction) < -.5:
            hits.append((location.copy(), normal.copy(), base))
    return hits


def facade_attachments():
    placed = []
    for collection in BUILDINGS:
        hits = facade_hits(collection)
        print(collection, "zásahů fasády", len(hits))
        for index, (location, normal, base) in enumerate(hits):
            yaw = math.atan2(normal.y, normal.x) + math.pi / 2
            pos = location + normal * .02
            if index % 4 == 1:
                placed.append(("awning", (pos.x, pos.y, base + 3.2), yaw))
            elif index % 4 == 3:
                placed.append(("wall_lamp", (pos.x, pos.y, base + 2.7), yaw))
            if index in (0, len(hits) - 1):
                placed.append(("downpipe", (pos.x, pos.y, base), yaw))
            if index == len(hits) // 2:
                placed.append(("ac_unit", (pos.x, pos.y, base + 3.5), yaw))
    return placed


def upgrade_materials():
    """Náhrada jednobarevných materiálů PBR variantami s opotřebením (jen v této kopii scény)."""
    swaps = {"Namesti_Sever": {"LimeWhite": "plaster_white", "SchoolClad": "brick", "RoofRed": "roof_tile"},
             "Namesti_Jih": {"LimeWhite": "plaster_sage", "Ochre": "plaster_ochre", "RoofRed": "roof_tile",
                             "DarkStone": "plinth_stone"},
             "Namesti_Vychod": {"LimeWhite": "plaster_rose", "Ochre": "plaster_ochre", "RoofRed": "roof_tile",
                                "DarkStone": "plinth_stone"}}
    log = []
    for collection, table in swaps.items():
        for obj in bpy.data.collections[collection].all_objects:
            if obj.type != "MESH":
                continue
            changed = False
            for slot in obj.material_slots:
                base = slot.material.name.split(".")[0] if slot.material else ""
                if base in table:
                    log.append({"object": obj.name, "from": slot.material.name, "to": table[base]})
                    slot.material = bl.material(table[base])
                    changed = True
            if changed:
                obj.data = obj.data.copy()
                for layer in list(obj.data.uv_layers):
                    obj.data.uv_layers.remove(layer)
                bl.box_uv(obj.data, 4.0 if all(m.name.startswith("plaster") for m in obj.data.materials) else 2.0)
    return log


def views():
    return {"spawn": ((912.4, -987.9, -8.9), (918.5, -975.6, -9.9), 22),
            "square": ((905.0, -985.0, -4.5), (940.0, -968.0, -10.5), 26)}


def main():
    catalog = build_kit()
    S.open_world()
    render = "--render" in sys.argv
    if render:
        for name, (pos, target, lens) in views().items():
            S.add_camera(pos, target, lens)
            S.render(OUT / f"Previews/{name}_pred.jpg", samples=24)
    items = furniture() + facade_attachments()
    swaps = upgrade_materials()
    overlay = bpy.data.collections.new("Namesti_dressing")
    bpy.context.scene.collection.children.link(overlay)
    prototypes, objects, placements = {}, [], []
    for number, (name, pos, yaw) in enumerate(items):
        if name not in prototypes:
            obj = prototypes[name] = make(name)
            bpy.context.scene.collection.objects.unlink(obj)
        else:
            obj = prototypes[name].copy()
        overlay.objects.link(obj)
        obj.name = f"NK_{name}_{number:02d}"
        obj.location, obj.rotation_euler = pos, (0, 0, yaw)
        objects.append(obj)
        forward = (math.sin(yaw), -math.cos(yaw))
        placements.append({"id": obj.name, "module": name, "blender_m": [round(v, 3) for v in pos],
                           "ue_cm": [round(100 * pos[0], 1), round(-100 * pos[1], 1), round(100 * pos[2], 1)],
                           "blender_yaw_deg": round(math.degrees(yaw), 1),
                           "front_ue_yaw_deg": geo.ue_yaw(*forward), "status": "navrh"})
    bpy.context.view_layer.update()
    bl.export_glb(OUT / "Namesti_Kolbena_dressing.glb", objects)
    meta = {"status": "herni vizualni navrh; neodpovida overenemu mobiliari namesti",
            "frame": "Blender m vuci pocatku E475997 N5533933 H425 (Bpv); UE cm = (100x,-100y,100z)",
            "kit": catalog, "placements": placements, "material_swaps": swaps}
    (OUT / "namesti.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("prvků", len(objects), "výměn materiálů", len(swaps))
    if render:
        for name, (pos, target, lens) in views().items():
            S.add_camera(pos, target, lens)
            S.render(OUT / f"Previews/{name}_po.jpg", samples=24)


if __name__ == "__main__":
    main()
