"""Run from the Unreal Editor Python console with the dedicated geo level open."""
import json
import os
from pathlib import Path
import unreal

TAG = "Strancice_Geo_Prototype"
DESTINATION = "/Game/Strancice/Geo/BuildingShells"
ASSETS = Path(os.environ.get(
    "STRANCICE_GENERATED_ASSETS",
    str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "Assets/Generated"),
)).resolve()


def asset_task(name, record):
    path = ASSETS / record["file"]
    if not path.is_file():
        raise FileNotFoundError(path)
    options = unreal.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type", False)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("import_materials", True)
    options.set_editor_property("import_textures", False)
    mesh_data = options.get_editor_property("static_mesh_import_data")
    for prop, value in {
        "combine_meshes": True, "auto_generate_collision": False,
        "convert_scene": True, "convert_scene_unit": True, "force_front_x_axis": False,
        "transform_vertex_to_absolute": True,
    }.items():
        mesh_data.set_editor_property(prop, value)
    task = unreal.AssetImportTask()
    for prop, value in {
        "automated": True, "filename": str(path), "destination_name": name,
        "destination_path": DESTINATION, "replace_existing": False,
        "save": False, "options": options, "factory": unreal.FbxFactory(),
    }.items():
        task.set_editor_property(prop, value)
    return task


def as_list(vector):
    return [float(vector.x), float(vector.y), float(vector.z)]


def check_bounds(name, mesh, expected):
    box = mesh.get_bounding_box()
    coords = [as_list(box.min), as_list(box.max)]
    error = max(abs(a - b) for lo, hi in zip(coords, expected) for a, b in zip(lo, hi))
    if error > 3.0:
        raise RuntimeError(f"{name}: FBX scale/orientation mismatch {coords}; expected {expected}. "
                           "Check FBX importer axis and unit options before placing any actors.")


def run():
    manifest = json.loads((ASSETS / "mesh_import.json").read_text(encoding="utf-8"))
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    prior = {actor.get_actor_label(): actor for actor in subsystem.get_all_level_actors()
             if TAG in [str(tag) for tag in actor.get_editor_property("tags")]}
    compatible_meshes = {}
    for name, record in manifest.items():
        path = f"{DESTINATION}/{name}.{name}"
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if mesh is None:
            task = asset_task(name, record)
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            meshes = [obj for obj in task.get_objects() if isinstance(obj, unreal.StaticMesh)]
            if len(meshes) != 1:
                raise RuntimeError(f"{name}: expected one static mesh, got {len(meshes)}")
            mesh = meshes[0]
        if not isinstance(mesh, unreal.StaticMesh):
            raise TypeError(f"{path} is occupied by a non-mesh asset")
        check_bounds(name, mesh, record["bounds_ue_cm"])
        compatible_meshes[name] = mesh
    with unreal.ScopedEditorTransaction("Place Strancice geodata building shells"):
        for name, mesh in compatible_meshes.items():
            label = f"{TAG}_{name}"
            actor = prior.get(label)
            if actor is None:
                actor = subsystem.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector())
                if actor is None:
                    raise RuntimeError(f"{name}: could not spawn the static mesh actor")
                actor.set_actor_label(label)
                actor.set_editor_property("tags", [TAG])
            actor.set_actor_location_and_rotation(unreal.Vector(), unreal.Rotator(), False, True)
            actor.set_actor_scale3d(unreal.Vector(1, 1, 1))
            actor.static_mesh_component.set_static_mesh(mesh)
            actor.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    unreal.log(f"Placed or updated {len(compatible_meshes)} Strancice geodata shell actors. Review and save the level.")


if __name__ == "__main__":
    run()
