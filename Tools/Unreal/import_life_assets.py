"""Install V0.6 art alongside the Complete World editor import."""

import json
from pathlib import Path
import re

import unreal

from editor_asset_import import fbx_options, import_asset
from import_visual import slot_name
from strancice_materials import create_asset, load_asset, save_asset
from visual_materials import GRAPH, PROP, Palette, connect, finish, node

SOURCE = Path(__file__).resolve().parents[2] / "Assets/StranciceLife"
DESTINATION = "/Game/Strancice/Life"


def life_glass():
    folder = f"{DESTINATION}/Materials"
    source = SOURCE / "Damage/glass_cracks.png"
    mask = import_asset(source, f"{folder}/Textures", source.stem, unreal.Texture2D)
    mask.set_editor_property("srgb", False)
    mask.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    save_asset(mask)
    material = load_asset(folder, "M_LifeDriverGlass", unreal.Material)
    if material is not None:
        return material
    material = create_asset("M_LifeDriverGlass", unreal.Material, unreal.MaterialFactoryNew(), folder)
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("two_sided", True)
    tint = node(material, unreal.MaterialExpressionConstant3Vector, (-450, -100),
                constant=unreal.LinearColor(.42, .61, .65, 1))
    sample = node(material, unreal.MaterialExpressionTextureSample, (-690, 130), texture=mask,
                  sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    amount = node(material, unreal.MaterialExpressionScalarParameter, (-690, 430),
                  parameter_name="LifeCrackAmount", default_value=0.)
    crack = node(material, unreal.MaterialExpressionMultiply, (-350, 240))
    opacity = node(material, unreal.MaterialExpressionAdd, (-130, 170), const_b=.15)
    connect(sample, crack, "A", "R")
    connect(amount, crack, "B")
    connect(crack, opacity, "A")
    finish(tint, PROP.MP_BASE_COLOR)
    finish(opacity, PROP.MP_OPACITY)
    GRAPH.recompile_material(material)
    save_asset(material)
    return material


def life_smoke():
    folder = f"{DESTINATION}/Materials"
    material = load_asset(folder, "M_LifeSmoke", unreal.Material)
    if material is not None:
        return material
    material = create_asset("M_LifeSmoke", unreal.Material, unreal.MaterialFactoryNew(), folder)
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    tint = node(material, unreal.MaterialExpressionConstant3Vector, (-390, -80),
                constant=unreal.LinearColor(.13, .14, .15, 1))
    edge = node(material, unreal.MaterialExpressionFresnel, (-740, 180))
    soft = node(material, unreal.MaterialExpressionOneMinus, (-520, 200))
    density = node(material, unreal.MaterialExpressionMultiply, (-250, 220), const_b=.15)
    connect(edge, soft, "")
    connect(soft, density, "A")
    finish(tint, PROP.MP_EMISSIVE_COLOR)
    finish(density, PROP.MP_OPACITY)
    GRAPH.recompile_material(material)
    save_asset(material)
    return material


def hex_color(values):
    def srgb(value):
        return 12.92 * value if value <= .0031308 else 1.055 * value ** (1 / 2.4) - .055

    return "#" + "".join(f"{round(255 * min(1, max(0, srgb(value)))):02x}" for value in values[:3])


def import_life(staged, actors, visual):
    data = json.loads((staged / "assets.json").read_text(encoding="utf-8"))
    swatches = {name: (hex_color(row["color"]), row["roughness"], row["metallic"])
                for name, row in data["palette"].items()}
    textures = {name: {"files": row["textures"]} for name, row in data["palette"].items()
                if {"Color", "Roughness"} <= row["textures"].keys()}
    palette = Palette(SOURCE / "Textures", textures, swatches, root=f"{DESTINATION}/Materials",
                      mapped={name: name for name in textures})

    def mesh(filename, category, collision=False):
        path = staged / filename
        asset = import_asset(path, f"{DESTINATION}/{category}", path.stem, unreal.StaticMesh,
                             fbx_options(import_normals=True))
        for index, slot in enumerate(asset.get_editor_property("static_materials")):
            name = re.sub(r"[._]\d{3}$", "", slot_name(slot))
            if name not in swatches:
                raise RuntimeError(f"No material for {filename} slot {name}")
            material = palette.material(name)
            if data["palette"][name]["translucent"]:
                material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
                if not unreal.EditorAssetLibrary.get_metadata_tag(material, "LifeOpacity"):
                    alpha = data["palette"][name]["color"][3]
                    finish(node(material, unreal.MaterialExpressionConstant, (-200, 720), r=alpha), PROP.MP_OPACITY)
                    GRAPH.recompile_material(material)
                    unreal.EditorAssetLibrary.set_metadata_tag(material, "LifeOpacity", "1")
                save_asset(material)
            asset.set_material(index, material)
        if collision and not unreal.StranciceMeshImportLibrary.configure_static_collision(asset, True):
            raise RuntimeError(f"Unable to create collision for {filename}")
        save_asset(asset)
        return asset

    for name, room in data["rooms"].items():
        mesh(room["shell"], f"Rooms/{name}", collision=True)
        mesh(room["decor"], f"Rooms/{name}")
        for door in room["doors"]:
            mesh(door["file"], f"Rooms/{name}", collision=True)

    for filename in data["modules"]["Modules"].values():
        mesh(filename, "Modules")

    prototypes = {name: mesh(filename, "Square") for name, filename in data["modules"]["Namesti"].items()}
    for row in data["square"]:
        visual.place_mesh(actors, f"V06_{row['id']}", prototypes[row["module"]], row["ue_cm"],
                          yaw=-row["blender_yaw_deg"], tags=("V06_Square",))
        if row["module"] == "street_lamp":
            x, y, z = row["ue_cm"]
            lamp = actors.upsert(f"V06_Light_{row['id']}", unreal.PointLight, (x, y, z + 399))
            lamp.set_editor_property("tags", ["StranciceGeneratedPlayable", "LifeStreetLight"])
            light = lamp.get_editor_property("light_component")
            light.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            light.set_editor_property("intensity", 0.0)
            light.set_editor_property("cast_shadows", False)
            light.set_editor_property("attenuation_radius", 820.0)

    unreal.log(f"V0.6 prepared {len(data['rooms'])} interior rooms and {len(data['square'])} square instances")
