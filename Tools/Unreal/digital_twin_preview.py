"""Opt-in editor preview of the V0.7.5 additive layer. No Unreal dependency for validation."""
from collections import defaultdict
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

ART = Path(__file__).resolve().parents[2] / "Assets/Source/DigitalTwin"
CELL_CM = 12800


def vector(values, field):
    if len(values) != 3 or not all(isfinite(x) for x in values):
        raise ValueError(f"Invalid {field}: {values}")
    return tuple(values)


def plan(manifest, lod, source=ART):
    if lod not in (0, 1):
        raise ValueError("Vegetation detail must be 0 or 1")
    if (manifest["origin_en_bpv_m"] != [475997, 5533933, 425]
            or manifest["ue_axis"] != "X east, Y south, Z up, cm"
            or manifest["unit"] != "metres" or manifest["variant"] != "visual only"):
        raise ValueError("Incompatible V0.7.5 coordinate system or collision policy")
    tiles, models = {}, {}
    for row in manifest["files"]:
        if not row["file"].endswith(".fbx") or row["lod"] != (lod if row["prototype"] else 0):
            continue
        name = row["group"]
        target = models if row["prototype"] else tiles
        if (not re.fullmatch(r"[a-zA-Z0-9_]+", name) or name in models or name in tiles
                or row["file"] != f"{name}_LOD{row['lod']}.fbx" or row["collision"] is not False):
            raise ValueError(f"Unexpected visual mesh {name}")
        vector(row["anchor_cm"], "anchor")
        if not row["materials"] or set(row["materials"]).difference(manifest["swatches"]):
            raise ValueError(f"Missing material swatch on {name}")
        if sha256((source / row["file"]).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Hash mismatch for {name}")
        target[name] = dict(row, layer="DigitalTwin")
    cells = defaultdict(list)
    for instance in manifest["instances"]:
        model = instance["model"]
        x, y, z = vector(instance["point_cm"], "instance position")
        scale = vector(instance["scale"], "instance scale")
        if (model not in models or min(scale) <= 0 or not isfinite(instance["yaw"])
                or not (0 <= x <= 201600 and 0 <= y <= 201600)):
            raise ValueError(f"Invalid vegetation placement {model}")
        cells[model, int(x // CELL_CM), int(y // CELL_CM)].append(((x, y, z), instance["yaw"], scale))
    # A missing group in a partial checkout must not silently erase prior actors.
    if (len(tiles), len(models), len(manifest["instances"])) != (30, 12, 1014):
        raise ValueError("Incomplete V0.7.5 asset set")
    return tiles, models, cells


def load():
    return json.loads((ART / "exports.json").read_text(encoding="utf-8"))


def place(actors, static_mesh, palette_class, tag, mode):
    if mode not in ("LOD0", "LOD1"):
        raise ValueError("Use LOD0, LOD1 or unset STRANCICE_V075_VISUAL")
    manifest = load()
    tiles, models, cells = plan(manifest, int(mode[-1]))
    import unreal
    from strancice_materials import save_asset

    palette = palette_class(ART, {}, manifest["swatches"], root="/Game/Strancice/DigitalTwin/Materials", mapped={})
    # The reeds and some nets use thin strips.
    for slot in ("DT_Reed", "DT_Dry", "DT_Net", "DT_Wire"):
        material = palette.material(slot)
        if not material.get_editor_property("two_sided"):
            material.set_editor_property("two_sided", True)
            unreal.MaterialEditingLibrary.recompile_material(material)
            save_asset(material)
    meshes = {name: static_mesh(ART / row["file"], row, palette)
              for name, row in {**tiles, **models}.items()}
    for name, row in tiles.items():
        actor = actors.upsert(f"V075_{name}", unreal.StaticMeshActor, row["anchor_cm"], spatial=True)
        component = actor.static_mesh_component
        component.modify()
        component.set_static_mesh(meshes[name])
        component.set_collision_profile_name("NoCollision")
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        actor.set_editor_property("tags", [tag, "V075_Visual"])
    for (model, x, y), items in sorted(cells.items()):
        origin = (x * CELL_CM, y * CELL_CM, 0)
        label = f"V075_Foliage_{model}_{x:02}_{y:02}"
        actor = actors.upsert(label, unreal.StranciceFoliageCell, origin, spatial=True)
        transforms = [unreal.Transform(location=unreal.Vector(*(a - b for a, b in zip(point, origin))),
                                       rotation=unreal.Rotator(yaw=yaw), scale=unreal.Vector(*scale))
                      for point, yaw, scale in items]
        if actor.configure(meshes[model], transforms) != len(transforms):
            raise RuntimeError(f"Incomplete visual cell {label}")
        actor.set_editor_property("tags", [tag, "V075_Foliage"])
    unreal.log(f"V0.7.5 visual preview: {len(tiles)} groups, {len(cells)} HISM batches, foliage {mode}")


if __name__ == "__main__":
    data = load()
    for detail in (0, 1):
        static, plants, batches = plan(data, detail)
        triangles = sum(len(items) * plants[key[0]]["triangles"] for key, items in batches.items())
        print(f"LOD{detail}: {len(static)} groups, {len(plants)} models, {len(batches)} HISM batches, "
              f"{triangles} foliage triangles before culling")
