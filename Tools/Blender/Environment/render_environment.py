"""Render the published assets in metric context. Temporary base art stays outside Git."""
import argparse
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import common as c
import infrastructure as street
import vegetation as plants
import vehicles as transport

DISPLAY=(900.,924.,-12.)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_objects(path, at=(0,0,0), include=None, yaw=0.):
    """Append real asset meshes, retaining the relative material image references."""
    prior=set(bpy.data.images)
    with bpy.data.libraries.load(str(path), link=False) as (source, target):
        target.objects=[n for n in source.objects if "collision" not in n.lower() and
                        (include is None or include(n))]
    for img in bpy.data.images:
        if img in prior or img.source!="FILE" or img.packed_file:
            continue
        if img.filepath.startswith("//"):
            img.filepath=str((path.parent / img.filepath[2:]).resolve())
        if img.filepath and not Path(img.filepath).is_file():
            raise FileNotFoundError(f"{path.name}: {img.filepath}")
    rotation=Matrix.Rotation(yaw,3,"Z")
    for obj in target.objects:
        if obj is None or obj.type!="MESH":
            continue
        bpy.context.scene.collection.objects.link(obj)
        obj.location=rotation@obj.location+Vector(at)
        obj.rotation_euler.z+=yaw
    return [obj for obj in target.objects if obj is not None and obj.type=="MESH"]


def stage_gis(inputs):
    c.new_scene()
    scene_anchor=DISPLAY
    obj=c.Geometry()
    for quad in inputs["preview_terrain"]:
        for face in [[quad[0],quad[1],quad[2]],[quad[0],quad[2],quad[3]]]:
            c.draped(obj,"DMR / preview ground",[face],"GrassDark",scene_anchor)
    colors={"Asphalt":"DepotAsphalt","Setts":"WalkPavers","Walk":"WornConcrete","Curb":"KerbEdge","Marking":"ParkingPaint"}
    for record in inputs["preview_surfaces"]:
        c.draped(obj,record["kind"],record["tris"],colors[record["kind"]],scene_anchor)
    obj.build()
    folder=c.OUT/"Infrastructure"
    catalog=read(folder/"asset_catalog.json")
    for record in catalog["fbx"]:
        e,n,z=record["anchor_ue_cm"]
        z=(record["preview_ue_z_cm"] if z is None else z)
        at=c.as_local(e/100,n/100,z/100,scene_anchor)
        load_objects(folder/record["edit_file"],at)
    for entry in catalog["station_candidates"]:
        x,y,_=entry["position_ue_cm"]
        at=c.as_local(x/100,y/100,entry["preview_z_cm"]/100,scene_anchor)
        name=entry["asset"]
        if name=="Station_Footbridge":
            shape=street.station_structure()
        elif name=="Station_Canopy":
            shape=street.station_canopy()
        elif name=="Station_Access_Stair":
            shape=street.station_access()
        elif name=="Station_Catenary":
            shape=street.catenary()
        else:
            shape=street.civic(name)
        for obj in shape.build():
            obj.location=at
            obj.rotation_euler.z=radians(-entry["yaw_ue_deg"])
    for cand in catalog["road_accessory_instances"]:
        normal=Vector((cand["surface_normal_ue"][0],-cand["surface_normal_ue"][1],cand["surface_normal_ue"][2]))
        mat=normal.to_track_quat("Z","Y")
        for obj in street.road_kit(cand["asset"]).build():
            obj.location=c.as_local(*cand["position_m"],scene_anchor)
            obj.rotation_euler=mat.to_euler()
            obj.rotation_euler.z+=radians(-cand["yaw_ue_deg"])
    load_objects(c.OUT/"Residential"/"Circuit_Houses.blend")
    landmark=c.BASE/"Assets/Source/Landmarks"
    for id in ("Station","14544661","14548020","27498506","26715023","26715031"):
        d=landmark/id
        m=read(d/"asset.json")
        x,y,z=[v/100 for v in m["anchor_ue_cm"]]
        load_objects(d/m["blend"],c.as_local(x,y,z,scene_anchor))
    for j,cand in enumerate(inputs["trees"]):
        x,y,z=[v/100 for v in cand["position_ue_cm"]]
        id=cand["model"] if cand["model"] in plants.TREES or cand["model"] in plants.UNDERGROWTH else "Javor_Domed"
        shape=plants.tree(id,1) if id in plants.TREES else plants.plants(id)
        for obj in shape.build():
            obj.location=c.as_local(x,y,z,scene_anchor)
            obj.rotation_euler.z=j*1.17


def studio(which):
    c.new_scene()
    base=c.OUT/"Vehicles"
    if which=="cabin":
        load_objects(base/"Lipa_16_Cabin/Lipa_16_Cabin.blend")
    elif which=="train":
        load_objects(base/"EMU_Vltava/EMU_Vltava_Headcar.blend")
        shape=c.Geometry()
        shape.box("Studio ballast under standing train",(0,0,-.17),(28.40,3.54,.18),"TrackGravel")
        for y in (-.7535,.7535):
            shape.box("Steel rail heads",(0,y,-.033),(28.,.072,.061),"SteelRunning")
        for i in range(-23,24):
            shape.box("Concrete tie",(i*.591,0.,-.092),(.245,2.52,.118),"SleeperConcrete")
        shape.build()
    elif which=="flora":
        load_objects(c.OUT/"Vegetation/Vegetation_Environment.blend")
    g=c.Geometry()
    g.box("Neutral gray presentation floor",(0,0,-.26),(145,145,.10),"SokolGrey")
    g.build()


def driver_view(inputs):
    stage_gis(inputs)
    chassis=Vector(world_cam(911.,970.,-11.40))
    yaw=radians(61)
    shell=c.BASE/"Assets/Source/Vehicles/Lipa_16/Lipa_16.blend"
    for obj in load_objects(shell,chassis,yaw=yaw):
        for slot in obj.material_slots:
            if slot.material.name.startswith("GlassDark"):
                slot.material=c.material("DriverGlass")
    load_objects(c.OUT/"Vehicles/Lipa_16_Cabin/Lipa_16_Cabin.blend",chassis,yaw=yaw)
    forward=Vector((cos(yaw),sin(yaw),0))
    side=Vector((-sin(yaw),cos(yaw),0))
    x,y,z=transport.DRIVER_EYE_B_M
    eye=chassis+forward*x+side*y+Vector((0,0,z))
    return eye,eye+forward*11+side*1.35+Vector((0,0,-.52)),22,None


def look(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def render(out, which, eye, aim, focal, ortho=None):
    s=bpy.context.scene
    bpy.ops.object.camera_add(location=eye)
    s.camera=bpy.context.object
    look(s.camera,aim)
    s.camera.data.clip_start=.035
    s.camera.data.lens=focal
    if ortho:
        s.camera.data.type="ORTHO"
        s.camera.data.ortho_scale=ortho
    bpy.ops.object.light_add(type="SUN",location=(16,-20,29))
    sun=bpy.context.object
    look(sun,(0,0,0))
    sun.data.energy=2.8
    sun.data.angle=.13
    sun.data.color=(1,.902,.791)
    world=bpy.data.worlds.get("Environment Sky") or bpy.data.worlds.new("Environment Sky")
    world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs[0].default_value=(.51,.67,.91,1)
    world.node_tree.nodes.get("Background").inputs[1].default_value=.68
    s.world=world
    if which=="cabin":
        bpy.ops.object.light_add(type="AREA",location=(1,-.8,2.4))
        light=bpy.context.object
        look(light,(0,0,.7))
        light.data.energy=120
        light.data.shape="DISK"
        light.data.size=2.4
    s.render.engine="CYCLES"
    s.cycles.device="CPU"
    s.cycles.samples=48
    s.cycles.use_denoising=False
    s.render.resolution_x=1140
    s.render.resolution_y=720
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="JPEG"
    s.render.image_settings.quality=90
    s.view_settings.view_transform="AgX"
    s.render.filepath=str(out/f"{which}.jpg")
    bpy.ops.render.render(write_still=True)


def world_cam(x,y,z):
    return c.as_local(x,y,z,DISPLAY)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--plan",type=Path,required=True)
    p.add_argument("--case",nargs="*",default=["Pedestrian","Driver","Station","Aerial","cabin","train","flora"])
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True,exist_ok=True)
    catalog={
        "Pedestrian":(world_cam(930.,974.,-9.45),world_cam(914.,946.,-10.45),37,None),
        "Station":(world_cam(902.,856.2,-12.49),world_cam(877.,887.2,-12.24),30,None),
        "Station_Concourse":(world_cam(960.,854.25,-12.42),world_cam(924.,866.2,-11.23),27,None),
        "Aerial":(world_cam(1024,996,135),world_cam(894,938,-10),44,181),
        "cabin":((-.53,-.42,1.395),(.48,.103,.921),24,None),
        "train":((22.,-18.,9.2),(1.2,0.,1.65),42,29.4),
        "flora":((31.,-77.,43.),(30,-11.6,6.3),38,85.5),
    }
    inputs=read(args.plan)
    scene_cases={"Pedestrian","Station","Station_Concourse","Aerial"}
    if set(args.case)&scene_cases:
        stage_gis(inputs)
        for case in args.case:
            if case in scene_cases:
                render(args.out.resolve(),case,*catalog[case])
    for case in args.case:
        if case=="Driver":
            render(args.out.resolve(),case,*driver_view(inputs))
        elif case not in scene_cases:
            studio(case)
            render(args.out.resolve(),case,*catalog[case])
