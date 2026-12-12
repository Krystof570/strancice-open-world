"""Audit a reopened Blender delivery and render its named review cameras."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

CAMERAS = ("Pedestrian", "Driver", "Station", "Aerial", "World")


def sample_road(scene):
    terrain = [obj for obj in scene.objects if obj.name.startswith("DMR_")]
    inv = [obj.matrix_world.inverted() for obj in terrain]
    bounds = [(min(v[0] for v in obj.bound_box), max(v[0] for v in obj.bound_box),
               min(v[1] for v in obj.bound_box), max(v[1] for v in obj.bound_box)) for obj in terrain]
    exterior = []
    min_offsets = {}
    counts = Counter()
    for obj in scene.objects:
        kind = obj.get("source_layer")
        if kind not in {"Asphalt", "Setts", "Walk", "Square", "Track", "Ballast"}:
            continue
        step = max(1, len(obj.data.polygons) // 75)
        for face in list(obj.data.polygons)[::step]:
            p = obj.matrix_world @ face.center
            for ground, matrix, (west, east, south, north) in zip(terrain, inv, bounds):
                if west - 1e-4 <= p.x <= east + 1e-4 and south - 1e-4 <= p.y <= north + 1e-4:
                    hit, q, _, _ = ground.ray_cast(matrix @ Vector((p.x, p.y, 100)), Vector((0, 0, -1)))
                    if hit:
                        dz = p.z - (ground.matrix_world @ q).z
                        counts[kind] += 1
                        min_offsets[kind] = min(dz, min_offsets.get(kind, 10))
                        if kind in {"Asphalt", "Setts", "Walk", "Square"} and dz < -.035:
                            if len(exterior) < 70:
                                exterior.append([obj.name, round(p.x, 3), round(-p.y, 3), round(dz, 4)])
                            counts["penetrations"] += 1
                        break
    return {"by_layer": dict(counts), "min_m": {k: round(v, 4) for k, v in min_offsets.items()},
            "penetration_examples_blender_x_ue_y_m": exterior}


def inspect():
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    assert scene.unit_settings.system == "METRIC"
    assert tuple(scene["origin_en_bpv_m"]) == (475997, 5533933, 425)
    assert tuple(scene["detail_ue_m"]) == (653, 793, 1153, 1293)
    assert scene["world_m"] == 2016
    ids = {obj.get("ruian_id") for obj in scene.objects if obj.get("ruian_id")}
    assert len(ids) == 959, len(ids)
    assert all(scene.objects.get(name) and scene.objects[name].type == "CAMERA" for name in CAMERAS)
    seam = defaultdict(list)
    for obj in scene.objects:
        if not obj.name.startswith("DMR_"):
            continue
        west = min(v[0] for v in obj.bound_box)
        east = max(v[0] for v in obj.bound_box)
        south = min(v[1] for v in obj.bound_box)
        north = max(v[1] for v in obj.bound_box)
        for v in obj.data.vertices:
            x, y, z = v.co
            if (x == west or x == east or y == south or y == north):
                seam[x, y].append(float(z))
    duplicates = [v for v in seam.values() if len(v) > 1]
    delta = max(max(z) - min(z) for z in duplicates)
    assert delta <= 1e-5, delta
    resolved = set()
    missing = set()
    for image in bpy.data.images:
        if image.source != "FILE" or image.packed_file:
            continue
        path = Path(bpy.path.abspath(image.filepath, library=image.library))
        (resolved if path.is_file() else missing).add(path.name)
    assert not missing, sorted(missing)
    distances = sample_road(scene)
    return {"scene": scene.name, "world_m": scene["world_m"], "ruian_ids_in_reopened_blend": len(ids),
            "shared_terrain_vertices": len(duplicates), "terrain_seam_max_delta_m": delta,
            "resolved_external_textures": sorted(resolved), "missing_external_textures": sorted(missing),
            "road_surface_samples": distances, "cameras": list(CAMERAS)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--render", nargs="*", choices=CAMERAS)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--scale", type=int, default=100)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    if args.audit:
        result = inspect()
        (args.out / "reopen_audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")
        print(f"PASS reopened Blender world, {result['shared_terrain_vertices']} shared terrain vertices")
    if args.render:
        scene = bpy.context.scene
        scene.cycles.samples = args.samples
        scene.cycles.use_denoising = False
        scene.render.resolution_percentage = args.scale
        for name in args.render:
            scene.camera = scene.objects[name]
            scene.render.filepath = str((args.out / f"{name}.jpg").resolve())
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
