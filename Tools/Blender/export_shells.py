"""Build individually addressable RÚIAN shells, Blender scene, GLB and UE FBX."""
import argparse
from collections import defaultdict
import json
from math import hypot
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

ROOT = Path(__file__).resolve().parents[2]
LANDMARK_ASSETS = {
    "14544661": "Sokolovna",
    "14545942": "ZS_Emila_Kolbena",
    "14548020": "Obecni_Urad",
}
PALETTE = [
    ("Plaster_Warm", (.57, .51, .42, 1), .86),
    ("Plaster_Chalk", (.67, .64, .57, 1), .84),
    ("Plaster_Stone", (.48, .47, .44, 1), .90),
    ("Brick_Tile", (.34, .12, .077, 1), .81),
    ("Concrete_Roof", (.19, .20, .195, 1), .84),
    ("Metal_Roof", (.22, .245, .25, 1), .53),
]


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    return mat


def signed_area(points):
    return sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(points, points[1:] + points[:1]))


def oriented(ring, positive):
    return ring if (signed_area(ring) > 0) == positive else list(reversed(ring))


def nearest_roof(samples, plane, northing, easting):
    if not len(samples):
        return plane
    d2 = (samples[:, 0] - easting)**2 + (samples[:, 1] - northing)**2
    order = np.argsort(d2)[:6]
    if d2[order[0]] > 22:
        return plane
    weights = 1 / (d2[order] + .55)
    return float(np.clip(np.dot(weights, samples[order, 2]) / weights.sum(), plane-4, plane+4))


def make_shell(record, materials):
    rings = [oriented(ring, index == 0) for index, ring in enumerate(record["rings_blender_m"])]
    locations, constraints = [], []
    for ring in rings:
        start = len(locations)
        locations.extend(ring)
        constraints += [(start + i, start + ((i + 1) % len(ring))) for i in range(len(ring))]
    samples = np.asarray(record["roof_samples_blender_m"], dtype=float)
    if len(samples):
        for x, y, _ in samples:
            if all(hypot(x-edge_x, y-edge_y) >= .65 for edge_x, edge_y in locations[:sum(map(len, rings))]):
                locations.append((x, y))
    indices = [list(range(len(rings[0])))]
    xy, _, triangles, origins, _, _ = delaunay_2d_cdt(
        [Vector(v) for v in locations], constraints, indices, 3, 0.00005)
    if not triangles:
        raise ValueError(f"No roof was triangulated for {record['id']}")
    inverse = {original: index for index, source in enumerate(origins) for original in source}
    plane = record["roof_z_m"]
    lo = record["bottom_z_m"]
    tops = [max(lo + 2.0, nearest_roof(samples, plane, y, x)) for x, y in xy]
    verts = [(x, y, z) for (x, y), z in zip(xy, tops)] + [(x, y, lo) for x, y in xy]
    count = len(xy)
    roof = [tuple(face) for face in triangles]
    floor = [tuple(index+count for index in reversed(face)) for face in triangles]
    walls = []
    for start, end in constraints:
        a, b = inverse[start], inverse[end]
        if a != b:
            walls.append((a+count, b+count, b, a))
    code = int(record["id"].split("_")[0])
    wall_mat = code % 3
    roof_mat = 3 + code % 3
    if record["landmark"]:
        wall_mat, roof_mat = {
            "14544661": (1, 3),
            "14545942": (1, 4),
            "14548020": (0, 5),
        }[str(code)]
    name = "SO_" + record["id"]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], roof + floor + walls)
    if mesh.validate():
        raise ValueError(f"Invalid source mesh: {name}")
    mesh.update()
    mesh.materials.append(materials[wall_mat])
    mesh.materials.append(materials[roof_mat])
    uvs = mesh.uv_layers.new(name="Meters")
    for polygon in mesh.polygons:
        face = polygon.index
        polygon.material_index = int(face < len(roof))
        if face >= len(roof) + len(floor):
            a, b, _, _ = [mesh.vertices[v].co for v in polygon.vertices]
            span = (b-a).length
            height_a = mesh.vertices[polygon.vertices[3]].co.z - a.z
            height_b = mesh.vertices[polygon.vertices[2]].co.z - b.z
            coords = ((0, 0), (span, 0), (span, height_b), (0, height_a))
        else:
            coords = [mesh.vertices[v].co.xy for v in polygon.vertices]
        for loop_index, uv in zip(polygon.loop_indices, coords):
            uvs.data[loop_index].uv = uv
    obj = bpy.data.objects.new(name, mesh)
    obj["height_method"] = record["height_method"]
    obj["landmark"] = record["landmark"] or ""
    bpy.context.collection.objects.link(obj)
    return obj


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def export_fbx(path, objects):
    select(objects)
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
                             object_types={"MESH"}, axis_forward="-Y", axis_up="Z",
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                             bake_anim=False, mesh_smooth_type="FACE")


def expected_bounds(objects):
    coords = np.array([vertex.co[:] for obj in objects for vertex in obj.data.vertices])
    coords[:, 1] *= -1
    return [np.round(coords.min(axis=0)*100, 2).tolist(), np.round(coords.max(axis=0)*100, 2).tolist()]


def exports(directory, filename):
    records = json.loads(filename.read_text(encoding="utf-8"))
    if not records:
        raise ValueError("No detail building shells")
    directory.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    settings = bpy.context.scene.unit_settings
    settings.system = "METRIC"
    settings.scale_length = 1
    materials = [material(*data) for data in PALETTE]
    groups = defaultdict(list)
    for record in records:
        code = record["id"].split("_")[0]
        if record["category"] == "A":
            group = LANDMARK_ASSETS[code]
        else:
            # 125 m bins for separate Static Mesh bounds and future streaming.
            east, north = np.array(record["rings_blender_m"][0]).mean(axis=0)
            group = f"Centrum_{int((east-653)//125):02d}_{int((-north-793)//125):02d}"
        groups[group].append(make_shell(record, materials))
    all_objects = [obj for group in groups.values() for obj in group]
    bpy.ops.wm.save_as_mainfile(filepath=str(directory / "Strancice_Centrum.blend"))
    select(all_objects)
    bpy.ops.export_scene.gltf(filepath=str(directory / "Strancice_Centrum.glb"),
                              export_format="GLB", use_selection=True)
    manifest = {}
    for name, objects in sorted(groups.items()):
        path = directory / (name + ".fbx")
        export_fbx(path, objects)
        manifest[name] = {
            "file": path.name, "bounds_ue_cm": expected_bounds(objects),
            "objects": [obj.name for obj in objects],
            "category": "A" if name in LANDMARK_ASSETS.values() else "B",
        }
    (directory / "mesh_import.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(all_objects)} buildings as {len(manifest)} FBX files plus one GLB and one .blend")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shells", type=Path, default=ROOT / "Geo/Processed/building_shells.json")
    parser.add_argument("--output", type=Path, default=ROOT / "Assets/Generated")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    exports(args.output.resolve(), args.shells.resolve())
