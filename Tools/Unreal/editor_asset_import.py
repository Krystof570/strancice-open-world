"""Shared deterministic asset tasks for the two detail maps."""
import hashlib

import unreal

from strancice_materials import load_asset

META = "StranciceSourceHash"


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


def fbx_options(*, nanite=False, import_normals=False):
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
        "generate_lightmap_u_vs": False, "build_nanite": nanite,
    }.items():
        data.set_editor_property(key, value)
    if import_normals:
        data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    return options
