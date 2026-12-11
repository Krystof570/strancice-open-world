"""Import the checked-in Strančice shells into the generated center level in UE 5.7."""

import json
import os
import sys
from pathlib import Path

import unreal

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from strancice_materials import load_asset, make_flat_material, make_plaster_instance, save_asset

TAG = "Strancice_Geo_Prototype"
DESTINATION = "/Game/Strancice/Geo/BuildingShells"
LEVEL = "/Game/Strancice/Maps/L_Strancice_GeoTest.L_Strancice_GeoTest"
FBX_INTERCHANGE = "Interchange.FeatureFlags.Import.FBX"
ASSETS = Path(os.environ.get(
    "STRANCICE_GENERATED_ASSETS",
    str(SCRIPT_DIRECTORY.parents[1] / "Assets/Generated"),
)).resolve()

PLASTER_TINTS = {
    "Plaster_Warm": (.92, .85, .72),
    "Plaster_Chalk": (1.0, .98, .93),
    "Plaster_Stone": (.78, .77, .74),
}
ROOF_SURFACES = {
    "Brick_Tile": ((.34, .12, .077), .81),
    "Concrete_Roof": ((.19, .20, .195), .84),
    "Metal_Roof": ((.22, .245, .25), .53),
}


def asset_task(name, record, source, destination):
    path = source / record["file"]
    if not path.is_file():
        raise FileNotFoundError(path)
    options = unreal.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type", False)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", False)
    # Legacy FBX retains the authored slot names while leaving the material assets to this script.
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    mesh_data = options.get_editor_property("static_mesh_import_data")
    for prop, value in {
        "combine_meshes": True, "auto_generate_collision": False,
        "convert_scene": True, "convert_scene_unit": True, "force_front_x_axis": False,
        "transform_vertex_to_absolute": True, "import_uniform_scale": 1.0,
        "normal_import_method": unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        "generate_lightmap_u_vs": True, "remove_degenerates": True, "build_nanite": False,
    }.items():
        mesh_data.set_editor_property(prop, value)
    task = unreal.AssetImportTask()
    for prop, value in {
        "automated": True, "filename": str(path), "destination_name": name,
        "destination_path": destination, "replace_existing": False,
        "save": False, "options": options, "factory": unreal.FbxFactory(),
    }.items():
        task.set_editor_property(prop, value)
    return task


def load_or_import_mesh(name, record, source, destination):
    mesh = load_asset(destination, name, unreal.StaticMesh)
    if mesh is None:
        task = asset_task(name, record, source, destination)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        meshes = task.get_objects()
        if len(meshes) != 1 or not isinstance(meshes[0], unreal.StaticMesh):
            raise RuntimeError(f"{name}: expected one static mesh, got {len(meshes)} imported objects")
        mesh = meshes[0]
        if mesh.get_path_name() != f"{destination}/{name}.{name}":
            raise RuntimeError(f"{name}: unexpected mesh path {mesh.get_path_name()}")
    return mesh


def as_list(vector):
    return [float(vector.x), float(vector.y), float(vector.z)]


def check_bounds(name, mesh, expected):
    box = mesh.get_bounding_box()
    coords = [as_list(box.min), as_list(box.max)]
    error = max(abs(actual - target) for found, wanted in zip(coords, expected)
                for actual, target in zip(found, wanted))
    if error > 3.0:
        raise RuntimeError(f"{name}: FBX scale/orientation mismatch {coords}; expected {expected}. "
                           "Check FBX importer axis and unit options before placing any actors.")
    unreal.log(f"{name}: maximum FBX bounds deviation {error:.3f} cm")


def ordered_slot_names(mesh):
    def read_slot(slot):
        imported = str(slot.get_editor_property("imported_material_slot_name"))
        return str(slot.get_editor_property("material_slot_name")) if imported == "None" else imported

    names = [read_slot(slot) for slot in mesh.get_editor_property("static_materials")]
    known = PLASTER_TINTS.keys() | ROOF_SURFACES.keys()
    if (len(set(names)) != len(names) or not set(names) <= known
            or not any(name in PLASTER_TINTS for name in names)
            or not any(name in ROOF_SURFACES for name in names)):
        raise RuntimeError(f"{mesh.get_name()}: unexpected imported wall and roof slots {names}")
    return names


def configure_mesh(mesh, slots, materials, collision):
    for index, slot in enumerate(slots):
        if mesh.get_material(index) != materials[slot]:
            mesh.set_material(index, materials[slot])
    if collision and not unreal.StranciceMeshImportLibrary.configure_static_collision(mesh, True):
        raise RuntimeError(f"{mesh.get_name()}: could not cook static per-triangle collision")
    save_asset(mesh)


def place_actors(meshes, tag, *, visible=True, collision=True):
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    expected = {f"{tag}_{name}": mesh for name, mesh in meshes.items()}
    prior = {}
    for actor in subsystem.get_all_level_actors():
        label = actor.get_actor_label()
        if label not in expected or not actor.actor_has_tag(tag):
            continue
        if label in prior or not isinstance(actor, unreal.StaticMeshActor):
            raise RuntimeError(f"Invalid or duplicate generated actor {label}")
        prior[label] = actor

    with unreal.ScopedEditorTransaction("Place Strancice geodata building shells"):
        for label, mesh in expected.items():
            actor = prior.get(label)
            if actor is None:
                actor = subsystem.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector())
                if actor is None:
                    raise RuntimeError(f"{label}: could not spawn the static mesh actor")
                actor.set_actor_label(label)
                actor.set_editor_property("tags", [tag])
            actor.modify()
            actor.set_actor_location_and_rotation(unreal.Vector(), unreal.Rotator(), False, True)
            actor.set_actor_scale3d(unreal.Vector(1, 1, 1))
            # Keep both shell layers loaded for unattended reruns.
            actor.set_editor_property("is_spatially_loaded", False)
            component = actor.static_mesh_component
            component.modify()
            if component.get_editor_property("static_mesh") == mesh:
                component.set_static_mesh(None)
            component.set_static_mesh(mesh)
            component.set_visibility(visible, True)
            component.set_collision_profile_name("BlockAll" if collision else "NoCollision")
            component.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if collision
                                            else unreal.CollisionEnabled.NO_COLLISION)
    return len(expected)


def run(*, save_level=True, level=None, visible=True, assets=None):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    level = level or LEVEL.rsplit(".", 1)[0]
    if world is None or world.get_path_name() != f"{level}.{level.rsplit('/', 1)[-1]}":
        raise RuntimeError(f"Open {level} before importing building shells")
    source = assets or ASSETS
    collision = assets is None
    tag = TAG if collision else "StranciceFilteredBackground"
    destination = DESTINATION if collision else "/Game/Strancice/Visual/Background"
    manifest = json.loads((source / "mesh_import.json").read_text(encoding="utf-8"))
    if not collision and sum(len(r["objects"]) for r in manifest.values()) != 164:
        raise RuntimeError("The collision-independent visual background must have 164 shells")
    for record in manifest.values():
        if not (source / record["file"]).is_file():
            raise FileNotFoundError(source / record["file"])

    mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    system = unreal.SystemLibrary
    previous_importer = system.get_console_variable_int_value(FBX_INTERCHANGE)
    system.execute_console_command(world, f"{FBX_INTERCHANGE} 0")
    meshes, slots_by_name = {}, {}
    try:
        if system.get_console_variable_int_value(FBX_INTERCHANGE) != 0:
            raise RuntimeError(f"Could not select the legacy FBX importer. Set {FBX_INTERCHANGE}=0 for this editor session")
        for name, record in manifest.items():
            mesh = load_or_import_mesh(name, record, source, destination)
            check_bounds(name, mesh, record["bounds_ue_cm"])
            if mesh_editor.get_num_uv_channels(mesh, 0) < 2:
                raise RuntimeError(f"{name}: expected metric UV0 and generated lightmap UV1")
            meshes[name] = mesh
            slots_by_name[name] = ordered_slot_names(mesh)
    finally:
        if previous_importer:
            system.execute_console_command(world, f"{FBX_INTERCHANGE} {previous_importer}")

    materials = {name: make_plaster_instance(f"MI_{name}", tint) for name, tint in PLASTER_TINTS.items()}
    materials.update({name: make_flat_material(f"M_{name}", *properties)
                      for name, properties in ROOF_SURFACES.items()})
    for name, mesh in meshes.items():
        configure_mesh(mesh, slots_by_name[name], materials, collision)

    count = place_actors(meshes, tag, visible=visible, collision=collision)
    if save_level and not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level():
        raise RuntimeError(f"Could not save {level}")
    unreal.log(f"Placed or updated {count} Strancice shell groups (rendering={visible}, collision={collision}).")
    return count


if __name__ == "__main__":
    run()
