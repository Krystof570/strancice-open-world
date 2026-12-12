"""Export the staged visual environment, keeping Unreal collision and game code untouched."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import common as c
import infrastructure as street
import residential as homes
import vehicles as transport
import vegetation as plants

OUT=c.OUT
EXPECTED_GROUPS=("Infrastructure","Residential","Vegetation","Vehicles")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_set(folder, matches, lib, role):
    c.new_scene()
    folder.mkdir(parents=True,exist_ok=True)
    records=[]
    for i,(name,shape) in enumerate(matches):
        objects=shape.build()
        if not objects:
            raise ValueError(f"{name}: model contains no meshes")
        path=folder/f"{name}.fbx"
        c.fbx(path,objects)
        records.append(c.part_catalog(path,objects,role,object_id=name,pivot_local_m=[0,0,0],
                                      collision="disabled in staging"))
        c.move_to_collection(name,objects,((i%5)*7.0,-(i//5)*8.0,0))
    c.save_blend(folder/f"{lib}.blend")
    return records


def model_single(folder,name,geometry,role,**extra):
    c.new_scene()
    folder.mkdir(parents=True,exist_ok=True)
    objs=geometry.build()
    fbx=folder/f"{name}.fbx"
    c.fbx(fbx,objs)
    c.save_blend(folder/f"{name}.blend")
    return c.part_catalog(fbx,objs,role,edit_file=f"{name}.blend",**extra)


def infrastructure(plan):
    folder=OUT/"Infrastructure"
    a=[100*x for x in plan["roads"]["road_origin_m"]]
    roads=model_single(folder,"Centre_Road_Visual",street.source_road(plan["roads"]),"road artwork",
                       anchor_ue_cm=a,collision=False,covers="art layers only")
    previewz=plan["rail"]["preview_ue_z_cm"]
    shared=[100*x for x in plan["rail"]["rail_origin_xy_m"]]
    run,tracks=street.rails(plan["rail"])
    rail=model_single(folder,"Station_Track",run,"station track study",
                      anchor_ue_cm=shared+[None],preview_ue_z_cm=previewz,collision=False,tracks=tracks)
    platform,platforms=street.platforms(plan["rail"])
    deck=model_single(folder,"Station_Platform",platform,"station platform study",
                      anchor_ue_cm=shared+[None],preview_ue_z_cm=previewz,collision=False,platforms=platforms)
    kit=[
        *((name,street.road_kit(name)) for name in street.ROAD_KIT),
        *((name,street.civic(name)) for name in street.CIVIC_KIT),
        ("Station_Footbridge",street.station_structure()),
        ("Station_Canopy",street.station_canopy()),
        ("Station_Access_Stair",street.station_access()),
        ("Station_Catenary",street.catenary()),
    ]
    furniture=write_set(folder/"Kit",kit,"Street_Station_Kit","instancing prototype")
    road_labels=street.ROAD_KIT|street.CIVIC_KIT
    templates={v["object_id"]:v for v in furniture}
    for id,meaning in road_labels.items():
        templates[id]["description"]=meaning
    # These are preview candidates. Planned location is horizontal only until a height survey.
    anchors=[
        ("Station_Footbridge",906.6,861.2,.0,0.),
        ("Station_Canopy",966.5,855.6,.68,2.9),
        ("Station_Catenary",905.6,866.4,0.,0.),
        ("Station_Access_Stair",902.4,879.6,.15,-43.),
        ("Rail_Seat_ThreeBay",872.9,870.52,.88,2.1),
        ("Rail_Seat_ThreeBay",946.9,858.4,.74,1.4),
        ("Rail_Clock_Dual",898.9,870.52,.87,2.1),
        ("Civic_Light_Twin",927.6,871.03,.82,1.4),
        ("Civic_Light_Twin",953.3,856.2,.70,2.0),
        ("Civic_Waste_Container",898.03,871.70,.89,2.1),
        ("Platform_PicketRail",876.0,879.0,.04,2.7),
    ]
    draft=[{"asset":name,"position_ue_cm":[100*x,100*y,None],"preview_z_cm":previewz+100*z,
            "yaw_ue_deg":yaw,"verification":"conditional; approximate plan based on photo and GIS"}
           for name,x,y,z,yaw in anchors]
    return {"fbx":[roads,rail,deck],"kit":furniture,"kit_edit_file":"Kit/Street_Station_Kit.blend",
            "road_accessory_instances":plan["roads"]["objects"],"station_candidates":draft,
            "parent_tin_sha256":plan["parent_tin_sha256"],"route_qa":plan["route_qa"],
            "has_new_physical_collision":False}


def residential(plan):
    c.new_scene()
    folder=OUT/"Residential"
    folder.mkdir(parents=True,exist_ok=True)
    result=[]
    display=(900,924,-12)
    for row in plan["houses"]:
        graphic,detail=homes.build(row)
        objects=graphic.build()
        name=f"{row['id'].partition('_')[0]}_{row['type']}"
        path=folder/f"House_{name}.fbx"
        c.fbx(path,objects)
        point=row["anchor_m"]
        result.append(c.part_catalog(path,objects,role="replacement render mesh",
                                     anchor_ue_cm=[round(x*100,3) for x in point],
                                     **{k:row[k] for k in ("id","type","floor_count_file","plan_area_m2",
                                                           "distance_to_test_loop_m","source","height_est_m",
                                                           "roof_type_status")},
                                     pivot_local_m=[0,0,0],visual_details=detail,collision=False))
        c.move_to_collection(name,objects,c.as_local(*point,display))
    c.save_blend(folder/"Circuit_Houses.blend")
    return {"houses":result,"edit_file":"Circuit_Houses.blend","edit_origin_ue_cm":[v*100 for v in display]}


def vegetation():
    c.new_scene()
    folder=OUT/"Vegetation"
    folder.mkdir(parents=True,exist_ok=True)
    result=[]
    for i,(id,spec) in enumerate(plants.TREES.items()):
        hi,low=[plants.tree(id,n).build() for n in (0,1)]
        for n,objs in enumerate((hi,low)):
            path=folder/f"{id}_LOD{n}.fbx"
            c.fbx(path,objs)
            result.append(c.part_catalog(path,objs,role="species appearance model",
                                         type=id,lod=n,pivot_local_m=[0,0,0],species=spec[-1],
                                         identified_in_field=False,foliage="curved polygon leaves or needle sprays"))
        c.move_to_collection(id,hi,((i%4)*19, -(i//4)*17,0))
        for obj in low:
            bpy.data.objects.remove(obj,do_unlink=True)
    for i,id in enumerate(plants.UNDERGROWTH):
        objs=plants.plants(id).build()
        path=folder/f"{id}.fbx"
        c.fbx(path,objs)
        result.append(c.part_catalog(path,objs,role="undergrowth and ground props",
                                     pivot_local_m=[0,0,0],type=id,lod=0))
        c.move_to_collection(id,objs,(i*4.4,-32.,0.))
    c.save_blend(folder/"Vegetation_Environment.blend")
    return {"types":result,"edit_file":"Vegetation_Environment.blend",
            "pcg":"Scatter on authored ground masks; preserve confirmed points; two-sided foliage and instancing",
            "pcg_suggested_scale":[0.72,1.14]}


def collection_kit(folder, name, bulk, parts, factory, *, cabin):
    c.new_scene()
    folder.mkdir(parents=True,exist_ok=True)
    catalog=[]
    objects=bulk.build()
    primary=folder/f"{name}.fbx"
    c.fbx(primary,objects)
    catalog.append(c.part_catalog(primary,objects,role="cabin shell" if cabin else "body shell",
                                  pivot_blender_m=[0,0,0],pivot_ue_cm=[0,0,0]))
    c.move_to_collection("Fixed shell",objects)
    for id,p in parts.items():
        if id=="Headcar":
            continue
        p=Vector(p)
        objset=factory(id).build()
        path=folder/f"{id}.fbx"
        c.fbx(path,objset)
        catalog.append(c.part_catalog(path,objset,role="independent art part",
                                      pivot_blender_m=list(p),pivot_ue_cm=[100*p.x,-100*p.y,100*p.z]))
        c.move_to_collection(id,objset,p)
    if cabin:
        c.material("DriverGlass").use_fake_user=True
    c.save_blend(folder/f"{name}.blend")
    return catalog


def vehicles():
    folder=OUT/"Vehicles"
    car=collection_kit(folder/"Lipa_16_Cabin","Lipa_16_Cabin",transport.cabin_shell(),transport.CABIN_PIVOTS,
                       transport.cabin_component,cabin=True)
    rail=collection_kit(folder/"EMU_Vltava","EMU_Vltava_Headcar",transport.train_shell(),transport.TRAIN_PIVOTS,
                        transport.rail_component,cabin=False)
    x,y,z=transport.DRIVER_EYE_B_M
    return {"cabin":{"parts":car,"folder":"Lipa_16_Cabin",
                     "edit_file":"Lipa_16_Cabin.blend","eye_blender_m":[x,y,z],
                     "eye_ue_cm":[100*x,-100*y,100*z],"eye_forward_ue":[1.,0.,0.],
                     "glass":"DriverGlass is saved in the .blend. Replace GlassDark on the existing exterior with a UE thin translucent material; IOR 1.48 in Blender.",
                     "shell_and_suspension":"existing original model; use static components on chassis"},
            "train":{"parts":rail,"folder":"EMU_Vltava","edit_file":"EMU_Vltava_Headcar.blend",
                     "description":"original fictitious visual headcar, unpowered static component kit",
                     "gauge_m":1.435,"animated":False,"base_origin":"track plane; wheel pivots above rail"}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan",type=Path,required=True)
    parser.add_argument("--section",choices=("all",*EXPECTED_GROUPS),default="all")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    plan=read(args.plan)
    tasks={"Infrastructure":lambda:infrastructure(plan),"Residential":lambda:residential(plan),
           "Vegetation":vegetation,"Vehicles":vehicles}
    for group,run in tasks.items():
        if args.section in ("all",group):
            catalog=run()
            c.dump(OUT/group/"asset_catalog.json",catalog)
            print(f"PASS exported {group}")


if __name__=="__main__":
    main()
