"""Prepare the Work meshes for the existing Unreal importer without changing source assets."""
import argparse
import hashlib
import json
from math import cos, radians, sin
from pathlib import Path
import sys
import wave

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets/Source/LivingWorld"
sys.path.insert(0, str(ROOT / "Tools/Blender/LivingAssets"))
import asset_util as art
from build_cars import Car, FLEET


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def xyz(v):
    return [round(100*v[0], 5), round(-100*v[1], 5), round(100*v[2], 5)]


def relative(file):
    return file.relative_to(SOURCE).as_posix()


def mesh_palette(objects, palette):
    for ob in objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            mat = slot.material
            if mat is None:
                raise ValueError(f"{ob.name} has an empty material slot")
            name = mat.name.partition(".")[0]
            bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.use_nodes else None
            files = {}
            if bsdf:
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image and node.image.filepath:
                        file = Path(bpy.path.abspath(node.image.filepath)).resolve()
                        if file.is_relative_to(SOURCE) and file.is_file():
                            channel = file.stem.rsplit("_", 1)[-1]
                            files[channel] = relative(file)
            row = {"color": list(mat.diffuse_color), "files":files,
                   "roughness": bsdf.inputs["Roughness"].default_value if bsdf else .65,
                   "metallic": bsdf.inputs["Metallic"].default_value if bsdf else 0.}
            palette.setdefault(name, row)


def active_lod(level):
    for i in range(3):
        coll = bpy.data.collections[f"LOD{i}"]
        coll.hide_viewport = coll.hide_render = i != level
    bpy.context.view_layer.update()
    return list(bpy.data.collections[f"LOD{level}"].objects)


def vehicle(folder, out):
    spec = read(folder/"asset.json")
    bpy.ops.wm.open_mainfile(filepath=str(folder/(folder.name+".blend")))
    palette = {}
    collision = []
    for ob in bpy.data.collections["Collision · reference"].objects:
        v = [ob.matrix_world@Vector(p) for p in ob.bound_box]
        lo, hi = [Vector([f(t[i] for t in v) for i in range(3)]) for f in (min,max)]
        collision.append({"center":xyz((hi+lo)/2),"size":[round((hi[i]-lo[i])*100,5) for i in range(3)]})
    if len(collision)!=2:
        raise ValueError(f"{folder.name} must have two chassis boxes")
    for mode in spec["lods"]:
        pieces = active_lod(mode["lod"])
        rig, = (ob for ob in pieces if ob.type=="ARMATURE")
        rig.name="Armature"
        art.original.select([rig])
        bpy.ops.object.mode_set(mode="EDIT")
        for bone in rig.data.edit_bones:
            pivot=bone.head.copy()
            bone.tail=pivot+Vector((0,.2,0))
            bone.roll=0
        bpy.ops.object.mode_set(mode="OBJECT")
        keys = [k.name for ob in pieces if ob.type=="MESH" and ob.data.shape_keys
                for k in list(ob.data.shape_keys.key_blocks)[1:]]
        if sorted(keys)!=sorted(spec["morph_targets"]):
            raise ValueError(f"Incorrect morph names in {folder.name} LOD{mode['lod']}")
        art.export(out/mode["fbx"], pieces, skeletal=True, morphs=True)
        rig.name=f"Vehicle_LOD{mode['lod']}"
        mesh_palette(pieces,palette)
    model=Car(folder.name,FLEET[folder.name],0)
    floor=.43 if folder.name=="Boreal_Cross" else .35
    seat=xyz((model.center_door+.39,model.d.width*.235,floor+.306))
    return dict(spec,collision=collision,palette=palette,traffic=relative(folder/spec["traffic_static"]),
                driver_seat_cm=seat)


def resident(folder, out, palette):
    spec=read(folder/"asset.json")
    bpy.ops.wm.open_mainfile(filepath=str(folder/(folder.name+".blend")))
    rig, = (o for o in bpy.context.scene.objects if o.type=="ARMATURE")
    rig.name="Armature"
    rig.animation_data.action=None
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    bpy.context.view_layer.update()
    for mode in spec["lod"]:
        objects=active_lod(mode["lod"])
        mesh_palette(objects,palette)
        art.export(out/mode["file"], [rig,*[ob for ob in objects if ob.type=="MESH"]],skeletal=True)
    if folder.name=="Player_30":
        for name in spec["actions"]:
            action=bpy.data.actions[name]
            rig.animation_data.action=action
            bpy.context.scene.frame_start,bpy.context.scene.frame_end=map(int,action.frame_range)
            art.export(out/f"AS_{name}.fbx",[rig],skeletal=True,animation=True)
        sit=bpy.data.actions["Sit"]
        rig.animation_data.action=sit
        bpy.context.scene.frame_set(int(sit.frame_range[0]))
        spec["seated_pelvis_cm"]=xyz(rig.pose.bones["pelvis"].head)
    return spec


def static_source(folder, out, *, split_parts=False):
    spec=read(folder/"asset.json")
    bpy.ops.wm.open_mainfile(filepath=str(folder/(folder.name+".blend")))
    palette={}
    levels=spec.get("lod",spec.get("lods"))
    for mode in levels:
        level=mode.get("level",mode.get("lod"))
        objects=active_lod(level)
        mesh_palette(objects,palette)
        if split_parts:
            parts={}
            for ob in objects:
                name=ob.name.partition(".")[0]
                pivot=ob.location.copy()
                ob.location.zero()
                path=out/f"SM_{folder.name}_{name}_LOD{level}.fbx"
                art.export(path,[ob])
                ob.location=pivot
                parts[name]={"file":path.name,"ue_cm":xyz(pivot)}
            mode["parts_export"]=parts
        else:
            mode["source"]=relative(folder/mode["file"])
    return dict(spec,palette=palette)


def audio():
    index=read(SOURCE/"Audio/audio.json")
    for row in index["files"]:
        path=SOURCE/"Audio"/row["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row["sha256"]:
            raise ValueError(f"{path.name} differs from Work's audio manifest")
        with wave.open(str(path)) as clip:
            if (clip.getnchannels(),clip.getsampwidth(),clip.getframerate())!=(row["channels"],2,48000):
                raise ValueError(f"{path.name}: incorrect PCM audio format")
        row["source"]=relative(path)
    return index["files"]


def bicycle_placements(world):
    bpy.ops.wm.open_mainfile(filepath=str(world))
    placements=read(ROOT/"Assets/StranciceLife/Namesti/namesti.json")["placements"]
    rack=next(row for row in placements if row["module"]=="bike_rack")
    x,y,z=rack["ue_cm"]
    yaw=90-rack["blender_yaw_deg"]
    angle=radians(yaw)
    depsgraph=bpy.context.evaluated_depsgraph_get()
    output={}
    for i,name in enumerate(("City_Bike","Mountain_Bike")):
        offset=-75+i*105
        bx=x+175*cos(angle)-offset*sin(angle)
        by=y+175*sin(angle)+offset*cos(angle)
        hit,ground,normal,_,obj,_=bpy.context.scene.ray_cast(depsgraph,
            Vector((bx/100,-by/100,z/100+1.20)),Vector((0,0,-1)),distance=2.8)
        if not hit or normal.z<.7:
            raise ValueError(f"{name} cannot be placed on a walkable surface near rack")
        output[name]={"ue_cm":[bx,by,ground.z*100+1.],"yaw":yaw,"surface":obj.name}
    return output


def stage(out, world):
    out.mkdir(parents=True,exist_ok=True)
    (out/"work.json").unlink(missing_ok=True)
    data={"vehicles":{}, "residents":{}, "transit":{}, "bikes":{}}
    for path in sorted((SOURCE/"Vehicles").glob("*/asset.json")):
        data["vehicles"][path.parent.name]=vehicle(path.parent,out)
    for path in sorted((SOURCE/"People").glob("*/asset.json")):
        palette={}
        data["residents"][path.parent.name]=dict(resident(path.parent,out,palette),palette=palette)
    for name in ("Bus_Pomezi","Vltava_Head","Vltava_Middle"):
        data["transit"][name]=static_source(SOURCE/"Transit"/name,out,split_parts=True)
    for name in ("City_Bike","Mountain_Bike"):
        data["bikes"][name]=static_source(SOURCE/"Props"/name,out)
    path=SOURCE/"Architecture"
    bpy.ops.wm.open_mainfile(filepath=str(path/"Facade_Overrides.blend"))
    data["facades"]=read(path/"facades.json")
    data["facade_palette"]={}
    mesh_palette(bpy.context.scene.objects,data["facade_palette"])
    data["assembly"]=read(SOURCE/"Transit/Vltava_Unit/assembly.json")
    data["audio"]=audio()
    data["bike_placements"]=bicycle_placements(world)
    if tuple(len(data[k]) for k in ("vehicles","residents","audio","transit","bikes"))!=(6,11,27,3,2):
        raise ValueError("Work inputs are incomplete")
    (out/"work.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Work staging complete")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--world",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    stage(args.out.resolve(),args.world.resolve())
