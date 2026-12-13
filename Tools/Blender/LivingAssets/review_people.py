"""Reopen resident models and animation clips in Blender, or render their character plates."""
import argparse
import json
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from build_people import ACTIONS,BONES

ROOT=u.OUT/"People"


def import_fbx(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    rigs=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
    assert len(rigs)==1,path
    rig=rigs[0]
    assert set(rig.data.bones.keys())==set(BONES),(path,rig.data.bones.keys())
    assert all((b.parent.name if b.parent else None)==BONES[b.name][1] for b in rig.data.bones),path
    bpy.context.view_layer.update()
    return rig,meshes


def review(name):
    folder=ROOT/name
    spec=json.loads((folder/"asset.json").read_text())
    levels=[]
    for l in spec["lod"]:
        rig,objects=import_fbx(folder/l["file"])
        assert objects and all(o.data.uv_layers for o in objects),l["file"]
        assert all(o.find_armature()==rig for o in objects),l["file"]
        weights=[sum(g.weight for g in v.groups) for o in objects for v in o.data.vertices]
        assert weights and max(abs(x-1) for x in weights)<.015,(l["file"], min(weights),max(weights))
        assert all(len(v.groups)<=4 for o in objects for v in o.data.vertices),l["file"]
        tri=sum(len(o.data.polygons) for o in objects)
        assert abs(tri-l["triangles"])<=max(6, int(l["triangles"] * .005)),(l["file"],tri,l["triangles"])
        h=max((o.matrix_world@v.co).z for o in objects for v in o.data.vertices)
        assert 1.63<h<1.90,(l["file"],h)
        levels.append(dict(file=l["file"],triangles=tri,removed_degenerate_faces=l["triangles"]-tri,weighted_vertices=len(weights),height_m=round(h,4),
                           max_weight_error=max(abs(x-1) for x in weights)))
    (folder/"verification.json").write_text(json.dumps({"blender":bpy.app.version_string,"bones":23,"reimported":levels},indent=2)+"\n")
    print("PASS",name,[l["triangles"] for l in levels],flush=True)


def clips():
    out=[]
    for title,duration in ACTIONS.items():
        path=ROOT/"Animations"/(title+".fbx")
        rig,mesh=import_fbx(path)
        assert not mesh,path
        animation=rig.animation_data.action
        assert animation,path
        start,end=animation.frame_range
        assert abs((end-start)-duration)<2.1,(title,start,end)
        samples=[]
        scene=bpy.context.scene
        for frac in (0,.25,.5,.75,1):
            scene.frame_set(round(start+(end-start)*frac))
            samples.append({b.name:(b.matrix.translation.copy(), b.matrix.to_quaternion()) for b in rig.pose.bones})
        variation=max((points[n][0]-samples[0][n][0]).length +
                      points[n][1].rotation_difference(samples[0][n][1]).angle
                      for points in samples[1:] for n in points)
        assert math.isfinite(variation) and variation>.020,(title,variation)
        out.append(dict(file=path.name,frames=round(end-start),continuous=title in ("Idle","Walk","Run","Sit","Phone","Talk"),
                        movement_observed=round(variation,5),use="in-place" if title in ("Idle","Walk","Run","Talk","Phone") else "local pose offset"))
    (ROOT/"Animations"/"animations.json").write_text(json.dumps({"fps":30,"bones":23,"clips":out,
       "notes":"Pose clips. The engine aligns seats, handles and the phone to sockets. Vehicle actions do not move the actor in world space."},indent=2)+"\n")
    print("PASS",len(out),"skeletal animation clips",flush=True)


def preview(name,samples,view):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/name/(name+".blend")))
    rig=bpy.data.objects["StranciceResidents"]
    spec=json.loads((ROOT/name/"asset.json").read_text())
    trait=spec["actor_scale"]
    rig.scale=(trait,trait,trait)
    bpy.context.scene.cycles.samples=samples
    u.render(view,u.OUT/"Previews"/f"Resident_{name}_{view}.jpg")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roles",nargs="*",default=[])
    parser.add_argument("--animations",action="store_true")
    parser.add_argument("--render",choices=["Portrait","Head"])
    parser.add_argument("--samples",type=int,default=32)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for name in args.roles:
        if args.render: preview(name,args.samples,args.render)
        else: review(name)
    if args.animations:clips()


if __name__=="__main__":
    main()
