"""Reopen Work FBX sources in a fresh Blender scene for each check."""

import json
from pathlib import Path
import shutil
import sys
import tempfile

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets/Source/LivingWorld"
sys.path.insert(0, str(ROOT / "Tools/Blender/LivingAssets"))
from review_cars import load_fbx, verify


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rig_for(path):
    objects = load_fbx(path)
    rigs = [obj for obj in objects if obj.type == "ARMATURE"]
    if len(rigs) != 1:
        raise ValueError(f"{path}: expected one skeleton")
    bones = {bone.name: bone.parent.name if bone.parent else None for bone in rigs[0].data.bones}
    return rigs[0], objects, bones


def main():
    model_lods = animation_count = 0
    with tempfile.TemporaryDirectory(prefix="strancice-living-fbx-") as directory:
        for car in sorted((SOURCE / "Vehicles").iterdir()):
            if not (car / "asset.json").is_file():
                continue
            work = Path(directory) / car.name
            work.mkdir()
            for path in [car / "asset.json", *car.glob("*.fbx")]:
                shutil.copyfile(path, work / path.name)
            verify(work)

    reference = None
    for model in sorted((SOURCE / "People").iterdir()):
        if not (model / "asset.json").is_file():
            continue
        data = read(model / "asset.json")
        for lod in data["lod"]:
            fbx = model / lod["file"]
            rig, objects, bones = rig_for(fbx)
            assert bones == data["rig_bones"], fbx
            matrices = {bone.name: rig.matrix_world @ bone.matrix_local for bone in rig.data.bones}
            reference = reference or matrices
            assert max(abs(value - expected) for name, matrix in matrices.items()
                       for row, test in zip(matrix, reference[name])
                       for value, expected in zip(row, test)) < .0005, fbx
            points = [obj.matrix_world @ Vector(vertex) for obj in objects if obj.type == "MESH"
                      for vertex in obj.bound_box]
            floor = min(point.z for point in points)
            height = (max(point.z for point in points) - floor) * data["actor_scale"]
            assert -.03 < floor < .03 and 1.5 < height < 2.0, (fbx, floor, height)
            model_lods += 1
    animations = SOURCE / "People/Animations"
    for row in read(animations / "animations.json")["clips"]:
        fbx = animations / row["file"]
        rig, _, bones = rig_for(fbx)
        assert bones.keys() == reference.keys() and rig.animation_data, fbx
        action = rig.animation_data.action
        assert action and abs(action.frame_range.y - action.frame_range.x + 1 - row["frames"]) <= 2, fbx
        animation_count += 1
    print(f"PASS {model_lods} character LODs, shared rest pose and source foot height, {animation_count} actions")


if __name__ == "__main__":
    main()
