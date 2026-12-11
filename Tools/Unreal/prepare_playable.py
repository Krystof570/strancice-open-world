"""Assemble the detailed playable map after the native Landscape pass."""

import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dress_terrain
import import_prototype_vehicle
import import_shells
from strancice_materials import load_asset, make_flat_material, make_surface_material, save_asset

LEVEL = "/Game/Strancice/Maps/L_Strancice_GeoTest"
ROADS = "/Game/Strancice/Geo/Surfaces"
MAPS = "/Game/Strancice/Geo/Map"
TAG = "StranciceGeneratedPlayable"
META = "StranciceSourceHash"
COLORS = {
    "Setts": ((.23, .216, .193), .85), "Walk": ((.28, .263, .242), .87),
    "Curb": ((.31, .282, .248), .85), "Ballast": ((.12, .112, .104), .92),
    "Track": ((.145, .148, .155), .40), "Marking": ((.74, .73, .68), .70),
    "Barrier": ((.43, .23, .047), .85),
}


def import_asset(src, folder, name, kind, options=None):
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    asset = load_asset(folder, name, kind)
    if asset is not None and unreal.EditorAssetLibrary.get_metadata_tag(asset, META) == digest:
        return asset
    task = unreal.AssetImportTask()
    for prop, value in {
        "filename": str(src), "destination_path": folder, "destination_name": name,
        "automated": True, "replace_existing": asset is not None, "replace_existing_settings": True, "save": False,
    }.items():
        task.set_editor_property(prop, value)
    if options:
        task.set_editor_property("options", options)
        task.set_editor_property("factory", unreal.FbxFactory())
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    exact_path = f"{folder}/{name}.{name}"
    objects = [asset for asset in task.get_objects() if isinstance(asset, kind) and asset.get_path_name() == exact_path]
    if len(objects) != 1:
        raise RuntimeError(f"{exact_path} was not generated from {src}")
    unreal.EditorAssetLibrary.set_metadata_tag(objects[0], META, digest)
    return objects[0]


def fbx_options():
    options = unreal.FbxImportUI()
    for key, value in {
        "automated_import_should_detect_type": False, "mesh_type_to_import": unreal.FBXImportType.FBXIT_STATIC_MESH,
        "import_mesh": True, "import_as_skeletal": False, "import_textures": False, "import_materials": False,
    }.items():
        options.set_editor_property(key, value)
    data = options.get_editor_property("static_mesh_import_data")
    for key, value in {
        "combine_meshes": True, "auto_generate_collision": False, "convert_scene": True,
        "convert_scene_unit": True, "force_front_x_axis": False, "transform_vertex_to_absolute": True,
        "generate_lightmap_u_vs": False,
    }.items():
        data.set_editor_property(key, value)
    return options


def material_for(kind):
    if kind == "Asphalt":
        return make_surface_material("Asphalt012")
    color, roughness = COLORS[kind]
    return make_flat_material(f"M_Strancice_{kind}", color, roughness)


def vehicle_blueprint():
    folder = "/Game/Strancice/Vehicles"
    name = "BP_StrancicePrototype"
    path = f"{folder}/{name}"
    if load_asset(folder, name, unreal.Blueprint) is None:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", unreal.StranciceVehiclePawn.static_class())
        blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Blueprint, factory)
        if blueprint is None:
            raise RuntimeError(f"Could not create {path}")
        save_asset(blueprint)
    class_ = unreal.EditorAssetLibrary.load_blueprint_class(path)
    if class_ is None:
        raise RuntimeError(f"Could not load generated class {path}")
    return class_


class GeneratedActors:
    def __init__(self):
        self.editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.old = {}
        for actor in self.editor.get_all_level_actors():
            if TAG in [str(tag) for tag in actor.get_editor_property("tags")]:
                label = actor.get_actor_label()
                if label in self.old:
                    raise RuntimeError(f"Duplicate generated actor label {label}")
                self.old[label] = actor

    def upsert(self, name, type_, location, yaw=0, spawn_class=None):
        pos, rot = unreal.Vector(*location), unreal.Rotator(yaw=yaw)
        actor = self.old.pop(name, None)
        if actor is None:
            actor = self.editor.spawn_actor_from_class(spawn_class or type_, pos, rot)
            if actor is None:
                raise RuntimeError(f"Cannot create actor {name}")
            actor.set_actor_label(name)
            actor.set_editor_property("tags", [TAG])
        else:
            if not isinstance(actor, type_):
                raise TypeError(f"Unexpected class for generated actor {name}")
            actor.modify()
            actor.set_actor_location_and_rotation(pos, rot, False, True)
        # Keep the prototype loaded in its entirety, and accessible on a headless rerun.
        if actor.get_editor_property("is_spatially_loaded"):
            actor.set_editor_property("is_spatially_loaded", False)
        return actor

    def remove_stale(self):
        for actor in self.old.values():
            if not self.editor.destroy_actor(actor):
                raise RuntimeError(f"Could not remove obsolete generated actor {actor.get_actor_label()}")


def import_surfaces(geo, records, actors):
    # Disable legacy/Interchange switching before creating FBX tasks.
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 0")
    options = fbx_options()
    materials = {kind: material_for(kind) for kind in sorted({record["kind"] for record in records})}
    for record in records:
        name = record["name"]
        mesh = import_asset(geo / "Meshes" / f"{name}.fbx", ROADS, name, unreal.StaticMesh, options)
        bounds = mesh.get_bounding_box()
        observed = [[v.x, v.y, v.z] for v in (bounds.min, bounds.max)]
        if any(abs(a - b) > 3 for expected, actual in zip(record["bounds_cm"], observed)
               for a, b in zip(expected, actual)):
            raise RuntimeError(f"{name}: FBX bounds {observed} differ from {record['bounds_cm']}")
        mesh.set_material(0, materials[record["kind"]])
        if record["collision"] and not unreal.StranciceMeshImportLibrary.configure_static_collision(mesh, True):
            raise RuntimeError(f"{name}: could not build per-triangle collision")
        save_asset(mesh)
        actor = actors.upsert(name, unreal.StaticMeshActor, record["origin_cm"])
        component = actor.static_mesh_component
        component.modify()
        component.set_static_mesh(mesh)
        component.set_collision_profile_name("BlockAll" if record["collision"] else "NoCollision")
        component.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if record["collision"]
                                        else unreal.CollisionEnabled.NO_COLLISION)


def spawn_points(records, actors):
    for record in records:
        type_ = {"start": unreal.PlayerStart, "vehicle": unreal.StranciceVehiclePawn,
                 "info": unreal.StranciceInformationPoint}[record["kind"]]
        spawn_class = vehicle_blueprint() if record["kind"] == "vehicle" else None
        actor = actors.upsert(record["name"], type_, record["location_cm"], record["yaw"], spawn_class)
        if record["kind"] == "start":
            actor.set_editor_property("player_start_tag", "Primary" if record["name"] == "PlayerStart_Namesti" else "Backup")
        if record["kind"] == "vehicle" and not actor.has_usable_vehicle_setup():
            raise RuntimeError("The prototype chassis collision, reference pose or wheel positions are invalid")
        if record["text"]:
            for name, value in zip(("point_name", "description"), record["text"]):
                actor.set_editor_property(name, value)


def run(geo):
    manifest = json.loads((geo / "world_import.json").read_text(encoding="utf-8"))
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level.load_level(LEVEL):
        raise RuntimeError(f"Generate {LEVEL} with the terrain commandlet first")
    actors = GeneratedActors()
    dress_terrain.run(geo)
    import_shells.run(save_level=False)
    import_prototype_vehicle.import_vehicle(geo.parent)
    minimap = import_asset(geo / "T_StranciceMinimap.png", MAPS, "T_StranciceMinimap", unreal.Texture2D)
    save_asset(minimap)
    import_surfaces(geo, manifest["meshes"], actors)
    for record in manifest["splines"]:
        points = record["points_cm"]
        actor = actors.upsert("Spline_" + record["key"].replace(":", "_"), unreal.StranciceRoadSpline, points[0])
        actor.configure([unreal.Vector(*point) for point in points], record["key"], record["name"], record["kind"],
                        record["oneway"], record["width_cm"], *record["connections"])
    spawn_points(manifest["placements"], actors)
    actors.remove_stale()
    # World Partition external actor packages can be dirty independently of the level.
    if not level.save_current_level():
        raise RuntimeError(f"Failed to save {LEVEL}")
    if not unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True):
        raise RuntimeError("Failed to save generated content or external actor packages")
    unreal.log(f"Strancice: assembled {LEVEL} with {len(manifest['meshes'])} surfaces and "
               f"{len(manifest['splines'])} splines")


def main():
    saved = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())) / "Strancice"
    geo = Path(os.environ.get("STRANCICE_GEO_OUTPUT", str(saved / "Geo")))
    marker = saved / "playable_import.ok"
    marker.unlink(missing_ok=True)
    try:
        run(geo)
        marker.write_text(LEVEL + "\n", encoding="utf-8")
    except Exception:
        unreal.log_error(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
