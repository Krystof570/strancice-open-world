"""Convert reproducibly generated local UE road tiles to Blender's FBX format."""

import argparse
import json
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geo-dir", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    geo = args.geo_dir.resolve()
    out = geo / "Meshes"
    out.mkdir(parents=True, exist_ok=True)
    records = {m["name"]: m for m in json.loads((geo / "world_import.json").read_text(encoding="utf-8"))["meshes"]}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    exported = set()
    with (geo / "road_meshes.jsonl").open(encoding="utf-8") as file:
        for line in file:
            item = json.loads(line)
            name = item["name"]
            if name in exported or name not in records:
                raise ValueError(f"Unexpected road tile {name}")
            verts = [(x, -y, z) for x, y, z in item["vertices"]]
            faces = [list(reversed(face)) for face in item["faces"]]
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(verts, [], faces)
            if mesh.validate():
                raise ValueError(f"Invalid mesh data for {name}")
            uv = mesh.uv_layers.new(name="Meters")
            for polygon in mesh.polygons:
                polygon.use_smooth = polygon.normal.z > .35
                for index in polygon.loop_indices:
                    x, y, _ = mesh.vertices[mesh.loops[index].vertex_index].co
                    uv.data[index].uv = (x, y)
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.collection.objects.link(obj)
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            material = bpy.data.materials.get("Surface") or bpy.data.materials.new("Surface")
            obj.data.materials.append(material)
            result = bpy.ops.export_scene.fbx(
                filepath=str(out / f"{name}.fbx"), use_selection=True, object_types={"MESH"},
                axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False,
            )
            if "FINISHED" not in result:
                raise RuntimeError(f"FBX export failed for {name}")
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)
            exported.add(name)
    if exported != records.keys():
        raise ValueError(f"Missing tiles: {records.keys() - exported}")
    print(f"PASS {len(exported)} georeferenced road and surface FBX tiles")


if __name__ == "__main__":
    main()
