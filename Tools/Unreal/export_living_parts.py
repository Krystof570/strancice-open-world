"""Split authored static parts at their pivots and stage convex vehicle hulls."""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from living_asset_source import SOURCE, read

sys.path.insert(0, str(HERE.parent / "Blender/Visual"))
from mesh import fbx, select

sys.path.insert(0, str(HERE.parent / "Blender/LivingAssets"))
from asset_util import export as export_work_fbx
from build_cars import Car, FLEET
from stage_work_assets import bicycle_placements, mesh_palette


def ue_cm(vector):
    return [round(100 * vector.x, 5), round(-100 * vector.y, 5), round(100 * vector.z, 5)]


def load_fbx(path, animation=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    if animation:
        bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=animation)
    return sorted(bpy.context.scene.objects, key=lambda obj: obj.name)


def meshes(path):
    objects = [obj for obj in load_fbx(path) if obj.type == "MESH"]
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


def chaos_rig(source, destination, spec):
    objects = meshes(source)
    original = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    bones = original.data.bones
    if set(bones.keys()) != spec["bones"].keys():
        raise ValueError(f"{source}: changed vehicle skeleton")
    skeleton = bpy.data.armatures.new("StranciceFleetRig")
    rig = bpy.data.objects.new("Armature", skeleton)
    bpy.context.collection.objects.link(rig)
    select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    for bone in bones:
        head = original.matrix_world @ bone.head_local
        if (head - Vector(spec["bones"][bone.name]["blender_m"])).length > .005:
            raise ValueError(f"{source}: {bone.name} is displaced from its authored pivot")
        target = skeleton.edit_bones.new(bone.name)
        target.head = head
        target.tail = head + Vector((0, .30 if bone.name == "chassis" else .20, 0))
        target.roll = 0.
    for bone in bones:
        if bone.parent:
            skeleton.edit_bones[bone.name].parent = skeleton.edit_bones[bone.parent.name]
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in objects:
        pose = obj.matrix_world.copy()
        obj.parent = rig
        obj.matrix_world = pose
        for modifier in obj.modifiers:
            if modifier.type == "ARMATURE":
                modifier.object = rig
    bpy.data.objects.remove(original, do_unlink=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    export_work_fbx(destination, [rig, *objects], skeletal=True, morphs=True)


def resident_rig(source, destination, animation=False):
    objects = load_fbx(source, animation)
    rig = next(obj for obj in objects if obj.type == "ARMATURE")
    rig.name = "Armature"
    if animation:
        action = rig.animation_data.action if rig.animation_data else None
        if action is None:
            raise ValueError(f"{source}: animation has no playable bone keys")
        scene = bpy.context.scene
        scene.frame_start, scene.frame_end = (round(value) for value in action.frame_range)
    destination.parent.mkdir(parents=True, exist_ok=True)
    export_work_fbx(destination, objects, skeletal=True, animation=animation)
    if animation:
        bpy.context.scene.frame_set(bpy.context.scene.frame_start)
        return ue_cm(rig.matrix_world @ rig.pose.bones["pelvis"].head)


def native_palette(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    palette = {}
    mesh_palette(bpy.context.scene.objects, palette)
    return palette


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--world", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    dest = args.out.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    catalog = read(SOURCE / "catalog.json")
    staged = {"hulls": {}, "parts": {}, "materials": {}, "driver_seats_cm": {}}
    for row in catalog["vehicles"]:
        manifest = SOURCE / row["manifest"]
        spec = read(manifest)
        guide = manifest.parent / spec["collision_guide"]
        hulls = [sorted({tuple(ue_cm(obj.matrix_world @ vertex.co)) for vertex in obj.data.vertices})
                 for obj in meshes(guide)]
        if len(hulls) != 2 or any(len(hull) < 4 for hull in hulls):
            raise ValueError(f"{guide}: two convex hulls required")
        staged["hulls"][row["id"]] = hulls
        for lod in spec["lods"]:
            filename = lod["fbx"]
            chaos_rig(manifest.parent / filename, dest / row["id"] / filename, spec)
        model = Car(row["id"], FLEET[row["id"]], 0)
        floor = .43 if row["id"] == "Boreal_Cross" else .35
        staged["driver_seats_cm"][row["id"]] = ue_cm(Vector((model.center_door + .39, model.d.width * .235, floor + .306)))
        staged["materials"][row["id"]] = native_palette(SOURCE / row["edit"])

    for row in catalog["people"]:
        manifest = SOURCE / row["manifest"]
        for lod in read(manifest)["lod"]:
            filename = lod["file"]
            resident_rig(manifest.parent / filename, dest / "People" / row["id"] / filename)
        staged["materials"][row["id"]] = native_palette(SOURCE / row["edit"])
    for filename in catalog["animations"]["files"]:
        pelvis = resident_rig(SOURCE / filename, dest / filename, animation=True)
        if Path(filename).stem == "Sit":
            staged["seated_pelvis_cm"] = pelvis

    facade = SOURCE / catalog["architecture"]["manifest"]
    levels = read(facade)["kit"]["lods"]
    staged["parts"]["FacadeKit"] = [parts(facade.parent / level["file"], dest / "FacadeKit", lod)
                                      for lod, level in enumerate(levels)]
    staged["materials"]["FacadeKit"] = native_palette(facade.parent / "Facade_Kit.blend")
    staged["materials"]["Facades"] = native_palette(facade.parent / "Facade_Overrides.blend")

    for row in catalog["transit"] + [row for row in catalog["props"] if row["id"].endswith("_Bike")]:
        manifest = SOURCE / row["manifest"]
        data = read(manifest)
        levels = data.get("lod", data.get("lods"))
        staged["parts"][row["id"]] = [parts(manifest.parent / level.get("fbx", level.get("file")),
                                            dest / row["id"], lod) for lod, level in enumerate(levels)]
        staged["materials"][row["id"]] = native_palette(SOURCE / row["edit"])
    if args.world is not None:
        staged["bike_placements"] = bicycle_placements(args.world.resolve())
    (dest / "parts.json").write_text(json.dumps(staged, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"PASS staged {len(staged['hulls'])} pairs of hulls and {len(staged['parts'])} part sets")


if __name__ == "__main__":
    main()
