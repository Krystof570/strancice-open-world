"""Render the actual Blender assets for a side-by-side visual inspection."""
import argparse
from mathutils import Vector
from pathlib import Path
import sys

import bpy

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/"Assets/Source"
CASES={
    "Station_Street":("Landmarks/Station/Strancice_Station.blend",(22.,-30.,11.4),(0,0,3.8),33.5),
    "Station_Platform":("Landmarks/Station/Strancice_Station.blend",(-20.,27.,11.8),(0,0,4.0),33.5),
    "Sokolovna":("Landmarks/14544661/Sokolovna.blend",(12.0,41.,15.2),(3.1,3.2,3.4),47.0),
    "Obecni_Dum":("Landmarks/14548020/Obecni_Dum.blend",(34.,-37.,16.8),(0,0,3.1),51.0),
    "Skola":("Landmarks/14545942/ZS_Emila_Kolbena.blend",(72.,38.,48.),(0,0,5.6),103.),
    "Namesti_Vychod":("Landmarks/26715023/Namesti_Vychod.blend",(-22.,-29.,14.0),(0,0,4.9),32.),
    "Lipa_16":("Vehicles/Lipa_16/Lipa_16.blend",(6.3,-4.6,2.60),(.03,0,.68),5.2),
    "Broadleaf_Tall":("Vegetation/Broadleaf_Tall.blend",(15.2,-25.,12.4),(0,0,7.0),24.7),
    "Mobiliar":("Furniture/Strancice_Furniture.blend",(12.6,-21.5,9.5),(10.75,0,1.04),23.7),
}


def pointing(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def setup(case,path,scale):
    blend,eye,target,width=CASES[case]
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE/blend))
    scene=bpy.context.scene
    bpy.ops.object.camera_add(location=eye)
    camera=bpy.context.object
    pointing(camera,target)
    camera.data.type="ORTHO"
    camera.data.ortho_scale=width
    scene.camera=camera
    bpy.ops.mesh.primitive_plane_add(size=140,location=(0,0,-.045))
    plane=bpy.context.object
    plane.name="Neutral presentation ground (preview only)"
    floor=bpy.data.materials.new("Review ground")
    floor.diffuse_color=(.42,.416,.39,1)
    floor.use_nodes=True
    shader=floor.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=floor.diffuse_color
    shader.inputs["Roughness"].default_value=.79
    plane.data.materials.append(floor)
    world=bpy.data.worlds.new("Review exterior sky")
    world.use_nodes=True
    node=world.node_tree.nodes.get("Background")
    node.inputs["Color"].default_value=(.51,.64,.80,1)
    node.inputs["Strength"].default_value=.42
    scene.world=world
    bpy.ops.object.light_add(type="SUN",location=(10,-16,18))
    sun=bpy.context.object
    pointing(sun,(0,0,0))
    sun.data.energy=2.35
    sun.data.angle=.13
    sun.data.color=(1,.866,.724)
    if case=="Lipa_16":
        for loc,energy,dim,col in [((0,-4,4),290,5,(.90,.96,1)),
                                   ((-3,1.3,2.8),160,4,(1,.94,.87))]:
            bpy.ops.object.light_add(type="AREA",location=loc)
            area=bpy.context.object
            area.data.energy=energy
            area.data.shape="DISK"
            area.data.size=dim
            area.data.color=col
            pointing(area,target)
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=48
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1040
    scene.render.resolution_y=720
    scene.render.resolution_percentage=scale
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=90
    scene.view_settings.view_transform="AgX"
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--case",nargs="*",choices=CASES,default=list(CASES))
    p.add_argument("--scale",type=int,default=80)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True,exist_ok=True)
    for case in args.case:
        setup(case,args.out.resolve()/f"{case}.jpg",args.scale)
