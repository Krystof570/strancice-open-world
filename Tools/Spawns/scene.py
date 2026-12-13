"""Otevře verzovanou scénu CompleteWorld (složí ji z dílů) a napojí textury z repozitáře."""
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def open_world(cache=None):
    cache = Path(cache or Path(tempfile.gettempdir()) / "strancice_world.blend")
    if not cache.exists():
        subprocess.run([sys.executable, str(ROOT / "Tools/Blender/CompleteWorld/package_scene.py"),
                        "--file", str(cache)], check=True)
    bpy.ops.wm.open_mainfile(filepath=str(cache))
    missing = 0
    for image in bpy.data.images:
        path = image.filepath.replace("\\", "/")
        if "Assets/" in path:
            image.filepath = str(ROOT / path[path.index("Assets/"):])
            missing += not Path(image.filepath).exists()
            image.reload()
    bpy.context.view_layer.update()
    return missing


def cast(origin, direction, distance=500.0):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hit, location, normal, _, obj, _ = bpy.context.scene.ray_cast(depsgraph, Vector(origin),
                                                                  Vector(direction).normalized(), distance=distance)
    return (location, obj) if hit else (None, None)


def add_camera(pos, target, lens=28):
    cam = bpy.data.cameras.new("preview")
    cam.lens, cam.clip_end = lens, 5000
    obj = bpy.data.objects.new("preview", cam)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = obj
    return obj


def render(path, res=(960, 540), samples=16):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 85
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
