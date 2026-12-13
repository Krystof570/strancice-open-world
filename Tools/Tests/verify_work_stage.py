"""Reopen the files synthesized by stage_work_assets.py in Blender."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools/Blender/LivingAssets"))
from review_cars import load_fbx, read_bounds, extent_error


def parts(source):
    scene=load_fbx(source)
    rigs=[ob for ob in scene if ob.type=="ARMATURE"]
    meshes=[ob for ob in scene if ob.type=="MESH"]
    return rigs,meshes


def cm(v):
    return Vector((v[0]*100,-v[1]*100,v[2]*100))


def verify_vehicles(stage, rows):
    count=0
    for name,row in rows.items():
        for level in row["lods"]:
            rigs,meshes=parts(stage/level["fbx"])
            rig,=rigs
            assert set(rig.data.bones.keys())==set(row["bones"]),(name,rig.data.bones.keys())
            for bone in rig.data.bones:
                matrix=rig.matrix_world@bone.matrix_local
                assert (cm(matrix.translation)-Vector(row["bones"][bone.name]["ue_cm"])).length<.015
                assert matrix.to_quaternion().angle<.0005,(name,bone.name,matrix)
            assert extent_error(level["bounds_m"],read_bounds(meshes))<.0001,level["fbx"]
            assert sum(len(obj.data.polygons) for obj in meshes)==level["triangles"]
            assert all(obj.data.uv_layers for obj in meshes)
            actual={}
            for ob in meshes:
                if not ob.data.shape_keys:
                    continue
                neutral,*shapes=ob.data.shape_keys.key_blocks
                for target in shapes:
                    actual[target.name]=max((v.co-u.co).length for v,u in zip(neutral.data,target.data))
            assert set(actual)==set(row["morph_targets"]) and min(actual.values())>.035,(name,actual)
            count+=1
    return count


def verify_people(stage, residents):
    common=None
    meshes=0
    for row in residents.values():
        for level in row["lod"]:
            rigs,geo=parts(stage/level["file"])
            rig,=rigs
            bones={b.name:b.parent.name if b.parent else None for b in rig.data.bones}
            assert bones==row["rig_bones"],level["file"]
            transforms={b.name:rig.matrix_world @ b.matrix_local for b in rig.data.bones}
            common=transforms if common is None else common
            for name,m in transforms.items():
                assert (m.translation-common[name].translation).length<.00005,name
                assert m.to_quaternion().rotation_difference(common[name].to_quaternion()).angle<.0005,name
            assert geo and all(obj.data.uv_layers for obj in geo)
            meshes+=1

    descriptions=json.loads((ROOT/"Assets/Source/LivingWorld/People/Animations/animations.json").read_text())
    for name in residents["Player_30"]["actions"]:
        rigs,geo=parts(stage/f"AS_{name}.fbx")
        rig,=rigs
        sequence=rig.animation_data.action
        rate=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base
        expected=next(row["frames"] for row in descriptions["clips"] if row["file"]==f"{name}.fbx")
        assert not geo and sequence and set(rig.data.bones.keys())==set(common),name
        assert abs((sequence.frame_range[1]-sequence.frame_range[0])/rate - expected/30.)<.055,name
    return meshes


def verify_static(stage,data):
    transit=0
    for row in data["transit"].values():
        for level in row["lod"]:
            for name,part in level["parts_export"].items():
                rigs,meshes=parts(stage/part["file"])
                mesh,=meshes
                assert not rigs and mesh.location.length<.00005 and mesh.data.uv_layers
                if name in row["pivot_ue_cm"]:
                    assert (Vector(part["ue_cm"])-Vector(row["pivot_ue_cm"][name])).length<.02,name
                transit+=1
    return transit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",type=Path,required=True)
    opt=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    stage=opt.stage.resolve()
    data=json.loads((stage/"work.json").read_text())
    print("Work vehicle LODs:",verify_vehicles(stage,data["vehicles"]),flush=True)
    print("Work resident LODs:",verify_people(stage,data["residents"]),flush=True)
    print("Work animations:",len(data["residents"]["Player_30"]["actions"]),flush=True)
    print("Work transport modules by LOD:",verify_static(stage,data),flush=True)
    assert len(data["facades"]["overlays"])==6 and len(data["audio"])==27
    assert set(data["bike_placements"])==set(data["bikes"])=={"City_Bike","Mountain_Bike"}
    assert len(data["assembly"]["configuration"])==3 and data["assembly"]["nominal_track_gauge_mm"]==1435
    print("Work source references, façade and bicycle placements passed",flush=True)


if __name__=="__main__":
    main()
