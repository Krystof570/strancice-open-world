"""Import the authored Strančice prototype vehicle in an Unreal 5.7 editor."""

import json
import sys
from pathlib import Path

import unreal

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from strancice_materials import load_asset, make_flat_material, save_asset


DESTINATION = "/Game/Strancice/Vehicles"
MESH_NAME = "SK_StrancicePrototype"
LOOP_NAME = "SW_StrancicePrototypeEngine"


def asset_task(filename, name, options=None):
    task = unreal.AssetImportTask()
    for property_name, value in {
        "filename": str(filename),
        "destination_name": name,
        "destination_path": DESTINATION,
        "automated": True,
        "replace_existing": False,
        "save": False,
    }.items():
        task.set_editor_property(property_name, value)
    if options:
        task.set_editor_property("factory", unreal.FbxFactory())
        task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    path = f"{DESTINATION}/{name}.{name}"
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not asset or asset.get_path_name() != path:
        raise RuntimeError(f"Prototype asset import failed: {filename}")
    return asset


def skeletal_mesh_options():
    options = unreal.FbxImportUI()
    for name, value in {
        "automated_import_should_detect_type": False,
        "mesh_type_to_import": unreal.FBXImportType.FBXIT_SKELETAL_MESH,
        "import_mesh": True,
        "import_as_skeletal": True,
        "import_animations": False,
        "import_materials": False,
        "import_textures": False,
        "create_physics_asset": True,
    }.items():
        options.set_editor_property(name, value)

    mesh = options.get_editor_property("skeletal_mesh_import_data")
    for name, value in {
        "convert_scene": True,
        "convert_scene_unit": True,
        "force_front_x_axis": False,
        "normal_import_method": unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        "import_morph_targets": False,
    }.items():
        mesh.set_editor_property(name, value)
    return options


def assign_materials(mesh, palette):
    slots = list(mesh.get_editor_property("materials"))
    imported_names = {str(slot.get_editor_property("material_slot_name")) for slot in slots}
    if imported_names != palette.keys():
        raise RuntimeError(f"Unexpected prototype FBX slots {sorted(imported_names)}. Expected {sorted(palette)}.")
    material_changed = False
    for slot in slots:
        name = str(slot.get_editor_property("material_slot_name"))
        color, metallic, roughness = palette[name]
        material = make_flat_material(f"M_Prototype_{name}", color, roughness,
                                      directory=f"{DESTINATION}/Materials", metallic=metallic)
        if slot.get_editor_property("material_interface") != material:
            slot.set_editor_property("material_interface", material)
            material_changed = True
    if material_changed:
        mesh.set_editor_property("materials", slots)


def import_vehicle(generated_dir=None):
    """Create missing assets. Native AStranciceVehiclePawn validates axes and the chassis body."""
    output = Path(generated_dir or (Path(unreal.Paths.project_saved_dir()) / "Strancice")).resolve()
    palette_path = output / "prototype_vehicle_palette.json"
    fbx_path, wav_path = output / f"{MESH_NAME}.fbx", output / f"{LOOP_NAME}.wav"
    for filename in (palette_path, fbx_path, wav_path):
        if not filename.is_file():
            raise FileNotFoundError(f"{filename}. Run export_prototype_vehicle.py in Blender first.")
    palette = json.loads(palette_path.read_text(encoding="utf-8"))

    mesh = load_asset(DESTINATION, MESH_NAME, unreal.SkeletalMesh)
    if not mesh:
        mesh = asset_task(fbx_path, MESH_NAME, skeletal_mesh_options())
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"{DESTINATION}/{MESH_NAME} is not a SkeletalMesh")
    physics = mesh.get_editor_property("physics_asset")
    skeleton = mesh.get_editor_property("skeleton")
    if not physics or not skeleton:
        raise RuntimeError(f"{DESTINATION}/{MESH_NAME} has no generated skeleton or physics asset")
    assign_materials(mesh, palette)

    loop = load_asset(DESTINATION, LOOP_NAME, unreal.SoundWave)
    if not loop:
        loop = asset_task(wav_path, LOOP_NAME)
    if not isinstance(loop, unreal.SoundWave):
        raise RuntimeError(f"{DESTINATION}/{LOOP_NAME} is not a SoundWave")
    if not loop.get_editor_property("looping"):
        loop.set_editor_property("looping", True)

    for asset in (physics, skeleton, mesh, loop):
        save_asset(asset)
    unreal.log(f"Imported prototype mesh, skeleton, physics asset and engine loop in {DESTINATION}")
    return mesh, loop


if __name__ == "__main__":
    import_vehicle()
