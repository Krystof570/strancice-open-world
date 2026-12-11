"""Verify publication assets by actually reopening the Blender and FBX files."""
import json
from pathlib import Path
import sys
import argparse

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import SOURCE, new_scene


def ensure(ok, text):
    if not ok:
        raise AssertionError(text)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def meshes():
    return [obj for obj in bpy.context.scene.objects if obj.type=="MESH"]


def metric(object_set):
    coords=np.array([tuple(obj.matrix_world @ v.co) for obj in object_set for v in obj.data.vertices])
    ensure(len(coords)>3 and np.isfinite(coords).all(),"non-finite asset coordinates")
    for obj in object_set:
        ensure(len(obj.data.uv_layers)>0,f"{obj.name}: UV missing")
        layer=obj.data.uv_layers.active
        uv=np.array([tuple(v.uv) for v in layer.data])
        ensure(np.isfinite(uv).all(),f"{obj.name}: UV contains non-finite element")
        ensure(all(p.area>1e-11 for p in obj.data.polygons),f"{obj.name}: degenerate face")
        ensure(all(p.normal.length > .98 for p in obj.data.polygons),f"{obj.name}: invalid face normal")
    return np.array([coords.min(axis=0),coords.max(axis=0)])


def exported(directory,file,bounds=None):
    new_scene()
    bpy.ops.import_scene.fbx(filepath=str(directory/file),use_image_search=False)
    objects=meshes()
    measured=metric(objects)
    if bounds is not None:
        ensure(np.allclose(bounds,measured,atol=.002,rtol=0),
               f"{file}: FBX bounds changed: {measured.tolist()} vs {bounds}")
    return objects


def opened(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    objects=meshes()
    metric(objects)
    for image in bpy.data.images:
        if image.source=="FILE" and image.filepath and not image.packed_file:
            ensure(image.filepath.startswith("//"),f"{path.name}: image path is absolute")
            ensure(Path(bpy.path.abspath(image.filepath)).is_file(),f"{path.name}: texture {image.filepath} unavailable")
    return objects


def gate(data, expected):
    for k in ("anchor_en_bpv_m","anchor_ue_cm","pivot_blender_m"):
        ensure(data[k]==expected[k],f"registration {data['asset_id']}: {k}")
    x,y,z=data["anchor_en_bpv_m"]
    calc=[(x-475997)*100,(5533933-y)*100,(z-425)*100]
    ensure(np.max(np.abs(np.array(data["anchor_ue_cm"])-calc)) < .012,"metres to Unreal centimetres")
    ensure(data["pivot_blender_m"]==[0,0,0],"unexpected moved geometry pivot")


def test_buildings(source):
    inputs=read(source.parents[1]/"Geo/References/Facade/footprints.json")
    count=0
    for folder in sorted((source/"Landmarks").iterdir()):
        data=read(folder/"asset.json")
        gate(data,inputs[folder.name])
        opened(folder/data["blend"])
        objset=exported(folder,data["fbx"],data["blender_bounds_m"])
        facade=[x for x in objset if x.name=="Facade"]
        ensure(len(facade)==1,f"{folder.name}: exterior surfaces missing")
        coords=np.array([tuple(facade[0].matrix_world@v.co) for v in facade[0].data.vertices])
        outline=np.array(data["footprint_en_m"][0][0])
        max_err=max(np.linalg.norm(coords[:,:2]-v,axis=1).min() for v in outline)
        ensure(max_err < .002,f"{folder.name}: wall footprint deviates by {max_err:.4f} m")
        ensure(any("Glazing" in obj.name for obj in objset),f"{folder.name}: missing glazing")
        exported(folder,data["collision_guide"])
        for part in data["parts"]:
            exported(folder,part["file"],part["blender_bounds_m"])
        count+=2+len(data["parts"])
        print(f"PASS {folder.name}: main FBX, collision guide, {len(data['parts'])} detached meshes; all plan vertices within {max_err*1000:.2f} mm")
    return count


def test_catalogs(source):
    count=0
    for group in ("Architecture","Furniture","Vegetation"):
        folder=source/group
        for path in folder.glob("*.blend"):
            opened(path)
        for rec in read(folder/"catalog.json"):
            for part in rec.get("variants",[rec]):
                exported(folder,part["file"],part["blender_bounds_m"])
                count+=1
            if len(rec.get("variants",[]))==2:
                high,low=rec["variants"]
                ensure(low["triangles"] < high["triangles"]*.65,"tree LOD budget")
        print(f"PASS {group}: all FBX, dimensions and UV; source .blend files reopen")
    return count


def test_car(source):
    folder=source/"Vehicles/Lipa_16"
    data=read(folder/"asset.json")
    opened(folder/data["blend"])
    (car,)=exported(folder,data["fbx"],data["blender_bounds_m"])
    rigs=[obj for obj in bpy.context.scene.objects if obj.type=="ARMATURE"]
    ensure(len(rigs)==1,"one armature expected in FBX")
    rig=rigs[0]
    bones=rig.data.bones
    ensure(set(bones.keys())=={"chassis",*data["wheel_centers_blender_m"]},"skeleton contract")
    ensure((rig.matrix_world @ bones["chassis"].head_local).length<.001,"chassis transform")
    ensure(all(len(v.groups)==1 and abs(v.groups[0].weight-1.)<1e-5 for v in car.data.vertices),
           "rigid skin weights moved")
    for name,p in data["wheel_centers_blender_m"].items():
        head=rig.matrix_world@bones[name].head_local
        ensure((head-Vector(p)).length<.001,f"{name} copied wheel pivot")
        ensure(bones[name].parent.name=="chassis",f"{name} parent")
        bone_vector=(rig.matrix_world@bones[name].tail_local)-head
        ensure(bone_vector.normalized().dot(Vector((0,1,0)))>.995,f"{name}: axle axis")
        index=car.vertex_groups[name].index
        pts=np.array([tuple(car.matrix_world@v.co) for v in car.data.vertices if v.groups[0].group==index])
        ensure(len(pts)>250,f"{name}: wheel vertices are missing")
        radial=np.linalg.norm((pts - p)[:,(0,2)],axis=1).max()
        thickness=np.ptp(pts[:,1])
        ensure(abs(radial-data["wheel_radius_m"])<.001 and abs(thickness-data["wheel_width_m"])<.001,
               f"{name}: radius={radial:.4f}, thickness={thickness:.4f}")
    # Reimported deform test: rotate front-left local axle; the chassis remains stationary.
    evaluated=lambda: car.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    before=np.array([tuple(v.co) for v in evaluated().vertices])
    rot=rig.pose.bones["wheel_fl"]
    rot.rotation_mode="XYZ"
    rot.rotation_euler.y=.49
    bpy.context.view_layer.update()
    after=np.array([tuple(v.co) for v in evaluated().vertices])
    group=car.vertex_groups["wheel_fl"].index
    changed=np.linalg.norm(after-before,axis=1)>.0001
    expected=np.array([v.groups[0].group==group for v in car.data.vertices])
    ensure((changed & ~expected).sum()==0 and changed.sum()>100,"wheel articulation affects other parts")
    print("PASS Lipa 1.6: internal bounds, hierarchy, 4 wheel pivots, axle direction, radius/width and isolated FL rotation")
    return 1


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=SOURCE)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    result=test_buildings(args.source)+test_catalogs(args.source)+test_car(args.source)
    print(f"PASS total {result} FBX imports")
