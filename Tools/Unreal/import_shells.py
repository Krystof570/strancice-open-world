"""Import the Strančice shells into the generated center levels."""

import json
import os
import sys
from pathlib import Path

import unreal

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from editor_asset_import import fbx_options, import_asset
from strancice_materials import make_flat_material, make_plaster_instance, save_asset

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


def shell_options():
    options = fbx_options(import_normals=True)
    mesh_data = options.get_editor_property("static_mesh_import_data")
    mesh_data.set_editor_property("import_uniform_scale", 1.0)
    mesh_data.set_editor_property("generate_lightmap_u_vs", True)
    mesh_data.set_editor_property("remove_degenerates", True)
    return options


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
        if not actor.actor_has_tag(tag):
            continue
        if label in prior or not isinstance(actor, unreal.StaticMeshActor):
            raise RuntimeError(f"Invalid or duplicate generated actor {label}")
        prior[label] = actor

    with unreal.ScopedEditorTransaction("Place Strancice geodata building shells"):
        for label, mesh in expected.items():
            actor = prior.pop(label, None)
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
        if not collision:
            for label, actor in prior.items():
                if not subsystem.destroy_actor(actor):
                    raise RuntimeError(f"Could not remove obsolete background group {label}")
    return len(expected)


def run(*, save_level=True, level=None, visible=True, assets=None, expected_objects=None):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    level = level or LEVEL.rsplit(".", 1)[0]
    if world is None or world.get_path_name() != f"{level}.{level.rsplit('/', 1)[-1]}":
        raise RuntimeError(f"Open {level} before importing building shells")
    source = assets or ASSETS
    collision = assets is None
    tag = TAG if collision else "StranciceFilteredBackground"
    destination = DESTINATION if collision else "/Game/Strancice/Visual/Background"
    manifest = json.loads((source / "mesh_import.json").read_text(encoding="utf-8"))
    if expected_objects is not None:
        objects = [name for record in manifest.values() for name in record["objects"]]
        if len(objects) != len(expected_objects) or set(objects) != expected_objects:
            raise RuntimeError("Background FBX exports do not match the staged shell IDs")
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
            mesh = import_asset(source / record["file"], destination, name, unreal.StaticMesh, shell_options())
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
