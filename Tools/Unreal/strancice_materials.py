"""Create the editor's reproducible prototype surface materials from checked-in inputs."""

from pathlib import Path

import unreal


SOURCE = Path(__file__).resolve().parents[2] / "Assets/Materials"
DESTINATION = "/Game/Strancice/Geo/Materials"
SURFACES = {"Asphalt012", "Plaster001"}


def load_asset(directory, name, asset_type):
    path = f"{directory}/{name}.{name}"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        return None
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not isinstance(asset, asset_type):
        raise TypeError(f"{path} is occupied by a non-{asset_type.__name__} asset")
    return asset


def save_asset(asset):
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"Could not save {asset.get_path_name()}")


def create_asset(name, asset_type, factory, directory=DESTINATION):
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, directory, asset_type, factory)
    if not isinstance(asset, asset_type):
        raise RuntimeError(f"Could not create {directory}/{name}")
    return asset


def import_texture(filename, compression, srgb):
    directory = f"{DESTINATION}/Textures"
    texture = load_asset(directory, filename.stem, unreal.Texture2D)
    if texture is None:
        task = unreal.AssetImportTask()
        for prop, value in {
            "automated": True, "filename": str(filename),
            "destination_path": directory, "replace_existing": False, "save": False,
        }.items():
            task.set_editor_property(prop, value)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        imported = task.get_objects()
        if len(imported) != 1 or not isinstance(imported[0], unreal.Texture2D):
            raise RuntimeError(f"Could not import {filename}")
        texture = imported[0]
        if texture.get_path_name() != f"{directory}/{filename.stem}.{filename.stem}":
            raise RuntimeError(f"Unexpected texture path: {texture.get_path_name()}")

    settings = {
        "compression_settings": compression, "srgb": srgb,
        "address_x": unreal.TextureAddress.TA_WRAP, "address_y": unreal.TextureAddress.TA_WRAP,
        "virtual_texture_streaming": False,
    }
    for prop, value in settings.items():
        if texture.get_editor_property(prop) != value:
            texture.set_editor_property(prop, value)
    save_asset(texture)
    return texture


def make_surface_material(surface):
    """Use UV0 for a repeat per meter. Plaster exposes a linear Tint parameter."""
    if surface not in SURFACES:
        raise ValueError(f"Unknown Strancice texture set: {surface}")
    name = f"M_{surface}"
    existing = load_asset(DESTINATION, name, unreal.Material)
    if existing is not None:
        return existing

    channels = (
        ("Color", unreal.TextureCompressionSettings.TC_DEFAULT, True,
         unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "RGB", unreal.MaterialProperty.MP_BASE_COLOR),
        ("NormalDX", unreal.TextureCompressionSettings.TC_NORMALMAP, False,
         unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "RGB", unreal.MaterialProperty.MP_NORMAL),
        ("Roughness", unreal.TextureCompressionSettings.TC_MASKS, False,
         unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, "R", unreal.MaterialProperty.MP_ROUGHNESS),
    )
    files = [SOURCE / surface / f"{surface}_1K-JPG_{channel}.jpg" for channel, *_ in channels]
    for filename in files:
        if not filename.is_file():
            raise FileNotFoundError(filename)
    textures = [import_texture(filename, spec[1], spec[2]) for filename, spec in zip(files, channels)]

    material = create_asset(name, unreal.Material, unreal.MaterialFactoryNew())
    edits = unreal.MaterialEditingLibrary
    for index, (texture, (_, _, _, sampler_type, output, prop)) in enumerate(zip(textures, channels)):
        sample = edits.create_material_expression(material, unreal.MaterialExpressionTextureSample, -580, 280 * index)
        sample.set_editor_property("texture", texture)
        sample.set_editor_property("sampler_type", sampler_type)
        if index == 0 and surface == "Plaster001":
            tint = edits.create_material_expression(material, unreal.MaterialExpressionVectorParameter, -570, -170)
            tint.set_editor_property("parameter_name", "Tint")
            tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
            multiply = edits.create_material_expression(material, unreal.MaterialExpressionMultiply, -275, 0)
            if not (edits.connect_material_expressions(sample, output, multiply, "A")
                    and edits.connect_material_expressions(tint, "RGB", multiply, "B")):
                raise RuntimeError(f"Could not connect tint for {name}")
            sample, output = multiply, ""
        if not edits.connect_material_property(sample, output, prop):
            raise RuntimeError(f"Could not connect {prop} for {name}")
    edits.recompile_material(material)
    save_asset(material)
    return material


def make_flat_material(name, color, roughness, *, directory=DESTINATION, metallic=None):
    existing = load_asset(directory, name, unreal.Material)
    if existing is not None:
        return existing
    material = create_asset(name, unreal.Material, unreal.MaterialFactoryNew(), directory)
    edits = unreal.MaterialEditingLibrary
    base_color = edits.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -350, 0)
    base_color.set_editor_property("constant", unreal.LinearColor(*color, 1.0))
    scalar_roughness = edits.create_material_expression(material, unreal.MaterialExpressionConstant, -350, 180)
    scalar_roughness.set_editor_property("r", roughness)
    if not (edits.connect_material_property(base_color, "", unreal.MaterialProperty.MP_BASE_COLOR)
            and edits.connect_material_property(scalar_roughness, "", unreal.MaterialProperty.MP_ROUGHNESS)):
        raise RuntimeError(f"Could not configure {name}")
    if metallic is not None:
        scalar_metallic = edits.create_material_expression(material, unreal.MaterialExpressionConstant, -350, 360)
        scalar_metallic.set_editor_property("r", metallic)
        if not edits.connect_material_property(scalar_metallic, "", unreal.MaterialProperty.MP_METALLIC):
            raise RuntimeError(f"Could not configure metallic for {name}")
    edits.recompile_material(material)
    save_asset(material)
    return material


def make_plaster_instance(name, tint):
    existing = load_asset(DESTINATION, name, unreal.MaterialInstanceConstant)
    if existing is not None:
        return existing
    plaster = make_surface_material("Plaster001")
    instance = create_asset(name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edits = unreal.MaterialEditingLibrary
    edits.set_material_instance_parent(instance, plaster)
    if not edits.set_material_instance_vector_parameter_value(instance, "Tint", unreal.LinearColor(*tint, 1.0)):
        raise RuntimeError(f"Tint parameter missing in {plaster.get_path_name()}")
    edits.update_material_instance(instance)
    save_asset(instance)
    return instance
