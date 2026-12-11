"""Build the detail Landscape material from the prepared ortho and a repeatable detail tile."""

import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import struct
import zlib


MATERIAL_FOLDER = "/Game/Strancice/Geo/Materials"
MAP_NAME = "L_Strancice_GeoTest"
ORTHO_NAME = "T_StranciceOrtho"
DETAIL_NAME = "T_StranciceGroundDetail"
NORMAL_NAME = "T_StranciceGroundDetailNormal"
MATERIAL_NAME = "M_StranciceGround"
MANIFEST = Path(__file__).resolve().parents[2] / "Geo/Processed/geodata_manifest.json"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
DETAIL_TILE_CM = 200.0
SOURCE_HASH = "StranciceSourceHash"


def detail_bounds():
    detail = json.loads(MANIFEST.read_text(encoding="utf-8"))["detail"]
    northwest = tuple(detail["northwest_vertex_cm"][:2])
    span = (detail["samples"] - 1) * detail["xy_scale_cm"]
    return northwest, span


def periodic_noise(grid, x, y):
    size = len(grid)
    column, row = math.floor(x * size), math.floor(y * size)
    dx, dy = x * size - column, y * size - row
    u, v = dx * dx * (3 - 2 * dx), dy * dy * (3 - 2 * dy)
    left, right = column % size, (column + 1) % size
    top, bottom = row % size, (row + 1) % size
    north = grid[top][left] + u * (grid[top][right] - grid[top][left])
    south = grid[bottom][left] + u * (grid[bottom][right] - grid[bottom][left])
    return north + v * (south - north)


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def write_rgb_png(path, size, pixel):
    data = bytearray()
    for row in range(size):
        data.append(0)  # PNG filter: none
        for column in range(size):
            data.extend(pixel(row, column))
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    path.write_bytes(PNG_SIGNATURE + png_chunk(b"IHDR", header)
                     + png_chunk(b"IDAT", zlib.compress(data)) + png_chunk(b"IEND", b""))


def write_detail_tiles(detail_path, normal_path):
    """Generate matching color breakup and DirectX normals from a periodic, shallow height field."""
    rng = random.Random(570)
    layers = [([[rng.random() for _ in range(size)] for _ in range(size)], weight)
              for size, weight in ((8, 0.41), (23, 0.34), (61, 0.25))]
    size = 256
    samples = [[sum(weight * periodic_noise(grid, column / size, row / size)
                    for grid, weight in layers)
                for column in range(size)] for row in range(size)]

    def grayscale(row, column):
        channel = round(255 * samples[row][column])
        return channel, channel, channel

    # 6 mm of nominal relief over a 2 m tile, differentiated in world centimeters.
    relief_over_two_texels = 0.6 / (2 * DETAIL_TILE_CM / size)

    def normal(row, column):
        dx = (samples[row][column - 1] - samples[row][(column + 1) % size]) * relief_over_two_texels
        dy = (samples[row - 1][column] - samples[(row + 1) % size][column]) * relief_over_two_texels
        length = math.sqrt(dx * dx + dy * dy + 1)
        return tuple(round(127.5 * (1 + axis / length)) for axis in (dx, dy, 1))

    write_rgb_png(detail_path, size, grayscale)
    write_rgb_png(normal_path, size, normal)


def check_ortho(path):
    with path.open("rb") as source:
        header = source.read(29)
    if len(header) != 29 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError(f"Expected a PNG orthophoto: {path}")
    if struct.unpack(">IIBB", header[16:26]) != (2048, 2048, 8, 2):
        raise ValueError(f"Expected 2048 × 2048 RGB8 without crop or flip: {path}")


def set_properties(obj, **properties):
    for name, value in properties.items():
        obj.set_editor_property(name, value)


def import_texture(unreal, path, *, tiled, compression):
    from strancice_materials import load_asset, save_asset

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    destination = f"{MATERIAL_FOLDER}/{path.stem}"
    texture = load_asset(MATERIAL_FOLDER, path.stem, unreal.Texture2D)
    settings = unreal.EditorAssetLibrary
    if texture is not None and settings.get_metadata_tag(texture, SOURCE_HASH) == digest:
        return texture
    task = unreal.AssetImportTask()
    set_properties(task, automated=True, destination_path=MATERIAL_FOLDER,
                   filename=str(path), replace_existing=texture is not None, replace_existing_settings=False,
                   save=False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    textures = [asset for asset in task.get_objects() if isinstance(asset, unreal.Texture2D)]
    if len(textures) != 1 or textures[0].get_path_name() != f"{destination}.{path.stem}":
        raise RuntimeError(f"Texture import did not produce {destination}")
    texture = textures[0]
    address = unreal.TextureAddress.TA_WRAP if tiled else unreal.TextureAddress.TA_CLAMP
    set_properties(texture, address_x=address, address_y=address,
                   compression_settings=compression, srgb=not tiled, virtual_texture_streaming=False)
    settings.set_metadata_tag(texture, SOURCE_HASH, digest)
    save_asset(texture)
    return texture


def make_material(unreal, ortho_texture, detail_texture, normal_texture):
    from strancice_materials import create_asset, load_asset, save_asset

    (west, north), span = detail_bounds()
    digest = hashlib.sha256(Path(__file__).read_bytes() + struct.pack("<ddd", west, north, span)).hexdigest()
    settings = unreal.EditorAssetLibrary
    material = load_asset(MATERIAL_FOLDER, MATERIAL_NAME, unreal.Material)
    if material is not None and settings.get_metadata_tag(material, SOURCE_HASH) == digest:
        return material
    if material is None:
        material = create_asset(MATERIAL_NAME, unreal.Material, unreal.MaterialFactoryNew())

    editor = unreal.MaterialEditingLibrary
    editor.delete_all_material_expressions(material)

    def expression(node_class, x, y, **properties):
        node = editor.create_material_expression(material, node_class, x, y)
        if node is None:
            raise RuntimeError(f"Could not create {node_class}")
        set_properties(node, **properties)
        return node

    def connect(source, target, input_name, output_name=""):
        if not editor.connect_material_expressions(source, output_name, target, input_name):
            raise RuntimeError(f"Could not connect {source.get_name()} to {target.get_name()}.{input_name}")

    def finish(source, property_name):
        if not editor.connect_material_property(source, "", property_name):
            raise RuntimeError(f"Could not connect {source.get_name()} to {property_name}")

    # Image edges correspond to the world bounds. PNG row 0 is north. +X is east and
    # +Y is south, so Unreal texture U/V increase in the same directions as X/Y.
    world = expression(unreal.MaterialExpressionWorldPosition, -1400, 20)
    xy = expression(unreal.MaterialExpressionComponentMask, -1200, 20, r=True, g=True)
    origin = expression(unreal.MaterialExpressionConstant2Vector, -1200, 170, r=west, g=north)
    delta = expression(unreal.MaterialExpressionSubtract, -1000, 20)
    ortho_uv = expression(unreal.MaterialExpressionDivide, -820, 20, const_b=span)
    detail_uv = expression(unreal.MaterialExpressionDivide, -820, 330, const_b=DETAIL_TILE_CM)
    ortho = expression(unreal.MaterialExpressionTextureSample, -630, 20, texture=ortho_texture,
                       sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    detail = expression(unreal.MaterialExpressionTextureSample, -630, 330, texture=detail_texture,
                        sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    normal = expression(unreal.MaterialExpressionTextureSample, -630, 670, texture=normal_texture,
                        sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    connect(world, xy, "")
    connect(xy, delta, "A")
    connect(origin, delta, "B")
    connect(delta, ortho_uv, "A")
    connect(delta, detail_uv, "A")
    connect(ortho_uv, ortho, "UVs")
    connect(detail_uv, detail, "UVs")
    connect(detail_uv, normal, "UVs")

    gain = expression(unreal.MaterialExpressionMultiply, -400, 270, const_b=0.16)
    bias = expression(unreal.MaterialExpressionAdd, -230, 235, const_b=0.92)
    base_color = expression(unreal.MaterialExpressionMultiply, -60, 20)
    connect(detail, gain, "A", "R")
    connect(gain, bias, "A")
    connect(ortho, base_color, "A")
    connect(bias, base_color, "B")
    finish(base_color, unreal.MaterialProperty.MP_BASE_COLOR)

    variation = expression(unreal.MaterialExpressionMultiply, -400, 465, const_b=0.15)
    roughness = expression(unreal.MaterialExpressionAdd, -230, 450, const_b=0.80)
    connect(detail, variation, "A", "R")
    connect(variation, roughness, "A")
    finish(roughness, unreal.MaterialProperty.MP_ROUGHNESS)
    finish(normal, unreal.MaterialProperty.MP_NORMAL)

    editor.recompile_material(material)
    settings.set_metadata_tag(material, SOURCE_HASH, digest)
    save_asset(material)
    return material


def run(generated_geo_dir, *, map_name=MAP_NAME):
    import unreal

    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != map_name:
        raise RuntimeError(f"Open {map_name} before applying the detail ground material")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    landscapes = [actor for actor in actors if isinstance(actor, unreal.LandscapeProxy)]
    if len([actor for actor in landscapes if isinstance(actor, unreal.Landscape)]) != 1:
        raise RuntimeError(f"Expected one loaded Landscape in {map_name}")

    directory = Path(generated_geo_dir).resolve()
    ortho = directory / "Ortho.png"
    check_ortho(ortho)
    named_ortho = directory / f"{ORTHO_NAME}.png"
    shutil.copyfile(ortho, named_ortho)
    detail = directory / f"{DETAIL_NAME}.png"
    normal = directory / f"{NORMAL_NAME}.png"
    write_detail_tiles(detail, normal)
    compression = unreal.TextureCompressionSettings
    ortho_texture = import_texture(unreal, named_ortho, tiled=False, compression=compression.TC_DEFAULT)
    detail_texture = import_texture(unreal, detail, tiled=True, compression=compression.TC_MASKS)
    normal_texture = import_texture(unreal, normal, tiled=True, compression=compression.TC_NORMALMAP)
    material = make_material(unreal, ortho_texture, detail_texture, normal_texture)
    for landscape in landscapes:
        if landscape.get_editor_property("landscape_material") != material:
            landscape.set_editor_property("landscape_material", material)
    unreal.log(f"Applied {MATERIAL_NAME} to {len(landscapes)} Landscape actor(s) in {map_name}")
