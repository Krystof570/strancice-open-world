"""Generate editable visual assets, FBX files, and per-asset metric manifests."""
import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import architecture as a
from mesh import Geometry, ROOT, SOURCE, blend_save, fbx, new_scene, volume, write
from set_dressing import furnishing, grass, module, tree
from vehicle import RADIUS, WIDTH, WHEEL_CENTERS, add_rig

GROUPS = {
    "Architecture": [
        "Czech_DoubleCasement", "Station_SegmentalWindow", "Sokol_TallWindow",
        "Public_PanelDoor", "Timber_Curtainwall", "Zinc_RainwaterPipe",
        "Chimney_ClayFlue", "Sandstone_WindowSill",
    ],
    "Furniture": [
        "Bench_Courtyard", "Square_ConcretePlanter", "Sokolska_ConeLamp", "Square_Bollard",
        "Municipal_BikeStand", "Municipal_SlattedBin",
    ],
}


def metrics(objects):
    meshes=[m for m in objects if m.type=="MESH"]
    for m in meshes:
        m.data.calc_loop_triangles()
    measures=[volume(m) for m in meshes]
    bounds=[[fn(q[i][j] for q in measures) for j in range(3)] for i,fn in enumerate((min,max))]
    return {
        "blender_bounds_m":[[round(x,4) for x in r] for r in bounds],
        "dimensions_blender_m":[round(b-a,4) for a,b in zip(*bounds)],
        "triangles":sum(len(m.data.loop_triangles) for m in meshes),
        "vertices":sum(len(m.data.vertices) for m in meshes),
        "mesh_objects":len(meshes),
        "materials":sorted({slot.name for m in meshes for slot in m.material_slots}),
        "uv": "Meters",
    }


def tagged(name,data):
    data.update({"author":"Strancice Open World","created":"2026-12-11","revision":"visual-1",
                 "geometry_license":"original project geometry", "asset_id":name,
                 "blender_axes":"+X east/forward, +Y north/left, +Z up",
                 "ue_axes":"+X east/forward, +Y south/right, +Z up"})
    return data


def building(key, inp, folder):
    name=inp["asset"]
    g=Geometry()
    new_scene()
    if len(inp["footprint_en_m"]) != 1 or len(inp["footprint_en_m"][0]) != 1:
        raise ValueError(f"{key}: expected one shell and no inner holes")
    ring=inp["footprint_en_m"][0][0]
    functions={"Station":a.station,"14544661":a.sokol,"14548020":a.town,
               "14545942":lambda s,r:a.school(s,r,inp["anchor_en_bpv_m"])}
    make=functions.get(key,lambda s,r:a.square(s,r,inp["anchor_en_bpv_m"],inp["storeys_ruian"],key))
    attachments,titles,dims=make(g,ring)
    objects=g.build()
    for title in titles:
        objects.append(a.lettering(*title))
    col=Geometry()
    for i,w in enumerate(a.wall_list(col,ring)):
        if w.length>.45:
            # Collision guide tagged explicitly as separate coarse geometry.
            # Door access needs authoring if these guides are used to replace collision.
            w.bar("Reference perimeter collision",w.length/2,1.08,w.length,2.4,-.115,"DarkStone",.23)
    colliders=col.build()
    for obj in colliders:
        obj.hide_render=True
        obj.display_type="WIRE"
        obj.hide_set(True)
    copies=[]
    # Construct detached attachments in isolation, using their original wall geometry.
    for part, fn in attachments:
        old=g.items
        g.items=type(old)(list)
        fn(part)
        pieces=g.build()
        copies.append((part,pieces))
        g.items=old
    folder.mkdir(parents=True,exist_ok=True)
    blend_save(folder/f"{name}.blend")
    fbx(folder/f"{name}.fbx",objects)
    for collider in colliders:
        collider.hide_set(False)
    fbx(folder/f"{name}_CollisionGuide.fbx",colliders)
    for part,pieces in copies:
        fbx(folder/f"{name}_{part}.fbx",pieces)
    data=tagged(name,{**inp,**metrics(objects),"dimension_evidence":dims,
        "parts":[{"file":f"{name}_{part}.fbx",**metrics(pieces)} for part,pieces in copies],
        "blend":f"{name}.blend","fbx":f"{name}.fbx","collision_guide":f"{name}_CollisionGuide.fbx",
        "placement":"absent rotation (local metric easting, northing); actor at anchor_ue_cm",
        "footprint_source":"RÚIAN VFR 2026-11-30; CC BY 4.0",
        "reference_manifest":f"Geo/References/Facade/{key}/references.json",
        "attachment_pivot":"same local origin as the main building",
    })
    write(folder/"asset.json",data)


def small_assets(output):
    for category,names in GROUPS.items():
        folder=output/category
        folder.mkdir(parents=True,exist_ok=True)
        new_scene()
        materials=[]
        for i,name in enumerate(names):
            current=(module(name) if category=="Architecture" else furnishing(name)).build()
            metrics_result=metrics(current)
            fbx(folder/f"{name}.fbx",current)
            materials.append(tagged(name,{**metrics_result,"file":f"{name}.fbx",
                                           "pivot":[0,0,0],
                                           "reference":"local CC BY façade/streets photos described in Geo/References",
                                           "dimension_confidence":"working dimensions derived visually"}))
            collection=bpy.data.collections.new(name)
            bpy.context.scene.collection.children.link(collection)
            for obj in current:
                for c in list(obj.users_collection):
                    c.objects.unlink(obj)
                collection.objects.link(obj)
                obj.location.x=i*4.3
        blend_save(folder/f"Strancice_{category}.blend")
        write(folder/"catalog.json",materials)


def vegetation(output):
    folder=output/"Vegetation"
    folder.mkdir(parents=True,exist_ok=True)
    records=[]
    for name,seed,h,width in (("Broadleaf_Low",585,8.5,6.6),("Broadleaf_Tall",614,13.3,9.0),("GrassClump",0,0,0)):
        variants=[]
        for i in range(1 if name=="GrassClump" else 2):
            new_scene()
            model=grass() if name=="GrassClump" else tree(name,seed,h,width,i)
            meshes=model.build()
            if i==0:
                blend_save(folder/f"{name}.blend")
            out=f"{name}_LOD{i}.fbx"
            fbx(folder/out,meshes)
            variants.append({"file":out,"LOD":i,**metrics(meshes)})
        records.append(tagged(name,{"blend":f"{name}.blend","pivot_blender_m":[0,0,0],
                                    "species":"unresolved broadleaf" if h else "mixed grass, approximate",
                                    "leaf_map":"Assets/Source/Materials/LeafAtlas_ColorAlpha.png" if h else None,
                                    "wind":"UE material WPO for leaf mesh; anchor at base; static in FBX reference",
                                    "variants":variants}))
    write(folder/"catalog.json",records)


def vehicle(output):
    new_scene()
    folder=output/"Vehicles/Lipa_16"
    folder.mkdir(parents=True,exist_ok=True)
    rig,mesh=add_rig()
    blend_save(folder/"Lipa_16.blend")
    fbx(folder/"SK_Lipa_16.fbx",[rig,mesh],skeletal=True)
    write(folder/"asset.json",tagged("Lipa_16",{
        **metrics([mesh]),
        "fbx":"SK_Lipa_16.fbx","blend":"Lipa_16.blend","original_design":True,
        "root":"chassis","blender_axle_direction":[0,1,0],"ue_axle_direction":[0,-1,0],
        "rotation_roles":"roll around local Y axle; front wheels steer around upright Z",
        "wheel_centers_blender_m":WHEEL_CENTERS,
        "wheel_centers_ue_cm":{k:[round(x*100,3),round(-y*100,3),round(z*100,3)]
                               for k,(x,y,z) in WHEEL_CENTERS.items()},
        "wheel_radius_m":RADIUS,"wheel_width_m":WIDTH,"wheelbase_m":2.58,"track_m":[1.58,1.58],
        "chassis_mass_assumption_kg":1230,"chassis_com_ue_cm":[10,0,51],
        "prototype_skeleton_branch":"codex/first-playable",
        "prototype_skeleton_commit":"9dbf688b580c413e93741620a409b538e38f4c18",
        "prototype_source":"Tools/Blender/export_prototype_vehicle.py",
        "cabin":"exterior-only, dark glazing, no interior geometry or first-person eye point",
        "material_metadata":"Assets/Source/Materials/materials.json",
        "reference":"original design, existing source branch dimensions and wheel-axis contract"}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--section",choices=["all","buildings","modules","vegetation","vehicle"],default="all")
    p.add_argument("--output",type=Path,default=SOURCE)
    p.add_argument("--footprints",type=Path,default=ROOT/"Geo/References/Facade/footprints.json")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.section in ("all","buildings"):
        for key,input_record in json.loads(args.footprints.read_text(encoding="utf-8")).items():
            building(key,input_record,args.output/"Landmarks"/key)
    if args.section in ("all","modules"):
        small_assets(args.output)
    if args.section in ("all","vegetation"):
        vegetation(args.output)
    if args.section in ("all","vehicle"):
        vehicle(args.output)
