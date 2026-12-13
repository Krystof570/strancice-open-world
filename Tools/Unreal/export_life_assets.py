"""Convert the authored GLBs into room chunks and reusable UE FBX assets."""
import argparse
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets/StranciceLife"
sys.path.insert(0, str(ROOT / "Tools/Blender/Visual"))
from mesh import fbx


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def geometry(path, palette):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.ops.import_scene.gltf(filepath=str(path))
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    for material in json.loads(data[20:20 + size]).get("materials", []):
        name = material["name"]
        pbr = material.get("pbrMetallicRoughness", {})
        color = pbr.get("baseColorFactor", [1, 1, 1, 1])
        files = {channel: f"{name}_{suffix}.jpg" for channel, suffix in
                 (("Color", "basecolor"), ("NormalGL", "normal"), ("Roughness", "roughness"))
                 if (SOURCE / "Textures" / f"{name}_{suffix}.jpg").is_file()}
        palette[name] = dict(color=color, roughness=pbr.get("roughnessFactor", .65),
                             metallic=pbr.get("metallicFactor", 0), textures=files,
                             translucent=material.get("alphaMode") == "BLEND")
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def chunk(path, objects, local_pivot=None):
    if not objects:
        raise ValueError(f"No mesh data for {path.name}")
    for obj in objects:
        transform = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = (Matrix.Translation(-local_pivot) @ transform) if local_pivot is not None else transform
    bpy.context.view_layer.update()
    fbx(path, objects)
    return path.name


def room(folder, out, palette):
    definition = read(folder / f"{folder.name}.json")
    objects = geometry(folder / f"{folder.name}.glb", palette)
    leaves = [obj for obj in objects if obj.name.endswith("_leaf") and obj.name.startswith("door_")]
    doors = []
    # Export leaves before making the shell objects independent of their old parents.
    for obj in leaves:
        pivot = obj.matrix_world.translation.copy()
        file = chunk(out / f"{folder.name}_{obj.name}.fbx", [obj], pivot)
        doors.append(dict(file=file, id=obj.name.removesuffix("_leaf"), hinge_m=list(pivot)))
    structural = [obj for obj in objects if obj.name in {"floor", "ceiling"} or
                  obj.name.startswith(("wall_", "partition_", "gate_", "window_", "shopwindow_")) or
                  obj.name.endswith("_frame")]
    decor = [obj for obj in objects if obj not in structural and obj not in leaves]
    if not any(point["action"] == "enter_exit" for point in definition["interaction_points"]):
        raise ValueError(f"{folder.name} has no authored exit")
    return dict(shell=chunk(out / f"{folder.name}_shell.fbx", structural),
                decor=chunk(out / f"{folder.name}_decor.fbx", decor), doors=doors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    palette = {}
    rooms = {folder.name: room(folder, out, palette)
             for folder in sorted((SOURCE / "Interiors").iterdir()) if folder.is_dir()}
    modules = {}
    for folder in ("Modules", "Namesti"):
        for path in sorted((SOURCE / folder).glob("SM_*.glb")):
            key = path.stem.removeprefix("SM_")
            modules.setdefault(folder, {})[key] = chunk(out / f"{folder}_{key}.fbx", geometry(path, palette))
    square = read(SOURCE / "Namesti/namesti.json")
    for row in square["placements"]:
        x, y, z = row["blender_m"]
        if max(abs(a - b) for a, b in zip(row["ue_cm"], (100*x, -100*y, 100*z))) > .11:
            raise ValueError(f"Unexpected square transform {row['id']}")
    (out / "assets.json").write_text(json.dumps(dict(rooms=rooms, modules=modules, palette=palette,
                                                      square=square["placements"]), sort_keys=True, indent=2) + "\n",
                                    encoding="utf-8")
    print(f"PASS {len(rooms)} rooms, {sum(len(room['doors']) for room in rooms.values())} independent doors, "
          f"{len(modules['Modules'])} interior modules, {len(square['placements'])} square placements")


if __name__ == "__main__":
    main()
