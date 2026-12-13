#!/usr/bin/env python3
"""Spawn body z geometrie projektu + kontrola proti vizuální scéně + náhledy (--render)."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "Tools/RealLocations")]
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geo  # noqa: E402
import scene as S  # noqa: E402

OUT = geo.ROOT / "Geo/RealLocations"
buildings, terrain = geo.Buildings(), geo.Terrain()
solid = unary_union(list(buildings.frame.geometry))
rail = unary_union(list(geo.layer(geo.OSM, "rail").geometry))
roads = geo.layer(geo.OSM, "roads")


def local(e, n):
    return e - geo.ORIGIN[0], n - geo.ORIGIN[1]


def ground(x, y):
    """Nejvyšší povrch pod paprskem, který není vegetace."""
    top = 120.0
    for _ in range(8):
        hit, obj = S.cast((x, y, top), (0, 0, -1))
        if hit is None:
            return None, None
        if any(c.name.startswith("06") for c in obj.users_collection):
            top = hit.z - .05
            continue
        return hit, obj


def clearance(x, y, z):
    """Nejbližší překážka ve vodorovném směru ve výšce kolen, pasu a hlavy (16 paprsků)."""
    nearest = 10.0
    for height in (.45, 1.0, 1.7):
        for k in range(16):
            a = k * math.tau / 16
            hit, _ = S.cast((x, y, z + height), (math.cos(a), math.sin(a), 0), 10.0)
            if hit:
                nearest = min(nearest, math.hypot(hit.x - x, hit.y - y))
    return round(nearest, 2)


def roadside(street, offset, min_building=3.0, start=.5):
    """První bezpečný bod podél pojmenované ulice; hledá od jejího středu."""
    lines = sorted((part for g in roads[roads.name == street].geometry for part in getattr(g, "geoms", [g])),
                   key=lambda g: -g.length)
    fractions = sorted((i / 40 for i in range(2, 39)), key=lambda f: abs(f - start))
    for line in lines:
        for f in fractions:
            s = f * line.length
            a, b = line.interpolate(max(0, s - 1)), line.interpolate(min(line.length, s + 1))
            dx, dy = b.x - a.x, b.y - a.y
            length = math.hypot(dx, dy)
            if length < .5:
                continue
            dx, dy = dx / length, dy / length
            for side in (1, -1):
                p = line.interpolate(s)
                e, n = p.x + side * dy * offset, p.y - side * dx * offset
                if not geo.in_game_map(e, n) or not min_building <= solid.distance(Point(e, n)) <= 14 or rail.distance(Point(e, n)) < 8:
                    continue
                x, y = local(e, n)
                hit, obj = ground(x, y)
                h = terrain.height(e, n)
                if hit is None or abs(hit.z - (h - geo.ORIGIN[2])) > .8 or clearance(x, y, hit.z) < .9:
                    continue
                return e, n, (dx, dy)
    raise RuntimeError(f"na ulici {street} není vyhovující bod")


def spawn(key, scenario, location, e, n, heading, context, interior=None, kind="character"):
    x, y = local(e, n)
    hit, obj = ground(x, y)
    h_terrain = terrain.height(e, n)
    z = hit.z if hit else h_terrain - geo.ORIGIN[2]
    length = math.hypot(*heading)
    dx, dy = heading[0] / length, heading[1] / length
    # kamera třetí osoby; zkrátí se, pokud mezi hlavou a kamerou něco stojí
    head = (x, y, z + 1.6)
    arm = 6.0 if kind == "vehicle" else 3.5
    cam = (x - dx * arm, y - dy * arm, z + (2.6 if kind == "vehicle" else 2.2))
    direction = [cam[i] - head[i] for i in range(3)]
    distance = math.sqrt(sum(v * v for v in direction))
    blocked, _ = S.cast(head, direction, distance)
    if blocked is not None and kind != "vehicle":
        t = max(.2, (math.dist(head, blocked) - .25) / distance)
        cam = tuple(head[i] + direction[i] * t for i in range(3))
    clear = clearance(x, y, z)
    return {
        "id": key, "kind": kind, "scenario": scenario, "location_id": location, "context": context,
        "epsg25833": {"e": round(e, 2), "n": round(n, 2)},
        "wgs84": dict(zip(("lat", "lon"), (round(v, 6) for v in geo.to_wgs(e, n)))),
        "height": {"surface_bpv_m": round(z + geo.ORIGIN[2], 3), "dmr_bpv_m": h_terrain,
                   "source": "paprsek na vizuální scénu CompleteWorld", "status": "ceka_na_kontrolu_v_enginu"},
        "blender_m": [round(x, 3), round(y, 3), round(z, 3)],
        "ue_cm": [round(100 * x, 1), round(-100 * y, 1), round(100 * z, 1)],
        "capsule_center_ue_z_cm": round(100 * z + 92, 1) if kind == "character" else None,
        "yaw_ue_deg": geo.ue_yaw(dx, dy),
        "camera": {"ue_cm": [round(100 * cam[0], 1), round(-100 * cam[1], 1), round(100 * cam[2], 1)],
                   "blender_m": [round(v, 3) for v in cam], "yaw_ue_deg": geo.ue_yaw(dx, dy),
                   "pitch_deg": round(math.degrees(math.atan2(z + 1.3 - cam[2], math.hypot(cam[0] - x, cam[1] - y))), 1)},
        "checks": {"surface_object": obj.name if obj else None, "horizontal_clearance_m": clear,
                   "nearest_building_m": round(solid.distance(Point(e, n)), 2),
                   "nearest_rail_m": round(rail.distance(Point(e, n)), 2),
                   "collision_safety": "ceka_na_kontrolu_v_enginu"},
        "interior": interior,
    }


def main():
    missing = S.open_world()
    anchors = json.loads((OUT / "anchors.json").read_text(encoding="utf-8"))["anchors"]
    result = []

    e, n, d = roadside("Ke Školce", 3.0)
    result.append(spawn("spawn-student-home", "student_15", None, e, n, d,
                        "Ulice před fiktivním domovem; záměrně bez vazby na konkrétní dům a jeho obyvatele.",
                        {"file": "Assets/StranciceLife/Interiors/student_home/student_home.glb",
                         "local_pos_m": [8.3, 6.8, 0], "note": "vedle postele"}))
    e, n, d = roadside("Březová", 3.0)
    result.append(spawn("spawn-adult-home", "adult_30", None, e, n, d,
                        "Ulice před fiktivním bytem; bez vazby na skutečné obyvatele.",
                        {"file": "Assets/StranciceLife/Interiors/adult_flat/adult_flat.glb",
                         "local_pos_m": [5.75, 5.35, 0], "note": "vedle postele"}))
    car_e, car_n, car_d = roadside("Březová", 1.8, start=.38)
    result.append(spawn("spawn-default-car", "adult_30", None, car_e, car_n, car_d,
                        "Výchozí Lípa 1.6 u kraje vozovky poblíž domova dospělého.", kind="vehicle"))
    e, n, d = roadside("Náměstí Emila Kolbena", 3.2)
    result.append(spawn("spawn-free-life", "free_life", None, e, n, d, "Veřejný prostor na náměstí Emila Kolbena."))
    entrance = next(a for a in anchors if a["id"] == "anchor-nadrazi-entrance")
    ex, ey = entrance["e"], entrance["n"]
    heading = (ex - 476877.691, ey - 5533041.988)  # ven od budovy nádraží
    length = math.hypot(*heading)
    result.append(spawn("spawn-station-arrival", "any", "str-nadrazi", ex + heading[0] / length * 2.5,
                        ey + heading[1] / length * 2.5, heading, "Příchod vlakem: před budovou nádraží."))

    meta = {"schema_version": 1, "crs": "EPSG:25833 + Bpv", "missing_textures": missing,
            "yaw_convention": "UE: 0° = +X (východ), kladně k +Y (jih)", "spawns": result}
    (OUT / "spawn_points.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for s in result:
        print(s["id"], s["blender_m"], s["checks"]["surface_object"], s["checks"]["horizontal_clearance_m"],
              s["checks"]["nearest_building_m"], s["yaw_ue_deg"])
    print("chybějící textury", missing)
    if "--render" in sys.argv:
        for s in result:
            x, y, z = s["blender_m"]
            dx, dy = math.cos(math.radians(s["yaw_ue_deg"])), -math.sin(math.radians(s["yaw_ue_deg"]))
            S.add_camera(s["camera"]["blender_m"], (x + dx * 6, y + dy * 6, z + 1.2), 22)
            S.render(OUT / f"Previews/{s['id']}.jpg")
            print("render", s["id"])


if __name__ == "__main__":
    main()
