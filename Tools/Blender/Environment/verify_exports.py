"""Reopen all source .blend files and round-trip every environment FBX in Blender."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"Assets/Source/Environment"


def fail(test, message):
    if not test:
        raise AssertionError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def audit_objects(objects, name):
    coords=[]
    mats=set()
    triangles=0
    count=0
    for obj in objects:
        if obj.type!="MESH":
            continue
        if not obj.data.polygons:
            continue
        count+=1
        verts=[tuple(obj.matrix_world@v.co) for v in obj.data.vertices]
        points=np.asarray(verts)
        fail(np.isfinite(points).all(),f"{name}/{obj.name}: non-finite world positions")
        coords.extend(verts)
        slots=obj.data.materials
        fail(len(slots)>0,f"{name}/{obj.name}: material slots")
        mats.update(x.name for x in slots)
        uv=obj.data.uv_layers.active
        fail(uv is not None,f"{name}/{obj.name}: meter UV missing")
        fail(np.isfinite(np.array([tuple(x.uv) for x in uv.data])).all(),f"{name}/{obj.name}: invalid UV")
        fail(all(p.area>1e-12 for p in obj.data.polygons),f"{name}/{obj.name}: degenerate face")
        fail(all(p.normal.length > .97 for p in obj.data.polygons),f"{name}/{obj.name}: invalid face normal")
        obj.data.calc_loop_triangles()
        triangles+=len(obj.data.loop_triangles)
    fail(count>0,f"{name}: no mesh was loaded")
    a=np.asarray(coords)
    return np.array([a.min(axis=0),a.max(axis=0)]),triangles,mats


def verify_blend_file(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene=bpy.context.scene
    fail(scene.unit_settings.system=="METRIC" and abs(scene.unit_settings.scale_length-1)<1e-7,path.name)
    audit_objects(scene.objects,path.name)
    if path.name=="Lipa_16_Cabin.blend":
        glass=bpy.data.materials.get("DriverGlass")
        fail(glass is not None and glass.use_fake_user,"cabin glass must be retained for use on the exterior")
        nodes=glass.node_tree.nodes
        fail("Transparent BSDF" in nodes and "Layer Weight" in nodes and
             abs(nodes["Principled BSDF"].inputs["IOR"].default_value-1.48)<1e-5,
             "cabin thin-glass shader wiring")
    for image in bpy.data.images:
        if image.source=="FILE" and image.filepath and not image.packed_file:
            fail(image.filepath.startswith("//"),f"{path.name}: absolute image {image.filepath}")
            dest=Path(bpy.path.abspath(image.filepath))
            fail(dest.is_file(),f"{path.name}: missing texture {dest}")
    print(f"PASS SOURCE {path.name}")


def footprint_error(objects, expected, ring):
    origin_x,origin_y,_=np.asarray(expected["anchor_ue_cm"])/100.
    ring=np.asarray(ring)-np.asarray([475997.+origin_x,5533933.-origin_y])
    a,b=ring[:-1],ring[1:]
    delta=b-a
    projected=np.asarray([tuple(obj.matrix_world @ v.co)[:2] for obj in objects
                          if obj.type=="MESH" and obj.name.startswith("Facade") for v in obj.data.vertices])
    fail(len(projected)>0,"missing facade used to verify RÚIAN outline")
    offsets=projected[:,None,:]-a
    t=np.clip(np.sum(offsets*delta,axis=2)/np.sum(delta*delta,axis=1),0,1)
    on_ring=float(np.linalg.norm(offsets-t[:,:,None]*delta,axis=2).min(axis=1).max())
    corners=float(np.linalg.norm(a[:,None,:]-projected,axis=2).min(axis=1).max())
    return max(on_ring,corners)*1000


def verify_fbx(file,expected,footprints):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system="METRIC";s.unit_settings.scale_length=1
    bpy.ops.import_scene.fbx(filepath=str(file),use_image_search=False)
    obs,faces,mats=audit_objects(s.objects,file.name)
    m=np.asarray(expected["bounds_blender_m"])
    delta=float(np.abs(obs-m).max())
    fail(delta<=.0025,f"{file.name}: FBX coordinate or pivot offset {delta*1000:.3f} mm")
    fail(bool(mats) and faces>0,f"{file.name}: no triangles")
    extra={}
    if file.name.startswith("House_"):
        error=footprint_error(s.objects,expected,footprints[expected["id"]])
        fail(error<2.0,f"{file.name}: facade and georeference differ by {error:.3f} mm")
        extra["ruian_facade_max_deviation_mm"]=error
    if file.name=="Station_Track.fbx":
        fail(any(o.name=="Rail polished tread" for o in s.objects),"rail steel tread contract")
    if file.name=="Lipa_16_Cabin.fbx":
        fail(any("Gauge" in o.name for o in s.objects),"cockpit instrumentation missing")
    if file.name=="EMU_Vltava_Headcar.fbx":
        fail("RailBlue" in mats,"EMU livery slot missing")
    return {"file":file.name,"triangles_imported":faces,"bounds_max_deviation_mm":delta*1000,
            "material_count":len(mats),**extra}


def collect(root):
    infra=read(root/"Infrastructure/asset_catalog.json")
    fail(all(i["anchor_ue_cm"][2] is None for i in infra["fbx"][1:]),"unsurveyed grades must remain blank")
    fail(all(o["collision"] is False for o in infra["road_accessory_instances"]),"collision policy")
    fail(all(p["position_ue_cm"][2] is None for p in infra["station_candidates"]),"station prototype anchors")
    roads=[(root/"Infrastructure",r) for r in infra["fbx"]]
    roads.extend((root/"Infrastructure/Kit",r) for r in infra["kit"])
    homes=read(root/"Residential/asset_catalog.json")["houses"]
    foliage=read(root/"Vegetation/asset_catalog.json")["types"]
    textured=read(root/"Vehicles/asset_catalog.json")
    fail(np.allclose(textured["cabin"]["eye_ue_cm"],[5.5,-36.5,120.4]),"cabin camera axis transform")
    car_parts=textured["cabin"]["parts"]
    fail(sum(r["role"]=="independent art part" for r in car_parts)==5,"separate doors and steering wheel")
    train_parts=textured["train"]["parts"]
    kinds=Counter(r["file"].split("_")[0] for r in train_parts)
    fail(kinds["Bogie"]==2 and kinds["Wheelset"]==4 and kinds["Door"]==4,"train component hierarchy")
    ratios=[]
    for r in foliage:
        if r["lod"]==1:
            high=next(a for a in foliage if a["type"]==r["type"] and a["lod"]==0)
            ratio=r["triangles"]/high["triangles"]
            fail(.04<ratio<.65,f"bad LOD1 triangle budget: {r['type']}")
            ratios.append({"species_model":r["type"],"ratio_lod1":ratio})
    records=[*roads,*[(root/"Residential",x) for x in homes],
             *[(root/"Vegetation",x) for x in foliage],
             *[(root/"Vehicles"/m["folder"],r) for m in textured.values() for r in m["parts"]]]
    return records,ratios


def verify(root,report):
    records,ratios=collect(root)
    geo=read(ROOT/"Geo/Environment/placements.geojson")
    footprints={f["properties"]["ruian_id"]:f["geometry"]["coordinates"][0]
                for f in geo["features"] if f["properties"]["kind"]=="building footprint"}
    expected={(folder/m["file"]).resolve() for folder,m in records}
    actual={p.resolve() for p in root.rglob("*.fbx")}
    fail(expected==actual,f"missing or surplus export paths: {expected ^ actual}")
    source_count=0
    for path in sorted(root.rglob("*.blend")):
        verify_blend_file(path)
        source_count+=1
    tests=[verify_fbx(folder/m["file"],m,footprints) for folder,m in records]
    result={"blend_sources":source_count,"fbx_count":len(tests),
            "worst_fbx_bound_error_mm":max(t["bounds_max_deviation_mm"] for t in tests),
            "worst_ruian_facade_deviation_mm":max(t.get("ruian_facade_max_deviation_mm",0) for t in tests),
            "fbx_metrics":tests,"vegetation_lod_ratios":ratios}
    print(f"PASS {source_count} Blender source files, {len(tests)} fresh FBX reimports, "
          f"worst bound difference {result['worst_fbx_bound_error_mm']:.5f} mm")
    if report:
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=OUT)
    p.add_argument("--report",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    verify(a.root.resolve(),a.report)
