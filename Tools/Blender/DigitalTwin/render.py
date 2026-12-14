"""Matched V0.7/V0.7.5 Cycles renders. Use the same Blender version and asset tree for both."""
import argparse
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Geo/DigitalTwin/Previews"
sys.path.insert(0, str(ROOT / "Tools/Blender/RealisticWorld"))
from render_world import new_camera

# Local east, south and height in metres. Cameras are independent of modified banks.
SHOTS = {
    "Pivovarska": ((828, 1163, -1.05), (813, 1127, -2.0), 19),
    "Revolucni": ((826, 999.4, -5.3), (793, 983, -3.1), 27),
    "Skola": ((754, 1120, 2.45), (734, 1136, 6), 22),
    "Mostek": ((810, 1185, 10), (794, 1164, -2.7), 34),
    "Breh": ((863, 1196, 40), (811, 1133, -3.8), 34),
    "Hriste": ((754, 1216, 26), (710, 1184, 4), 35),
    "Hrdinu": ((1025, 720, 22), (1006, 689, -3), 34),
    "Park": ((987, 784, 1.2), (972, 769, -8.5), 33),
    "Centrum": ((1100, 1345, 340), (880, 1030, -4), 35),
}
def camera(name):
    if name not in SHOTS:
        return bpy.data.objects[name]
    eye, aim, lens = SHOTS[name]
    convert = lambda t: (t[0], -t[1], t[2])
    return bpy.data.objects.get("Twin_" + name) or new_camera("Twin_" + name, convert(eye), convert(aim), lens)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("state", choices=("Before", "After"))
    parser.add_argument("shots", nargs="*", default=list(SHOTS))
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--width", type=int, default=1152)
    parser.add_argument("--out", type=Path, default=OUT)
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = bpy.context.scene
    assert tuple(scene["origin_en_bpv_m"]) == (475997, 5533933, 425)
    assert ("v075" in scene) == (options.state == "After")
    options.out.mkdir(parents=True, exist_ok=True)
    missing = set()
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        tree = mat.node_tree
        for node in tree.nodes:
            if node.type != "TEX_IMAGE" or not node.image or node.image.packed_file:
                continue
            path = Path(bpy.path.abspath(node.image.filepath))
            if not path.is_file():
                if not path.name.endswith("_NormalGL.png"):
                    raise FileNotFoundError(path)
                missing.add(path.name)
                for link in list(node.outputs[0].links):
                    link.to_socket.default_value = (.5,.5,1,1)
                    tree.links.remove(link)
    scene.render.engine = "CYCLES"
    scene.render.use_persistent_data = True
    scene.cycles.samples = options.samples
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = False
    scene.cycles.seed = 75
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = options.width
    scene.render.resolution_y = options.width * 9 // 16
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    for name in options.shots:
        cam = camera(name)
        scene.camera = cam
        bpy.context.view_layer.update()
        prefix = options.out / (name+"_"+options.state)
        settings = dict(position=list(cam.location), rotation=list(cam.rotation_euler), lens=cam.data.lens,
                        width=options.width, samples=options.samples, neutral_normal_if_missing=sorted(missing))
        prefix.with_suffix(".json").write_text(json.dumps(settings, indent=2)+"\n", encoding="utf-8")
        scene.render.filepath = str(prefix.with_suffix(".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    main()
