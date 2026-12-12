"""Export the checked V0.4.3 snapshot as local FBX tiles and reusable foliage meshes."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Tools/Blender/Visual"))
from mesh import fbx

BASE = ROOT / "Geo/CompleteWorld"
CELL = 128
WORLD = 2016


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def ue(vector):
    return [round(vector.x * 100, 4), round(-vector.y * 100, 4), round(vector.z * 100, 4)]


def cell(point):
    return tuple(max(0, min((WORLD - 1) // CELL, int(v // CELL))) for v in (point.x, -point.y))


def material_name(name):
    if name.startswith("DMR ·"):
        return "TerrainLandcover"
    if name.startswith("Voda ·"):
        return "WorldWater"
    return re.sub(r"\.\d{3}$", "", name)


def pieces(obj):
    if obj.type == "MESH":
        yield obj, obj.matrix_world
    elif obj.instance_collection:
        model = obj.instance_collection
        offset = Matrix.Translation(-model.instance_offset)
        for part in model.all_objects:
            if part.type == "MESH":
                yield part, obj.matrix_world @ offset @ part.matrix_world


def export_mesh(name, items, pivot, temporary, out):
    copied = []
    data_blocks = []
    extremes = [Vector((float("inf"),) * 3), Vector((-float("inf"),) * 3)]
    slots = set()
    for part, transform in items:
        data = part.data.copy()
        data_blocks.append(data)
        data.transform(Matrix.Translation(-pivot) @ transform)
        for index, material in enumerate(data.materials):
            if material:
                key = material_name(material.name)
                slots.add(key)
                data.materials[index] = bpy.data.materials.get(key) or bpy.data.materials.new(key)
        for vertex in data.vertices:
            for index, value in enumerate(vertex.co):
                extremes[0][index] = min(extremes[0][index], value)
                extremes[1][index] = max(extremes[1][index], value)
        obj = bpy.data.objects.new(part.name, data)
        temporary.objects.link(obj)
        copied.append(obj)
    if not copied or not slots:
        raise ValueError(f"{name}: no exportable geometry or materials")
    file = out / (name + ".fbx")
    fbx(file, copied)
    for obj, data in zip(copied, data_blocks):
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(data)
    return dict(file=file.name, blender_bounds_m=[list(v) for v in extremes], materials=sorted(slots))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    if (scene["horizontal_epsg"], scene["vertical_epsg"], tuple(scene["origin_en_bpv_m"]),
            scene["world_m"], tuple(scene["detail_ue_m"])) != (
            25833, 8357, (475997, 5533933, 425), WORLD, (653, 793, 1153, 1293)):
        raise ValueError("Unexpected coordinate system, datum or extents")
    layers = {c.name[:2]: c for c in scene.collection.children}
    images = {Path(bpy.path.abspath(i.filepath)).resolve() for i in bpy.data.images
              if i.source == "FILE" and not i.packed_file}
    missing = sorted(str(path) for path in images if not path.is_file())
    if missing:
        raise FileNotFoundError("Missing original textures: " + ", ".join(missing))

    staging_scene = bpy.data.scenes.new("UE export staging")
    staging_scene.unit_settings.system = scene.unit_settings.system
    staging_scene.unit_settings.scale_length = scene.unit_settings.scale_length
    temporary = staging_scene.collection
    bpy.context.window.scene = staging_scene
    groups = defaultdict(list)
    identities = {}
    square = read(BASE / "SquareFBX/placement.json")["assets"]
    square_ids = {row["ruian_id"] for row in square}
    shell_ids = {row["id"].partition("_")[0] for row in read(ROOT / "Geo/Processed/building_shells.json")}

    tiles = []
    # Preserve the shared terrain seams and vertex-colour layer as authored.
    for obj in sorted(layers["01"].all_objects, key=lambda o: o.name):
        center = sum((obj.matrix_world @ Vector(v) for v in obj.bound_box), Vector()) / 8
        pivot = Vector((center.x, center.y, 0))
        mesh = export_mesh(obj.name, pieces(obj), pivot, temporary, out)
        tiles.append(dict(**mesh, layer="Terrain", anchor_cm=ue(pivot), collision=True))

    for prefix, layer in (("02", "Road"), ("03", "Rail"), ("04", "Building"),
                          ("05", "Furniture"), ("07", "Water"), ("08", "Vltava")):
        objects = (next(c for c in layers[prefix].children if c.name.startswith("Vltava")).all_objects
                   if prefix == "08" else layers[prefix].all_objects)
        for obj in sorted(objects, key=lambda o: o.name):
            anchor = obj.matrix_world.translation
            kind = obj.get("source_layer", "")
            collision = layer == "Road" and kind in {"Asphalt", "Setts", "Walk", "Curb", "Square", "Barrier"}
            ruian = str(obj.get("ruian_id", ""))
            destination = kind if collision else "Visual"
            if layer == "Building":
                foundation = not ruian and "max_gap_m" in obj
                if foundation:
                    ruian = re.fullmatch(r"RÚIAN (\d+)_\d+ · doplnění soklu", obj.name).group(1)
                    anchor = obj.matrix_world @ Vector(obj.bound_box[0])
                if not ruian:
                    raise ValueError(f"Unregistered building: {obj.name}")
                if not foundation:
                    identities.setdefault(ruian, ue(anchor))
                if ruian in square_ids and not foundation:
                    continue
                collision = ruian not in shell_ids and not foundation
            if layer == "Rail":
                collision = False
            groups[layer, destination, *cell(anchor), collision].extend(pieces(obj))

    if len(identities) != 959 or not square_ids <= identities.keys():
        raise ValueError("Building identities do not match the delivery")
    source = ROOT / "Assets/Source"
    landmarks = [read(path) for path in (source / "Landmarks").glob("*/asset.json")]
    housing = read(source / "Environment/Residential/asset_catalog.json")["houses"]
    for row in [*landmarks, *housing]:
        identifier = str(row["ruian_id"]) if "ruian_id" in row else row["id"].partition("_")[0]
        if identifier not in identities:
            raise ValueError(f"Missing detailed building RÚIAN {identifier}")
        identities[identifier] = row["anchor_ue_cm"]
    for (layer, surface, x, y, collision), items in sorted(groups.items()):
        if not items:
            continue
        pivot = Vector((x * CELL, -y * CELL, 0))
        name = f"{layer}_{surface}_{x:02}_{y:02}_{int(collision)}"
        mesh = export_mesh(name, items, pivot, temporary, out)
        tiles.append(dict(**mesh, layer=layer, surface=surface, anchor_cm=ue(pivot), collision=collision))

    # These three meshes have independently verified local pivots. Use the delivered files.
    for row in square:
        if row["ue_actor_rotation"] != [0, 0, 0] or row["ue_actor_scale"] != [1, 1, 1]:
            raise ValueError("Unexpected square FBX transform")
        identities[row["ruian_id"]] = row["ue_actor_location_cm"]
        tiles.append(dict(file=row["file"], layer="Square", anchor_cm=row["ue_actor_location_cm"], collision=False,
                          ruian_id=row["ruian_id"], blender_bounds_m=row["blender_metric_bounds"]))

    plants = defaultdict(list)
    models = {}
    for obj in sorted(layers["06"].all_objects, key=lambda o: o.name):
        prototype = obj.instance_collection
        name = prototype.name.split(" · ", 1)[1].replace(" ", "_")
        if name not in models:
            models[name] = export_mesh(name, ((part, part.matrix_world) for part in prototype.all_objects
                                             if part.type == "MESH"), Vector(), temporary, out)
        x, y = cell(obj.location)
        plants[name, x, y].append([ue(obj.location), round(-obj.rotation_euler.z * 57.29577951308232, 5),
                                   round(obj.scale.x, 6)])
    foliage = [dict(model=name, cell=[x, y], transforms=instances,
                    anchor_cm=[x * CELL * 100, y * CELL * 100, 0])
               for (name, x, y), instances in sorted(plants.items())]
    count = sum(len(row["transforms"]) for row in foliage)
    if count != 5985:
        raise ValueError(f"Expected 5985 authored foliage placements, got {count}")

    contract = dict(world_m=WORLD, center_m=list(scene["detail_ue_m"]), tiles=tiles, foliage=foliage,
                    foliage_models=models, buildings=identities,
                    source_normal_maps=sorted(str(p.relative_to(ROOT).as_posix()) for p in images if "Normal" in p.name))
    (out / "world.json").write_text(json.dumps(contract, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS {len(tiles)} tiles/assets, {len(identities)} RÚIAN IDs, {count} vegetation placements, "
          f"{len(foliage)} HISM groups, {len(images)} original texture files")


if __name__ == "__main__":
    main()
