"""Render editable vehicle models and check the exported data by reopening each FBX."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u


def load_fbx(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
    return list(bpy.context.scene.objects)


def read_bounds(meshes):
    bpy.context.view_layer.update()
    points=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    return [[f(v[i] for v in points) for i in range(3)] for f in (min,max)]


def extent_error(a,b):
    return max(abs(v-w) for i,j in zip(a,b) for v,w in zip(i,j))


DAMAGE_WEIGHTS=(.35,.70,1.0)


def verify_morph(obj, basis, key):
    """Measure the largest authored offset as well as evaluated FBX mesh motion."""
    peak_index,peak=max(enumerate((a.co-b.co).length for a,b in zip(key.data,basis.data)),
                        key=lambda item:item[1])
    neutral=basis.data[peak_index].co.copy()
    error=0.
    for strength in DAMAGE_WEIGHTS:
        key.value=strength
        bpy.context.view_layer.update()
        mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        separation=(mesh.vertices[peak_index].co-neutral).length
        error=max(error,abs(separation-strength*peak))
    key.value=0.
    bpy.context.view_layer.update()
    assert error<.00002,(obj.name,key.name,error)
    return peak,error


def verify(folder):
    spec=json.loads((folder/"asset.json").read_text())
    checks=[]
    largest_delta_by_name={}
    for lod in spec["lods"]:
        src=folder/lod["fbx"]
        imported=load_fbx(src)
        rigs=[o for o in imported if o.type=="ARMATURE"]
        meshes=[o for o in imported if o.type=="MESH"]
        assert len(rigs)==1 and meshes,src.name
        rig=rigs[0]
        all_bones=set(rig.data.bones.keys())
        assert all_bones==set(spec["bones"]), (src.name,all_bones)
        positions={b.name:rig.matrix_world@b.head_local for b in rig.data.bones}
        err=max((p-Vector(spec["bones"][n]["blender_m"])).length for n,p in positions.items())
        assert err < .005, (src.name,err)
        morphs={}
        interpolation_error=0.
        actual_parts=set()
        actual_tri=0
        surfaces=set()
        for o in meshes:
            assert o.data.uv_layers, (src.name,o.name)
            assert all(len(v.groups)==1 and abs(v.groups[0].weight-1.)<2e-6 for v in o.data.vertices), (src.name,o.name)
            assert len({g.name for g in o.vertex_groups if any(v.groups[0].group==g.index
                       for v in o.data.vertices)})==1,(src.name,o.name)
            actual_parts.add(o.name.partition(".")[0])
            actual_tri+=len(o.data.polygons)
            surfaces.update(s.material.name.partition(".")[0] for s in o.material_slots if s.material)
            if o.data.shape_keys:
                base,*keys=list(o.data.shape_keys.key_blocks)
                for k in keys:
                    assert k.name not in morphs,(o.name,k.name)
                    assert k.name=="dmg_"+o.name.partition(".")[0],(o.name,k.name)
                    morphs[k.name],error=verify_morph(o,base,k)
                    interpolation_error=max(interpolation_error,error)
        moving={"wheel_fl","wheel_fr","wheel_rl","wheel_rr","door_fl","door_fr","door_rl","door_rr",
                "hood","tailgate","front_bumper","rear_bumper"}
        assert moving<=actual_parts, (src.name, moving-actual_parts)
        assert set(spec["damage_slots"])<=surfaces, (src.name,surfaces)
        geometry_delta=extent_error(read_bounds(meshes),lod["bounds_m"])
        assert geometry_delta<.012, (src.name,geometry_delta)
        assert set(morphs)==set(spec["morph_targets"]) and min(morphs.values())>.035,(src.name,morphs)
        if lod["lod"]==0:
            largest_delta_by_name=morphs
        peak_diff=max(abs(morphs[k]-largest_delta_by_name[k]) for k in morphs)
        assert peak_diff<.012,(src.name,{k:round(abs(v-largest_delta_by_name[k]),5) for k,v in morphs.items()})
        assert actual_tri==lod["triangles"], (src.name,actual_tri,lod["triangles"])
        checks.append(dict(file=src.name,bone_count=len(positions),triangles=actual_tri,bounds_delta_m=geometry_delta,
                           bone_delta_m=err,morph_delta_m={k:round(v,5) for k,v in morphs.items()},
                           morph_weight_max_error_m=interpolation_error,peak_diff_from_lod0_m=round(peak_diff,5)))
    traffic=load_fbx(folder/spec["traffic_static"])
    meshes=[o for o in traffic if o.type=="MESH"]
    assert len(meshes)==1 and not any(o.type=="ARMATURE" for o in traffic)
    assert meshes[0].location.length<.0005 and not meshes[0].data.shape_keys
    collision=load_fbx(folder/spec["collision_guide"])
    hulls=[o for o in collision if o.type=="MESH"]
    assert {o.name for o in hulls}=={"UCX_Chassis_00","UCX_Chassis_01"}
    result=dict(blender=bpy.app.version_string,status="passed",static_traffic=spec["traffic_static"],
                collision_hulls=len(hulls),tested_damage_weights=DAMAGE_WEIGHTS,lods=checks)
    (folder/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print("PASS",folder.name,[(row["triangles"],len(row["morph_delta_m"])) for row in checks],flush=True)


def preview(folder,samples,angle):
    file=folder/f"{folder.name}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(file))
    bpy.context.scene.cycles.samples=samples
    previews=u.OUT/"Previews"
    previews.mkdir(exist_ok=True)
    views=["Front","Rear"] if angle=="both" else [angle]
    for view in views:
        if view=="Cabin":
            bpy.data.objects["roof"].hide_render=True
            bpy.data.objects["door_fr"].hide_render=True
            bpy.data.objects["door_rr"].hide_render=True
            bpy.data.objects["door_fr_glass"].hide_render=True
            bpy.data.objects["door_rr_glass"].hide_render=True
            sc=bpy.context.scene
            data=bpy.data.cameras.new("Cabin")
            data.lens=48
            obj=bpy.data.objects.new("Cabin",data)
            sc.collection.objects.link(obj)
            obj.location=(1.68,-3.50,2.38)
            obj.rotation_euler=(Vector((-.20,0,.68))-obj.location).to_track_quat("-Z","Y").to_euler()
        u.render(view,previews/f"{folder.name}_{view}.jpg")


def preview_damage(folder,samples,lod,damaged):
    bpy.ops.wm.open_mainfile(filepath=str(folder/f"{folder.name}.blend"))
    for number in range(3):
        coll=bpy.data.collections[f"LOD{number}"]
        coll.hide_render=coll.hide_viewport=number!=lod
    weights={"dmg_front_bumper":1.0,"dmg_hood":.70,"dmg_fender_fl":.70,
             "dmg_door_fl":.35,"dmg_roof":1.0} if damaged else {}
    for obj in bpy.data.collections[f"LOD{lod}"].objects:
        if obj.type=="MESH" and obj.data.shape_keys is not None:
            for key in list(obj.data.shape_keys.key_blocks)[1:]:
                key.value=weights.get(key.name,0.)
    sc=bpy.context.scene
    sc.cycles.samples=samples
    camera=bpy.data.objects["Front"]
    camera.location.z=3.68
    camera.rotation_euler=(Vector((.12,0,.78))-camera.location).to_track_quat("-Z","Y").to_euler()
    out=u.OUT/"Previews"/"Damage"
    out.mkdir(parents=True,exist_ok=True)
    state="Damaged" if damaged else "Intact"
    u.render("Front",out/f"{folder.name}_LOD{lod}_{state}.jpg")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cars",nargs="+",required=True)
    parser.add_argument("--render",choices=["Front","Rear","Cabin","both"])
    parser.add_argument("--samples",type=int,default=36)
    parser.add_argument("--damage-lod",type=int,choices=(0,1,2))
    parser.add_argument("--damaged",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for id in args.cars:
        folder=u.OUT/"Vehicles"/id
        if args.damage_lod is not None:
            preview_damage(folder,args.samples,args.damage_lod,args.damaged)
        elif args.render:
            preview(folder,args.samples,args.render)
        else:
            verify(folder)


if __name__=="__main__":
    main()
