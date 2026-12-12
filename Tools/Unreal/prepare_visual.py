"""Validate the visual delivery and stage manifest, collision-independent shells and UE-ready PCM."""

import argparse
import ast
import json
import math
from pathlib import Path
import struct
import sys
import wave

from PIL import Image
from shapely.geometry import LineString, Point

from prepare_world import Terrain, footprints, lines_for, surfaces

REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO / "Assets/Source"
REFERENCES = REPO / "Geo/References"
sys.path.insert(0, str(REPO / "Tools/Blender/Visual"))
from stage_background import stage


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_fbx(folder, record):
    path = folder / (record.get("fbx") or record["file"])
    with path.open("rb") as file:
        require(file.read(21) == b"Kaydara FBX Binary  \x00", f"Missing or invalid FBX data: {path}")
    require(record["materials"] and record["triangles"] > 0 and record["uv"] == "Meters", str(path))
    require(all(a < b for a, b in zip(*record["blender_bounds_m"])), f"Invalid bounds: {path}")


def ue_coords(east, north, height):
    return [(east - 475997) * 100, (5533933 - north) * 100, (height - 425) * 100]


def verify_coords(terrain, coords, expected, label):
    require(max(abs(a - b) for a, b in zip(coords, expected)) < .2, f"{label}: inconsistent anchor")
    require(terrain.bounds.covers(Point(coords[0] / 100, coords[1] / 100)), f"{label}: outside detail map")


def prepare_landmarks(terrain, output):
    refs_path = REFERENCES / "Facade/footprints.json"
    controls = read(refs_path)
    filtered = output / "building_shells.json"
    original = REPO / "Geo/Processed/building_shells.json"
    stage(original, refs_path, filtered)
    require(len(read(original)) == 171 and len(read(filtered)) == 164 and len(controls) == 7,
            "Expected seven individual replacements and 164 retained shells")
    result = []
    for key, control in sorted(controls.items()):
        folder = SOURCE / "Landmarks" / key
        record = read(folder / "asset.json")
        anchor = record["anchor_ue_cm"]
        require(record["ruian_id"] == control["ruian_id"] and anchor == control["anchor_ue_cm"],
                f"{key}: footprint registration changed")
        verify_coords(terrain, anchor, ue_coords(*record["anchor_en_bpv_m"]), key)
        for mesh in (record, *record["parts"]):
            verify_fbx(folder, mesh)
        at_pivot = terrain.z(anchor[0] / 100, anchor[1] / 100)
        floor_z = anchor[2] / 100 + record["blender_bounds_m"][0][2]
        bounds = record["blender_bounds_m"]
        foundation_cover = []
        for polygon in control["footprint_en_m"]:
            for ring in polygon:
                outline = LineString([*ring, ring[0]])
                for index in range(math.ceil(outline.length / .25)):
                    sample = outline.interpolate(index * .25)
                    ground = terrain.z(anchor[0] / 100 + sample.x, anchor[1] / 100 - sample.y)
                    foundation_cover.append(100 * (ground - floor_z))
        result.append({**record, "key": key, "pivot_ground_difference_cm": round(anchor[2] - 100 * at_pivot, 1),
                       "foundation_bounds_vs_pivot_ground_cm": round(100 * (floor_z - at_pivot), 1),
                       "min_terrain_above_foundation_bound_cm": round(min(foundation_cover), 1),
                       "world_xy_bounds_cm": [[anchor[0] + bounds[0][0] * 100, anchor[1] - bounds[1][1] * 100],
                                               [anchor[0] + bounds[1][0] * 100, anchor[1] - bounds[0][1] * 100]]})
    return result


def prepare_vegetation(terrain):
    folder = SOURCE / "Vegetation"
    models = {record["asset_id"]: record for record in read(folder / "catalog.json")
              if record["asset_id"].startswith("Broadleaf_")}
    require(len(models) == 2, "Expected two broadleaf assets")
    for record in models.values():
        require([v["LOD"] for v in record["variants"]] == [0, 1], "Both authored tree LODs are required")
        for mesh in record["variants"]:
            verify_fbx(folder, mesh)
    result = []
    for item in read(REFERENCES / "Vegetation/positions.geojson")["features"]:
        place = item["properties"]
        verify_coords(terrain, place["ue_cm"], ue_coords(*item["geometry"]["coordinates"], place["base_bpv_m"]), place["id"])
        model = models[place["model"]]["variants"][0]
        x, y, z = model["dimensions_blender_m"]
        height = place["height_est_m"] / z
        crown = place["crown_diameter_est_m"] / ((x + y) / 2)
        require(.25 <= min(crown, height) <= max(crown, height) < 2, f"{place['id']}: unreasonable tree scale")
        result.append({**place, "scale": [crown, crown, height],
                       "ground_difference_cm": round(place["ue_cm"][2] - 100 * terrain.z(*(v / 100 for v in place["ue_cm"][:2])), 1)})
    require(len({p["id"] for p in result}) == len(result) > 0, "Tree IDs must be unique")
    return models, result


def prepare_furniture(terrain):
    folder = SOURCE / "Furniture"
    catalog = {row["asset_id"]: row for row in read(folder / "catalog.json")}
    for row in catalog.values():
        verify_fbx(folder, row)
    buildings = footprints()
    safe, closed = lines_for(terrain)
    surface = surfaces(terrain, safe, closed, buildings)
    roads = surface["Asphalt"].union(surface["Setts"])
    result = []
    for place in read(REFERENCES / "Street/furniture_positions.json"):
        row = catalog[place["model"]]
        east, north = place["epsg25833"]
        x, y, _ = ue_coords(east, north, 425)
        p = Point(x / 100, y / 100)
        radius = max(row["dimensions_blender_m"][:2]) / 2
        require(terrain.bounds.covers(p), f"{place['id']}: outside the detail area")
        require(buildings.distance(p) > radius + .2, f"{place['id']}: overlaps existing building")
        require(roads.distance(p) > radius + .2, f"{place['id']}: overlaps driving surface")
        path_lift = .21 if surface["Walk"].covers(p) else 0
        result.append({**place, "ue_cm": [x, y, round(100 * (terrain.z(x / 100, y / 100) + path_lift), 2)]})
    require(len({p["id"] for p in result}) == len(result), "Duplicate furniture placement")
    return catalog, result


def stage_pcm(source_path, target_path, channels, hz, seconds):
    with wave.open(str(source_path), "rb") as source:
        require(source.getsampwidth() == 3 and source.getframerate() == hz == 48000
                and source.getnchannels() == channels, f"{source_path}: expected declared PCM24/48 kHz")
        frames = source.getnframes()
        require(abs(frames / hz - seconds) < .0001, f"{source_path}: wrong duration")
        samples = source.readframes(frames)
        require(len(samples) == frames * channels * 3, f"{source_path}: truncated")
    # Keep the most significant two PCM bytes without changing timing or gain.
    data = bytearray(len(samples) // 3 * 2)
    data[0::2], data[1::2] = samples[1::3], samples[2::3]
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(target_path), "wb") as target:
        target.setparams((channels, 2, hz, frames, "NONE", "not compressed"))
        target.writeframes(data)
    return data


def prepare_audio(output):
    folder = SOURCE / "Audio"
    audio = output / "Audio"
    audio.mkdir(exist_ok=True)
    records = []
    for group in read(folder / "audio.json"):
        for record in group["files"]:
            name = record["file"]
            data = stage_pcm(folder / name, audio / name, record["channels"], record["hz"], record["seconds"])
            if record["loop"]:
                a = struct.unpack_from("<hh", data)
                b = struct.unpack_from("<hh", data, len(data) - 4)
                require(max(abs(x - y) for x, y in zip(a, b)) <= 2, f"{name}: audible loop step")
            records.append({**record, "source": group["source"]})
    require(len(records) == 9 and sum(bool(row["loop"]) for row in records) == 1, "Expected one loop and eight footstep clips")
    return records


def prepare_materials():
    catalog = read(SOURCE / "Materials/materials.json")
    for name, material in catalog.items():
        textures = material.get("files", {"Leaf": material["asset"]})
        for semantic, filename in textures.items():
            with Image.open(SOURCE / "Materials" / filename) as image:
                size = material.get("resolution", 2048)
                require(image.size == (size, size), f"{filename}: unexpected resolution")
                if semantic in {"NormalGL", "Roughness", "Leaf"}:
                    require(image.mode == {"NormalGL": "RGB", "Roughness": "L", "Leaf": "RGBA"}[semantic],
                            f"{filename}: invalid color channels")
                if semantic == "Leaf":
                    require(image.getchannel("A").getextrema() == (0, 255), f"{filename}: empty mask")
                image.load()
    source = ast.parse((REPO / "Tools/Blender/Visual/mesh.py").read_text(encoding="utf-8"))
    swatches = next(node.value for node in source.body if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == "SWATCHES" for target in node.targets))
    return catalog, ast.literal_eval(swatches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REPO / "Unreal/Saved/Strancice/Visual")
    parser.add_argument("--environment-plan", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    terrain = Terrain()
    landmarks = prepare_landmarks(terrain, args.output)
    trees, tree_positions = prepare_vegetation(terrain)
    furniture, furniture_positions = prepare_furniture(terrain)
    audio = prepare_audio(args.output)
    textures, swatches = prepare_materials()
    vehicle_dir = SOURCE / "Vehicles/Lipa_16"
    vehicle = read(vehicle_dir / "asset.json")
    verify_fbx(vehicle_dir, vehicle)
    require(vehicle["root"] == "chassis" and vehicle["wheel_centers_ue_cm"] == {
        "wheel_fl": [129, -79, 34], "wheel_fr": [129, 79, 34],
        "wheel_rl": [-129, -79, 34], "wheel_rr": [-129, 79, 34],
    }, "Lipa wheel centers differ from the existing Chaos configuration")
    mesh_records = [*landmarks, *(part for r in landmarks for part in r["parts"]),
                    *(v for r in trees.values() for v in r["variants"]), *furniture.values(), vehicle]
    unknown = {name for row in mesh_records for name in row["materials"]} - swatches.keys()
    require(not unknown, f"Unknown FBX material slots: {unknown}")
    manifest = dict(landmarks=landmarks, trees=trees, tree_positions=tree_positions, furniture=furniture,
                    furniture_positions=furniture_positions, audio=audio, textures=textures, swatches=swatches, vehicle=vehicle)
    if args.environment_plan:
        from prepare_environment import SOURCE as environment_source, stage_catalog

        environment = stage_catalog(args.environment_plan, terrain, swatches)
        replacements = {label.removeprefix("House_") for label in environment["placements"] if label.startswith("House_")}
        shell_file = args.output / "building_shells.json"
        shells = read(shell_file)
        retained = [row for row in shells if row["id"] not in replacements]
        require(len(replacements) == 12 and len(retained) == len(shells) - len(replacements),
                "Each V0.4.2 house must replace one existing visual shell")
        shell_file.write_text(json.dumps(retained, ensure_ascii=False) + "\n", encoding="utf-8")
        environment["audio"] = read(environment_source / "Audio/audio.json")
        for record in environment["audio"]:
            name = record["file"]
            stage_pcm(environment_source / "Audio" / name, args.output / "EnvironmentAudio" / name,
                      record["channels"], record["hertz"], record["seconds"])
        manifest["environment"] = environment
        print(f"PASS V0.4.2: {len(replacements)} replacements, {len(retained)} background shells, "
              f"{len(environment['meshes'])} FBX and {len(environment['audio'])} staged sounds")
    (args.output / "visual_import.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"PASS {len(landmarks)} landmark anchors, {len(tree_positions)} trees, "
          f"{len(furniture_positions)} furniture placements and {len(audio)} sounds")
    print("Landmark pivot minus R16 (cm):", {row["asset_id"]: row["pivot_ground_difference_cm"] for row in landmarks})
    south = next(row for row in landmarks if row["ruian_id"] == "26715031")
    print("South block: minimum R16 cover above foundation lower bound (cm):",
          south["min_terrain_above_foundation_bound_cm"])


if __name__ == "__main__":
    main()
