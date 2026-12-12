"""Create UE material graphs matching the visual asset palette and its texture contract."""

import hashlib
from pathlib import Path

import unreal

from editor_asset_import import import_asset
from strancice_materials import load_asset, save_asset

ROOT = "/Game/Strancice/Visual/Materials"
REVISION = "StranciceMaterialRevision"
MAPPED = {
    "LimeWhite": "Plaster", "StationWhite": "Plaster", "SokolGrey": "Plaster",
    "Ochre": "Plaster", "BlueGrey": "Plaster", "RoofRed": "RoofTile",
    "Concrete": "Paving", "StreetPaving": "Paving", "PaintBlue": "VehiclePaint",
}
PROP = unreal.MaterialProperty
GRAPH = unreal.MaterialEditingLibrary


def linear(hex_color):
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return unreal.LinearColor(*(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb), 1)


def node(material, cls, position=(0, 0), **props):
    expr = GRAPH.create_material_expression(material, cls, *position)
    if expr is None:
        raise RuntimeError(f"Unable to create {cls} for {material.get_name()}")
    for key, value in props.items():
        expr.set_editor_property(key, value)
    return expr


def connect(source, target, input_name, output_name=""):
    if not GRAPH.connect_material_expressions(source, output_name, target, input_name):
        raise RuntimeError(f"{source.get_name()} does not connect to {target.get_name()}.{input_name}")


def finish(source, pin, output=""):
    if not GRAPH.connect_material_property(source, output, pin):
        raise RuntimeError(f"{source.get_name()} does not connect to {pin}")


class Palette:
    def __init__(self, source, textures, swatches, *, root=ROOT, mapped=MAPPED):
        self.source = source
        self.textures = textures
        self.swatches = swatches
        self.root = root
        self.mapping = mapped
        self.materials = {}
        self.imported_textures = {}
        self.texture_hashes = {}
        self.revision = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    def sample(self, material, filename, mode, xy, uv=None):
        compression, sampler, srgb = {
            "Color": (unreal.TextureCompressionSettings.TC_DEFAULT, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, True),
            "Leaf": (unreal.TextureCompressionSettings.TC_DEFAULT, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, True),
            "NormalGL": (unreal.TextureCompressionSettings.TC_NORMALMAP, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, False),
            "Roughness": (unreal.TextureCompressionSettings.TC_MASKS, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, False),
        }[mode]
        key = filename, mode
        texture = self.imported_textures.get(key)
        if texture is None:
            path = self.source / filename
            texture = import_asset(path, f"{self.root}/Textures", path.stem, unreal.Texture2D)
            for name, value in {"srgb": srgb, "compression_settings": compression,
                                "flip_green_channel": mode == "NormalGL", "virtual_texture_streaming": False}.items():
                if texture.get_editor_property(name) != value:
                    texture.set_editor_property(name, value)
            save_asset(texture)
            self.imported_textures[key] = texture
        sample = node(material, unreal.MaterialExpressionTextureSample, xy, texture=texture, sampler_type=sampler)
        if uv is not None:
            connect(uv, sample, "UVs")
        return sample

    def foliage(self, material):
        material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        material.set_editor_property("two_sided", True)
        material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        material.set_editor_property("opacity_mask_clip_value", .40)
        atlas = self.sample(material, self.textures["Leaves"]["asset"], "Leaf", (-780, -300))
        finish(atlas, PROP.MP_BASE_COLOR, "RGB")
        finish(atlas, PROP.MP_SUBSURFACE_COLOR, "RGB")
        finish(atlas, PROP.MP_OPACITY_MASK, "A")

        # Spatially varying phase and a low amplitude keep nearby leaves from moving in lockstep.
        world = node(material, unreal.MaterialExpressionWorldPosition, (-1200, 150))
        phase_vector = node(material, unreal.MaterialExpressionConstant3Vector, (-1200, 350),
                            constant=unreal.LinearColor(.003, .0017, 0, 1))
        phase = node(material, unreal.MaterialExpressionDotProduct, (-980, 150))
        connect(world, phase, "A")
        connect(phase_vector, phase, "B")
        age = node(material, unreal.MaterialExpressionTime, (-980, 350))
        offset = node(material, unreal.MaterialExpressionAdd, (-760, 150))
        connect(phase, offset, "A")
        connect(age, offset, "B")
        sway = node(material, unreal.MaterialExpressionSine, (-540, 150), period=4.8)
        connect(offset, sway, "")
        direction = node(material, unreal.MaterialExpressionConstant3Vector, (-540, 340),
                         constant=unreal.LinearColor(2.4, -1.35, .45, 1))
        offset = node(material, unreal.MaterialExpressionMultiply, (-280, 150))
        connect(sway, offset, "A")
        connect(direction, offset, "B")
        finish(offset, PROP.MP_WORLD_POSITION_OFFSET)

    def mapped(self, material, slot, tint):
        group = self.mapping[slot]
        filenames = self.textures[group]["files"]
        uv = None
        if slot in {"StreetPaving", "DepotAsphalt"}:
            world = node(material, unreal.MaterialExpressionWorldPosition, (-1160, 150))
            xy = node(material, unreal.MaterialExpressionComponentMask, (-970, 150), r=True, g=True)
            uv = node(material, unreal.MaterialExpressionDivide, (-800, 150),
                      const_b=205 if slot == "StreetPaving" else 300)
            connect(world, xy, "")
            connect(xy, uv, "A")
        color = self.sample(material, filenames["Color"], "Color", (-610, 30), uv)
        rough = self.sample(material, filenames["Roughness"], "Roughness", (-610, 330), uv)
        finish(rough, PROP.MP_ROUGHNESS, "R")
        if "NormalGL" in filenames:
            normal = self.sample(material, filenames["NormalGL"], "NormalGL", (-610, 570), uv)
            finish(normal, PROP.MP_NORMAL, "RGB")
        if slot in {"PaintBlue", "StreetPaving", "DepotAsphalt"}:
            finish(color, PROP.MP_BASE_COLOR, "RGB")
            return
        multiply = node(material, unreal.MaterialExpressionMultiply, (-390, 30))
        connect(tint, multiply, "A")
        connect(color, multiply, "B", "RGB")
        blend = node(material, unreal.MaterialExpressionLinearInterpolate, (-170, 30), const_alpha=.58)
        connect(tint, blend, "A")
        connect(multiply, blend, "B")
        finish(blend, PROP.MP_BASE_COLOR)

    def material(self, slot):
        if slot in self.materials:
            return self.materials[slot]
        color, roughness, metallic = self.swatches["Concrete" if slot == "StreetPaving" else slot]
        group = self.mapping.get(slot, "Leaves" if slot == "Leaves" else "")
        group_info = self.textures.get(group, {})
        filenames = list(group_info.get("files", {}).values())
        if group == "Leaves":
            filenames = [group_info["asset"]]
        for filename in filenames:
            if filename not in self.texture_hashes:
                self.texture_hashes[filename] = hashlib.sha256((self.source / filename).read_bytes()).hexdigest()
        revision = hashlib.sha256(repr((self.revision, color, roughness, metallic, group_info,
                                        [self.texture_hashes[f] for f in filenames])).encode()).hexdigest()
        name = f"M_Visual_{slot}"
        mat = load_asset(self.root, name, unreal.Material)
        if mat is None:
            mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, self.root, unreal.Material, unreal.MaterialFactoryNew())
        if mat is None:
            raise RuntimeError(f"Could not create visual material {name}")
        if unreal.EditorAssetLibrary.get_metadata_tag(mat, REVISION) != revision:
            GRAPH.delete_all_material_expressions(mat)
            if slot == "Leaves":
                self.foliage(mat)
            elif slot == "TerrainLandcover":
                finish(node(mat, unreal.MaterialExpressionVertexColor, (-400, 0)), PROP.MP_BASE_COLOR, "RGB")
                finish(node(mat, unreal.MaterialExpressionConstant, (-400, 120), r=.89), PROP.MP_ROUGHNESS)
            else:
                tint = node(mat, unreal.MaterialExpressionConstant3Vector, (-610, -170), constant=linear(color))
                if group:
                    self.mapped(mat, slot, tint)
                else:
                    finish(tint, PROP.MP_BASE_COLOR)
                    finish(node(mat, unreal.MaterialExpressionConstant, (-410, 110), r=roughness), PROP.MP_ROUGHNESS)
            if slot in {"DriverGlass", "LeafDeep", "LeafLime", "LeafGold", "NeedleGreen", "GrassDark", "GrassVerge"}:
                mat.set_editor_property("two_sided", True)
            if slot == "DriverGlass":
                mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
                finish(node(mat, unreal.MaterialExpressionConstant, (-200, 720), r=.20), PROP.MP_OPACITY)
            if slot == "Leaves":
                finish(node(mat, unreal.MaterialExpressionConstant, (-200, 400), r=roughness), PROP.MP_ROUGHNESS)
            finish(node(mat, unreal.MaterialExpressionConstant, (-200, 590), r=metallic), PROP.MP_METALLIC)
            GRAPH.recompile_material(mat)
            unreal.EditorAssetLibrary.set_metadata_tag(mat, REVISION, revision)
            save_asset(mat)
        self.materials[slot] = mat
        return mat
