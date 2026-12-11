"""Open the exported GLB and FBX files in a clean Blender scene and verify units."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def measure(objects):
    coords = np.array([tuple(obj.matrix_world @ vertex.co)
                       for obj in objects for vertex in obj.data.vertices])
    check(np.isfinite(coords).all(), "Non-finite mesh positions")
    check(all(obj.data.polygons for obj in objects), "Empty mesh")
    coords[:, 1] *= -1
    return np.array([coords.min(axis=0), coords.max(axis=0)])*100


def mesh_objects():
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def load_clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1


def expected_area(record):
    area = 0
    for index, ring in enumerate(record["rings_blender_m"]):
        signed = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(ring, ring[1:] + ring[:1]))
        area += abs(signed) / 2 * (1 if index == 0 else -1)
    return area


def roof_area(mesh):
    area = 0
    for face in mesh.polygons:
        if face.material_index != 1:
            continue
        coords = [mesh.vertices[index].co for index in face.vertices]
        area += abs(sum(p.x*q.y - q.x*p.y for p, q in zip(coords, coords[1:] + coords[:1]))) / 2
    return area


def verify(directory, inputs):
    manifest = json.loads((directory / "mesh_import.json").read_text(encoding="utf-8"))
    records = {f"SO_{row['id']}": row for row in json.loads(inputs.read_text(encoding="utf-8"))}
    for name, info in manifest.items():
        load_clean()
        bpy.ops.import_scene.fbx(filepath=str(directory / info["file"]))
        objects = mesh_objects()
        check(len(objects) == len(info["objects"]), f"{name}: FBX mesh count")
        check(np.allclose(measure(objects), info["bounds_ue_cm"], rtol=0, atol=1),
              f"{name}: FBX roundtrip exceeds 1 cm on bounds")
    load_clean()
    bpy.ops.import_scene.gltf(filepath=str(directory / "Strancice_Centrum.glb"))
    objects = mesh_objects()
    check({obj.name for obj in objects} == set(records), "GLB mesh names/count")
    combined = np.array([group["bounds_ue_cm"] for group in manifest.values()])
    limits = np.array([combined[:, 0].min(axis=0), combined[:, 1].max(axis=0)])
    check(np.allclose(measure(objects), limits, rtol=0, atol=1), "GLB units or axes mismatch")
    bpy.ops.wm.open_mainfile(filepath=str(directory / "Strancice_Centrum.blend"))
    objects = mesh_objects()
    check({obj.name for obj in objects} == set(records), "Blend mesh names/count")
    for obj in objects:
        original = expected_area(records[obj.name])
        error = abs(roof_area(obj.data) - original)
        check(error < max(.27, original*.003), f"{obj.name}: roof and footprint area differ by {error:.2f} m²")
        check(obj.data.uv_layers.get("Meters") is not None, f"{obj.name}: UV map missing")
        edge_counts = Counter(tuple(sorted(edge)) for p in obj.data.polygons for edge in p.edge_keys)
        check(set(edge_counts.values()) == {2}, f"{obj.name}: open or non-manifold shell")
    print(f"PASS {len(manifest)} FBX, glTF/GLB a Blender; {len(objects)} uzavřených plášťů, UV, střecha a půdorys")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ROOT / "Assets/Generated")
    parser.add_argument("--shells", type=Path, default=ROOT / "Geo/Processed/building_shells.json")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    verify(args.assets.resolve(), args.shells.resolve())
