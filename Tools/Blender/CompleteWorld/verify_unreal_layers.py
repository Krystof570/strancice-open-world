"""Reimport representative staged tiles, every foliage model and the delivered FBX assets."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import wave

import bpy

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "Geo/CompleteWorld"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reimport(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(file), use_image_search=False)
    bpy.context.view_layer.update()
    return bpy.context.scene.objects


def verify_mesh(file, record):
    meshes = [obj for obj in reimport(file) if obj.type == "MESH"]
    assert meshes, file
    points = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
    bounds = [[fn(point[axis] for point in points) for axis in range(3)] for fn in (min, max)]
    error = max(abs(a - b) for lo, hi in zip(bounds, record["blender_bounds_m"]) for a, b in zip(lo, hi))
    assert error <= .03, (file, bounds, record["blender_bounds_m"], error)
    if "materials" in record:
        slots = {re.sub(r"\.\d{3}$", "", mat.name) for obj in meshes for mat in obj.data.materials if mat}
        assert slots == set(record["materials"]), (file, slots, record["materials"])
    if record.get("layer") == "Terrain":
        assert any(obj.data.color_attributes for obj in meshes), (file, "missing landcover colors")
    return error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.out.resolve()
    data = read(out / "world.json")
    content = read(out / "content.json")
    assert len(data["buildings"]) == 959
    assert all(0 <= point[0] <= 201600 and 0 <= point[1] <= 201600 for point in data["buildings"].values())
    assert len(data["source_normal_maps"]) == 7
    assert all((ROOT / path).is_file() for path in data["source_normal_maps"])
    assert sum(len(row["transforms"]) for row in data["foliage"]) == 5985
    assert len({(row["model"], *row["cell"]) for row in data["foliage"]}) == len(data["foliage"])
    assert not any(row["collision"] for row in data["tiles"] if row["layer"] in {"Rail", "Vltava", "Water", "Square"})

    samples = {}
    for row in data["tiles"]:
        file = (BASE / "SquareFBX" if row["layer"] == "Square" else out) / row["file"]
        assert file.is_file() and file.stat().st_size > 100, file
        key = row["file"] if row["layer"] == "Square" else row["layer"]
        if key not in samples:
            samples[key] = (file, row)
    samples.update({k: (out / v["file"], v) for k, v in data["foliage_models"].items()})
    worst = max(verify_mesh(file, row) for file, row in samples.values())

    rig = [obj for obj in reimport(BASE / "Player" / content["rig"]["file"]) if obj.type == "ARMATURE"]
    assert len(rig) == 1
    assert {bone.name: bone.parent.name if bone.parent else None for bone in rig[0].data.bones} == (
        content["rig"]["bone_parents"])
    for row in content["audio"]:
        with wave.open(str(out / "Audio" / row["file"]), "rb") as wav:
            assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (1, 2, 48000, 115200)

    print(f"PASS {len(samples)} static FBX round trips; max local bounds error {worst * 100:.3f} cm")
    print(f"PASS 23 player bones and {len(content['audio'])} mono loops; tiles by layer:",
          dict(Counter(row["layer"] for row in data["tiles"])))


if __name__ == "__main__":
    main()
