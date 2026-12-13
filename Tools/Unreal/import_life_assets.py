"""Install V0.6 art alongside the Complete World editor import."""

import json
from pathlib import Path
import re

import unreal

from editor_asset_import import fbx_options, import_asset
from import_visual import slot_name
from strancice_materials import save_asset
from visual_materials import Palette

SOURCE = Path(__file__).resolve().parents[2] / "Assets/StranciceLife"
DESTINATION = "/Game/Strancice/Life"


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

    unreal.log(f"V0.6 prepared {len(data['rooms'])} interior rooms and {len(data['square'])} square instances")
