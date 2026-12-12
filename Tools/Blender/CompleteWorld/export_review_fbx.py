"""Export authored static landmark collections with local pivots and UE placement metadata."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

DEFAULT = ("Namesti_Sever", "Namesti_Vychod", "Namesti_Jih")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Tools/Blender/Visual"))
from mesh import fbx


def bounds(objects):
    corners = [obj.matrix_world @ Vector(v) for obj in objects for v in obj.bound_box]
    return [[round(fn(v[i] for v in corners), 5) for i in range(3)] for fn in (min, max)]


def export(source, staging, destination):
    ids = {str(obj["ruian_id"]) for obj in source.all_objects if "ruian_id" in obj}
    if len(ids) != 1:
        raise ValueError(f"{source.name} must be a landmark collection with one RÚIAN id")
    ruian = ids.pop()
    asset = ROOT / "Assets/Source/Landmarks" / ("Station" if ruian == "14544679" else ruian) / "asset.json"
    if not asset.is_file():
        raise ValueError(f"{source.name} has no verified landmark pivot manifest")
    anchor = json.loads(asset.read_text(encoding="utf-8"))["anchor_ue_cm"]
    pivot = Vector((anchor[0] / 100, -anchor[1] / 100, anchor[2] / 100))
    temp_objects = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in source.all_objects:
        if obj.type not in {"MESH", "FONT"} or "collision" in obj.name.lower():
            continue
        ev = obj.evaluated_get(depsgraph)
        data = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=depsgraph)
        copy = bpy.data.objects.new(obj.name, data)
        staging.objects.link(copy)
        copy.matrix_world = obj.matrix_world
        copy.location -= pivot
        temp_objects.append(copy)
    bpy.context.view_layer.update()
    original_bounds = bounds(temp_objects)
    file = destination / f"{source.name}.fbx"
    fbx(file, temp_objects)
    for obj in temp_objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(file), use_image_search=False)
    imported = set(bpy.data.objects) - before
    bpy.context.view_layer.update()
    geometry = [obj for obj in imported if obj.type == "MESH"]
    assert geometry, file
    new_bounds = bounds(geometry)
    delta = max(abs(a - b) for r, s in zip(original_bounds, new_bounds) for a, b in zip(r, s))
    assert delta <= .02, (source.name, delta)
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    return {"file": file.name, "ruian_id": ruian, "ue_actor_location_cm": anchor, "ue_actor_rotation": [0, 0, 0],
            "ue_actor_scale": [1, 1, 1], "collision": "visual-only", "blender_metric_bounds": original_bounds,
            "fbx_blender_roundtrip_bounds_error_m": round(delta, 5)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--groups", nargs="+", default=DEFAULT)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    staging = bpy.data.collections.new("Temporary FBX staging")
    bpy.context.scene.collection.children.link(staging)
    assets = [export(bpy.data.collections[name], staging, args.out.resolve()) for name in args.groups]
    manifest = {"target": "Unreal Engine 5.9.0", "world_transform": {"x": "100 * Blender x",
                 "y": "-100 * Blender y", "z": "100 * Blender z"}, "assets": assets,
                 "tested": "Blender FBX roundtrip only. Confirm transform, material assignment and collision isolation in Unreal."}
    (args.out / "placement.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {len(assets)} static FBX roundtrips")


if __name__ == "__main__":
    main()
