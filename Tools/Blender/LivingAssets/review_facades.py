"""Render matched camera shots from the unchanged V0.4.3 world and façade overlays."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from build_facades import OUT

PREVIEWS=OUT/"Previews"


def fix_textures(library=None):
    for image in bpy.data.images:
        if image.source!="FILE" or image.packed_file:
            continue
        path=image.filepath.replace("\\","/")
        if "Assets/" in path:
            p=u.ROOT/path[path.index("Assets/"):]
        elif library:
            p=(library.parent/path.removeprefix("//")).resolve()
            if not p.is_file():
                p=Path(bpy.path.abspath(path))
        else:
            p=Path(bpy.path.abspath(path))
        if p.is_file():
            image.filepath=str(p)


def architecture_signature(scene):
    points=hashlib.sha256()
    for object in sorted(scene.objects,key=lambda o:o.name):
        if object.type!="MESH" or not (object.name.startswith("DMR_") or "ruian_id" in object):
            continue
        if object.get("appearance")=="approximation":
            continue
        points.update(object.name.encode())
        points.update(struct.pack("<12f",*(c for row in object.matrix_world[:3] for c in row)))
        coords=[0.]*(len(object.data.vertices)*3)
        object.data.vertices.foreach_get("co",coords)
        points.update(struct.pack(f"<{len(coords)}f",*coords))
    return points.hexdigest()


def shot(world,camera_id,after,samples):
    bpy.ops.wm.open_mainfile(filepath=str(world))
    fix_textures()
    data=json.loads((OUT/"site.json").read_text())
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    assert list(scene["origin_en_bpv_m"])==data["coordinates"]["origin_en_bpv_m"]
    initial=architecture_signature(scene)
    attached=[]
    if after:
        path=OUT/"Facade_Overrides.blend"
        ids={r["id"] for r in data["buildings"]}
        with bpy.data.libraries.load(str(path),link=False) as (source,dest):
            dest.collections=[name for name in source.collections if name in ids]
        for col in dest.collections:
            scene.collection.children.link(col)
            attached.extend(o.name for o in col.objects)
        assert len(dest.collections)==len(ids)
        fix_textures(path)
        bpy.context.view_layer.update()
    assert architecture_signature(scene)==initial
    assert not [image.name for image in bpy.data.images if image.source=="FILE" and not image.packed_file
                and not Path(bpy.path.abspath(image.filepath)).is_file()]
    camera=next(c for c in data["cameras"] if c["id"]==camera_id)
    lens=bpy.data.cameras.new("V051 comparison")
    lens.lens=camera["lens_mm"]
    lens.clip_end=5000
    eye=bpy.data.objects.new("V051 comparison",lens)
    scene.collection.objects.link(eye)
    eye.location=Vector(camera["eye"])
    eye.rotation_euler=(Vector(camera["target"])-eye.location).to_track_quat("-Z","Y").to_euler()
    scene.render.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.render.resolution_x=960
    scene.render.resolution_y=540
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=91
    suffix="after" if after else "before"
    frame=f"{camera_id}-{suffix}"
    print("PASS",camera_id,suffix,len(attached),initial,flush=True)
    u.render("V051 comparison",PREVIEWS/(frame+".jpg"))
    report={"camera":camera,"original_geometry_sha256":initial,"overlay_objects":attached,
            "render":frame+".jpg","resolution":[960,540],"samples":samples}
    (PREVIEWS/(frame+".json")).write_text(json.dumps(report,indent=2)+"\n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--world",type=Path)
    parser.add_argument("--camera",choices=["spawn-student-home","spawn-adult-home"])
    parser.add_argument("--after",action="store_true")
    parser.add_argument("--kit",action="store_true")
    parser.add_argument("--samples",type=int,default=22)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    PREVIEWS.mkdir(exist_ok=True)
    if args.kit:
        bpy.ops.wm.open_mainfile(filepath=str(OUT/"Facade_Kit.blend"))
        bpy.context.scene.cycles.samples=args.samples
        u.render("Kit",PREVIEWS/"Facade_Kit.jpg")
    else:
        shot(args.world.resolve(),args.camera,args.after,args.samples)


if __name__=="__main__":
    main()
