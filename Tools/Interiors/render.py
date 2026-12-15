#!/usr/bin/env python3
"""Technické náhledy interiérů ze skutečné exportované geometrie (Cycles CPU, skrytý strop a jižní stěna)."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import bl  # noqa: E402
from rooms import ROOMS  # noqa: E402


def setup(samples=24, res=(960, 720)):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 88
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (.75, .8, .9, 1)
    bg.inputs["Strength"].default_value = .7
    scene.world = world


def camera(pos, target, lens=24):
    cam = bpy.data.cameras.new("c")
    cam.lens = lens
    obj = bpy.data.objects.new("c", cam)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = obj


def render(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# pohledy z výšky očí: místnost: {název: (pozice, cíl)}
EYE = {
    "grocery": {"vstup": ((1.0, .7, 1.65), (7.0, 6.5, 1.0)), "pokladna": ((11.2, 1.0, 1.65), (3.0, 6.0, 1.0))},
    "classroom": {"od_dveri": ((.5, .6, 1.65), (7.5, 5.2, 1.0)), "od_tabule": ((8.5, .8, 1.65), (2.0, 4.5, .9))},
    "waiting_room": {"od_vchodu": ((.9, .5, 1.65), (5.5, 5.5, 1.1)), "od_nastupiste": ((7.1, 5.5, 1.65), (2.0, 1.0, 1.0))},
    "student_home": {"obyvak": ((5.6, .5, 1.65), (1.2, 4.2, .9)), "pokoj": ((6.3, 4.8, 1.65), (9.4, 7.4, .7)),
                     "loznice": ((6.3, .7, 1.65), (9.6, 3.6, .7))},
    "adult_flat": {"obyvak": ((4.6, .5, 1.65), (1.0, 5.6, .9)), "loznice": ((5.3, 3.45, 1.65), (7.8, 6.2, .7))},
    "workplace": {"od_dveri": ((.6, .5, 1.65), (6.0, 4.6, .9))},
    "garage": {"od_vrat": ((8.6, .7, 1.7), (2.5, 6.0, 1.0)), "od_pracovniho_stolu": ((8.8, 7.0, 1.7), (1.5, 1.5, 1.0))},
}


def lamp(pos, energy, size, color, rotation=None):
    data = bpy.data.lights.new("a", "AREA")
    data.energy, data.size, data.color = energy, size, color
    obj = bpy.data.objects.new("a", data)
    obj.location = pos
    if rotation:
        obj.rotation_euler = rotation
    bpy.context.scene.collection.objects.link(obj)


def eye_level(only=None):
    for key, views in EYE.items():
        if only and key not in only:
            continue
        spec = ROOMS[key]
        bl.reset()
        bpy.ops.import_scene.gltf(filepath=str(bl.ASSETS / f"Interiors/{key}/{key}.glb"))
        meta = json.loads((bl.ASSETS / f"Interiors/{key}/{key}.json").read_text(encoding="utf-8"))
        setup(samples=64, res=(1280, 720))
        w, d = spec["w"], spec["d"]
        for light in meta["lights"]:
            lamp((light["pos"][0], light["pos"][1], light["pos"][2] - .09), 22, .9, (1, .92, .82))
        half = math.pi / 2
        for side, openings in spec["openings"].items():
            for offset, width, kind in openings:
                if kind in ("window", "shopwindow"):
                    pos, rot = {"S": ((offset, .04, 1.55), (half, 0, 0)), "N": ((offset, d - .04, 1.55), (-half, 0, 0)),
                                "W": ((.04, offset, 1.55), (0, -half, 0)), "E": ((w - .04, offset, 1.55), (0, half, 0))}[side]
                    lamp(pos, 28, width * .8, (.85, .91, 1), rot)
        for name, (position, target) in views.items():
            camera(position, target, 17)
            render(bl.ASSETS / f"Previews/eye/{key}_{name}.jpg")
            print("render", key, name)


def main(only=None):
    for key, spec in ROOMS.items():
        if only and key not in only:
            continue
        bl.reset()
        bpy.ops.import_scene.gltf(filepath=str(bl.ASSETS / f"Interiors/{key}/{key}.glb"))
        meta = json.loads((bl.ASSETS / f"Interiors/{key}/{key}.json").read_text(encoding="utf-8"))
        setup()
        for o in bpy.context.scene.objects:
            if o.name.startswith(("ceiling", "light_", "wall_S", "door_S", "window_S", "shopwindow_S", "gate_S")):
                o.hide_render = True
        for light in meta["lights"]:
            data = bpy.data.lights.new("a", "AREA")
            data.energy, data.size, data.color = 45, .9, (1, .93, .84)
            obj = bpy.data.objects.new("a", data)
            obj.location = (light["pos"][0], light["pos"][1], light["pos"][2] - .1)
            bpy.context.scene.collection.objects.link(obj)
        w, d = spec["w"], spec["d"]
        span = max(w, d)
        camera((w * .5 - span * .12, -span * .35, span * 1.3), (w * .5, d * .48, .2), 38)
        render(bl.ASSETS / f"Previews/{key}.jpg")
        print("render", key)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--eye"]:
        eye_level(args[1:] or None)
    else:
        main(args or None)
