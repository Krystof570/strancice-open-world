#!/usr/bin/env python3
"""Ověří GLB (nové načtení v čisté scéně), rozměry, kolize, textury a průchodnost interiérů."""
import json
import struct
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bl  # noqa: E402
from rooms import ROOMS  # noqa: E402

CELL, RADIUS = .1, .24  # mřížka a poloměr kapsle postavy [m]
errors, report = [], {"modules": {}, "interiors": {}}


def check(ok, message):
    if not ok:
        errors.append(message)


def load(path):
    bl.reset()
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def glb_info(path):
    raw = path.read_bytes()
    magic, version, length = struct.unpack("<4sII", raw[:12])
    check(magic == b"glTF" and version == 2 and length == len(raw), f"{path.name}: hlavička GLB")
    doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    for image in doc.get("images", []):
        check("bufferView" in image, f"{path.name}: textura není vložená")
    return doc


def walkable(spec, meta):
    """Flood fill od vstupu; každý interakční bod musí mít dosažitelnou buňku do 0,75 m."""
    w, d = spec["w"], spec["d"]
    nx, ny = int(w / CELL), int(d / CELL)
    blocks = [(c["center"][0], c["center"][1], c["size"][0], c["size"][1]) for c in meta["colliders"]
              if c["center"][2] - c["size"][2] / 2 < 1.5 and "window" not in c["name"]]
    for x0, y0, x1, y1, doors in spec["partitions"]:
        along = y0 == y1
        length = (x1 - x0) if along else (y1 - y0)
        cursor = 0.0
        for a, b in [(o - .5, o + .5) for o in sorted(doors)] + [(length, length)]:
            if a > cursor:
                mid, size = (cursor + a) / 2, a - cursor
                blocks.append((x0 + mid, y0, size, .1) if along else (x0, y0 + mid, .1, size))
            cursor = b
    free = [[False] * ny for _ in range(nx)]
    for i in range(nx):
        for j in range(ny):
            x, y = (i + .5) * CELL, (j + .5) * CELL
            free[i][j] = (RADIUS <= x <= w - RADIUS and RADIUS <= y <= d - RADIUS and not any(
                abs(x - cx) < sx / 2 + RADIUS and abs(y - cy) < sy / 2 + RADIUS for cx, cy, sx, sy in blocks))
    entries = [p["pos"] for p in meta["interaction_points"] if p["action"] == "enter_exit"]
    if not entries:
        entries = [[w / 2, .3, 0]]
    ex, ey = entries[0][0], entries[0][1]
    start = min(((i, j) for i in range(nx) for j in range(ny) if free[i][j]),
                key=lambda c: ((c[0] + .5) * CELL - ex) ** 2 + ((c[1] + .5) * CELL - ey) ** 2)
    seen, queue = {start}, deque([start])
    while queue:
        i, j = queue.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < nx and 0 <= b < ny and free[a][b] and (a, b) not in seen:
                seen.add((a, b))
                queue.append((a, b))
    cells = [((i + .5) * CELL, (j + .5) * CELL) for i, j in seen]
    skip = {"sit", "sleep", "scan", "enter_exit"}  # body na nábytku; dosah řeší 'approach' či sousední buňka
    missed = []
    for p in meta["interaction_points"]:
        reach = 1.1 if p["action"] in skip else .75
        x, y = p["pos"][0], p["pos"][1]
        if min((cx - x) ** 2 + (cy - y) ** 2 for cx, cy in cells) > reach ** 2:
            missed.append(p["id"])
    return missed, round(len(seen) * CELL * CELL, 1)


def main():
    modules = json.loads((bl.ASSETS / "Modules/modules.json").read_text(encoding="utf-8"))["modules"]
    for name, meta in modules.items():
        path = bl.ASSETS / "Modules" / meta["file"]
        glb_info(path)
        meshes = load(path)
        check(bool(meshes), f"{name}: prázdný model")
        lo, hi = bl.bounds(meshes)
        size = [round(hi[i] - lo[i], 3) for i in range(3)]
        check(all(abs(a - b) < .02 for a, b in zip(size, meta["size_m"])), f"{name}: rozměr {size} != {meta['size_m']}")
        report["modules"][name] = {"size_m": size, "triangles": sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
                                   "bytes": path.stat().st_size}
    for key, spec in ROOMS.items():
        folder = bl.ASSETS / "Interiors" / key
        meta = json.loads((folder / f"{key}.json").read_text(encoding="utf-8"))
        doc = glb_info(folder / f"{key}.glb")
        meshes = load(folder / f"{key}.glb")
        lo, hi = bl.bounds(meshes)
        check(hi[0] - lo[0] <= spec["w"] + .7 and hi[1] - lo[1] <= spec["d"] + .7 and lo[2] >= -.11,
              f"{key}: rozměry mimo zadání {lo} {hi}")
        names = {o.name for o in bpy.context.scene.objects}
        for p in meta["placements"]:
            check(p["id"] in names, f"{key}: chybí objekt {p['id']}")
        ids = [p["id"] for p in meta["interaction_points"]]
        check(len(ids) == len(set(ids)), f"{key}: duplicitní interakce")
        # kolize nábytku mezi sebou (židle smí zasahovat pod stůl) a se stěnami
        items = [c for c in meta["colliders"] if "window" not in c["name"]]
        for i, a in enumerate(items):
            for axis, limit in ((0, spec["w"]), (1, spec["d"])):
                check(a["center"][axis] - a["size"][axis] / 2 >= -.02 and a["center"][axis] + a["size"][axis] / 2 <= limit + .02,
                      f"{key}: {a['name']} zasahuje do obvodové stěny")
            for b in items[i + 1:]:
                over = [min(a["center"][k] + a["size"][k] / 2, b["center"][k] + b["size"][k] / 2)
                        - max(a["center"][k] - a["size"][k] / 2, b["center"][k] - b["size"][k] / 2) for k in range(3)]
                if min(over) > .03 and a["name"].rsplit("_", 1)[0] != b["name"].rsplit("_", 1)[0] \
                        and not any(n.startswith("chair") for n in (a["name"], b["name"])):
                    errors.append(f"{key}: překryv {a['name']} × {b['name']}")
        missed, area = walkable(spec, meta)
        check(not missed, f"{key}: nedosažitelné body {missed}")
        report["interiors"][key] = {"objects": len(meshes), "unique_meshes": len(doc.get("meshes", [])),
                                    "triangles_instanced": sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
                                    "interaction_points": len(ids), "reachable_area_m2": area,
                                    "bytes": (folder / f"{key}.glb").stat().st_size}
    report["errors"] = errors
    (bl.ASSETS / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"MODULY {len(report['modules'])}, INTERIÉRY {len(report['interiors'])}, CHYB {len(errors)}")
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
