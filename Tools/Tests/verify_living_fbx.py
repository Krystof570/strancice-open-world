"""Reopen Work FBX sources in a fresh Blender scene for each check."""

import argparse
import json
import math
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


def verify_transit_and_bicycles(staged):
    part_sets = read(staged / "parts.json")["parts"]
    for model in ("City_Bike", "Mountain_Bike"):
        expected = read(SOURCE / "Props" / model / "asset.json")["pivot_blender_m"]
        for lod in part_sets[model]:
            assert len(lod) == 5, model
            for name, (x, y, z) in expected.items():
                assert math.dist((100*x, -100*y, 100*z), lod[name]["ue_cm"]) < .025, (model, name)
    for model in ("Bus_Pomezi", "Vltava_Head", "Vltava_Middle"):
        expected = read(SOURCE / "Transit" / model / "asset.json")
        for index, lod in enumerate(part_sets[model]):
            assert len(lod) == expected["lod"][index]["parts"], (model, index)
            for name, pivot in expected["pivot_ue_cm"].items():
                assert math.dist(pivot, lod[name]["ue_cm"]) < .025, (model, name)
        floor = load_fbx(staged / model / part_sets[model][0]["CabinFloor"]["file"])[0]
        inverse = floor.matrix_world.inverted()
        hit, position, _, _ = floor.ray_cast(inverse @ Vector((0, 0, 4)), inverse.to_3x3() @ Vector((0, 0, -1)))
        assert hit and .25 < (floor.matrix_world @ position).z < 1.8, model
    assembly = read(SOURCE / "Transit/Vltava_Unit/assembly.json")
    assert [row["yaw_ue_deg"] for row in assembly["configuration"]] == [0., 0., 180.]
    assert assembly["nominal_track_gauge_mm"] == 1435
    print("PASS two bike pivot sets, transit door pivots and staged boarding floors, three-car formation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model_lods = animation_count = 0
    with tempfile.TemporaryDirectory(prefix="strancice-living-fbx-") as directory:
        for car in sorted((SOURCE / "Vehicles").iterdir()):
            if not (car / "asset.json").is_file():
                continue
            work = Path(directory) / car.name
            work.mkdir()
            for path in [car / "asset.json", *car.glob("*.fbx")]:
                staged = args.staged / car.name / path.name if args.staged else None
                if staged and path.stem.startswith("SK_"):
                    rig, _, _ = rig_for(staged)
                    assert rig.name == "Armature", staged
                    chassis = rig.data.bones["chassis"]
                    axis = (rig.matrix_world @ chassis.tail_local - rig.matrix_world @ chassis.head_local).normalized()
                    assert axis.dot(Vector((0, 1, 0))) > .9999, staged
                    path = staged
                shutil.copyfile(path, work / path.name)
            verify(work)

    reference = None
    for model in sorted((SOURCE / "People").iterdir()):
        if not (model / "asset.json").is_file():
            continue
        data = read(model / "asset.json")
        for lod in data["lod"]:
            fbx = args.staged / "People" / model.name / lod["file"] if args.staged else model / lod["file"]
            rig, objects, bones = rig_for(fbx)
            assert not args.staged or rig.name == "Armature", fbx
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
        fbx = args.staged / "People/Animations" / row["file"] if args.staged else animations / row["file"]
        rig, _, bones = rig_for(fbx)
        assert bones.keys() == reference.keys() and rig.animation_data, fbx
        action = rig.animation_data.action
        assert action and abs(action.frame_range.y - action.frame_range.x + 1 - row["frames"]) <= 2, fbx
        animation_count += 1
    print(f"PASS {model_lods} character LODs, shared rest pose and source foot height, {animation_count} actions")
    if args.staged:
        verify_transit_and_bicycles(args.staged)


if __name__ == "__main__":
    main()
