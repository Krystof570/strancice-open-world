"""Stage the V0.4.2 art catalog for the existing visual-map importer."""

import ast
import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets/Source/Environment"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def assignment(path, name):
    return ast.literal_eval(next(node.value for node in ast.parse(path.read_text(encoding="utf-8")).body
                                 if isinstance(node, ast.Assign)
                                 and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)))


def stage_catalog(plan_path, terrain, swatches):
    plan = read(plan_path)
    infrastructure, residential, vegetation, vehicles = (
        read(SOURCE / group / "asset_catalog.json") for group in
        ("Infrastructure", "Residential", "Vegetation", "Vehicles")
    )
    if infrastructure["parent_tin_sha256"] != plan["parent_tin_sha256"]:
        raise ValueError("V0.4.2 artwork was authored for a different driving surface")

    meshes = {}

    def add(folder, record):
        path = Path(folder) / record["file"]
        key = path.as_posix()
        if key in meshes:
            raise ValueError(f"Duplicate environment asset {key}")
        with (SOURCE / path).open("rb") as source:
            if source.read(21) != b"Kaydara FBX Binary  \x00":
                raise ValueError(f"Invalid FBX: {key}")
        meshes[key] = {**record, "blender_bounds_m": record["bounds_blender_m"]}
        return key

    def position(values):
        x, y, z = values
        if not all(math.isfinite(v) for v in values) or not terrain.bounds.covers(Point(x / 100, y / 100)):
            raise ValueError(f"Invalid environment anchor: {values}")
        return [x, y, z]

    placements = {}

    def place(label, mesh, point, **props):
        if label in placements:
            raise ValueError(f"Duplicate environment actor {label}")
        placements[label] = dict(mesh=mesh, position_cm=position(point), **props)

    for row in residential["houses"]:
        place(f"House_{row['id']}", add("Residential", row), row["anchor_ue_cm"], tags=[f"RUIAN_{row['id']}"])

    for row in infrastructure["fbx"]:
        x, y, z = row["anchor_ue_cm"]
        if z is None:
            place(Path(row["file"]).stem, add("Infrastructure", row), (x, y, row["preview_ue_z_cm"]),
                  tags=["RailPreviewHeight"])
        else:
            place(Path(row["file"]).stem, add("Infrastructure", row), (x, y, z))

    kit = {row["object_id"]: add("Infrastructure/Kit", row) for row in infrastructure["kit"]}
    for index, row in enumerate(infrastructure["road_accessory_instances"]):
        place(f"RoadAccessory_{index:02}", kit[row["asset"]], [100 * value for value in row["position_m"]],
              yaw=row["yaw_ue_deg"], normal=row["surface_normal_ue"])
    for index, row in enumerate(infrastructure["station_candidates"]):
        x, y, _ = row["position_ue_cm"]
        place(f"{row['asset']}_{index:02}", kit[row["asset"]], (x, y, row["preview_z_cm"]),
              yaw=row["yaw_ue_deg"], tags=["RailPreviewHeight"])

    plants = {}
    for row in vegetation["types"]:
        plants.setdefault(row["type"], {})[row["lod"]] = add("Vegetation", row)
    for index, row in enumerate(plan["trees"]):
        if row["kind"] == "candidate planting":
            variants = plants[row["model"]]
            place(f"Plant_{index:02}", variants[0], row["position_ue_cm"],
                  yaw=(index * 67) % 360, scale=row.get("template_scale", 1), tags=["IllustrativePlanting"])
    for variants in plants.values():
        if 1 in variants:
            meshes[variants[0]]["lod1"] = variants[1]

    # Stand the unpowered preview vehicle along one rendered track. The 32 cm
    # rail head offset is from the Work track mesh, not a surveyed elevation.
    rail = plan["rail"]
    track = next(row for row in rail["tracks"] if row["source_id"] == "49532513")
    path = LineString(track["xy"])
    distance = path.length / 2
    before, mid, after = [path.interpolate(distance + shift) for shift in (-13, 0, 13)]
    yaw = math.atan2(after.y - before.y, after.x - before.x)
    nearest = min(range(len(track["xy"])), key=lambda index: mid.distance(Point(track["xy"][index])))
    height = rail["preview_ue_z_cm"] + 100 * track["relative_preview_z_m"][nearest] + 32
    train = vehicles["train"]
    for row in train["parts"]:
        x, y, z = row["pivot_ue_cm"]
        point = (mid.x * 100 + x * math.cos(yaw) - y * math.sin(yaw),
                 mid.y * 100 + x * math.sin(yaw) + y * math.cos(yaw), height + z)
        place(Path(row["file"]).stem, add(f"Vehicles/{train['folder']}", row), point,
              yaw=math.degrees(yaw), tags=["RailPreviewHeight"])

    cabin = vehicles["cabin"]
    cabin_parts = [dict(mesh=add(f"Vehicles/{cabin['folder']}", row), pivot_cm=row["pivot_ue_cm"])
                   for row in cabin["parts"]]
    if cabin["eye_forward_ue"] != [1, 0, 0]:
        raise ValueError("The driver eye should face forward along the chassis X axis")

    paints = assignment(ROOT / "Tools/Blender/Environment/common.py", "PAINT")
    mapped = {slot: pattern for slot, (_, _, _, pattern, _) in paints.items() if pattern}
    mapped.update({slot: "WornConcrete" for slot in ("WalkPavers", "DrivewayPavers", "PlatformPavers")})
    colors = {**swatches, **{slot: row[:3] for slot, row in paints.items()}}
    for slot in ("WalkPavers", "DrivewayPavers", "PlatformPavers"):
        colors[slot] = swatches["Concrete"]
    unknown = {slot for row in meshes.values() for slot in row["materials"]} - colors.keys()
    if unknown:
        raise ValueError(f"Unknown V0.4.2 slots: {sorted(unknown)}")
    textures = {name: {"files": {channel: meta["file"] for channel, meta in row["channels"].items()}}
                for name, row in read(SOURCE / "Materials/materials.json").items()}
    return dict(meshes=meshes, placements=placements, cabin_parts=cabin_parts, driver_eye_cm=cabin["eye_ue_cm"],
                swatches=colors, mapped=mapped, textures=textures)
