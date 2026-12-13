"""Split authored static parts at their pivots and stage convex vehicle hulls."""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from living_asset_source import SOURCE, read

sys.path.insert(0, str(HERE.parent / "Blender/Visual"))
from mesh import fbx


def ue_cm(vector):
    return [round(100 * vector.x, 5), round(-100 * vector.y, 5), round(100 * vector.z, 5)]


def meshes(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False)
    objects = sorted((obj for obj in bpy.context.scene.objects if obj.type == "MESH"), key=lambda obj: obj.name)
    if not objects:
        raise ValueError(f"{path}: missing mesh")
    return objects


def parts(path, destination, lod):
    destination.mkdir(parents=True, exist_ok=True)
    result = {}
    for obj in meshes(path):
        transform = obj.matrix_world.copy()
        pivot = transform.translation
        obj.parent = None
        obj.matrix_world = Matrix.Translation(-pivot) @ transform
        filename = f"{obj.name.replace('.', '_')}_LOD{lod}.fbx"
        fbx(destination / filename, [obj])
        result[obj.name] = {"file": filename, "ue_cm": ue_cm(pivot)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    dest = args.out.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    catalog = read(SOURCE / "catalog.json")
    staged = {"hulls": {}, "parts": {}}
    for row in catalog["vehicles"]:
        manifest = SOURCE / row["manifest"]
        guide = manifest.parent / read(manifest)["collision_guide"]
        hulls = [sorted({tuple(ue_cm(obj.matrix_world @ vertex.co)) for vertex in obj.data.vertices})
                 for obj in meshes(guide)]
        if len(hulls) != 2 or any(len(hull) < 4 for hull in hulls):
            raise ValueError(f"{guide}: two convex hulls required")
        staged["hulls"][row["id"]] = hulls

    facade = SOURCE / catalog["architecture"]["manifest"]
    levels = read(facade)["kit"]["lods"]
    staged["parts"]["FacadeKit"] = [parts(facade.parent / level["file"], dest / "FacadeKit", lod)
                                      for lod, level in enumerate(levels)]

    for row in catalog["transit"] + [row for row in catalog["props"] if row["id"].endswith("_Bike")]:
        manifest = SOURCE / row["manifest"]
        data = read(manifest)
        levels = data.get("lod", data.get("lods"))
        staged["parts"][row["id"]] = [parts(manifest.parent / level.get("fbx", level.get("file")),
                                            dest / row["id"], lod) for lod, level in enumerate(levels)]
    (dest / "parts.json").write_text(json.dumps(staged, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"PASS staged {len(staged['hulls'])} pairs of hulls and {len(staged['parts'])} part sets")


if __name__ == "__main__":
    main()
