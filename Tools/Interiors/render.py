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
    main(sys.argv[1:] or None)
