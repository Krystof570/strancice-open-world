"""Metric utility and shared material bindings for the environmental assets."""
import json
from math import ceil, hypot
from pathlib import Path
from os import environ
from os.path import relpath
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"Assets/Source/Environment"
BASE=Path(environ.get("STRANCICE_VISUAL_BASE",ROOT))
sys.path.insert(0,str(BASE/"Tools/Blender/Visual"))
import mesh as original

Geometry=original.Geometry
select=original.select
fbx=original.fbx
new_scene=original.new_scene
old_material=original.material
original.SOURCE=ROOT/"Assets/Source"

PAINT={
    "DepotAsphalt":("#5c5b55",.82,0,"DepotAsphalt",1.),
    "RepairDark":("#3b3c39",.89,0,"DepotAsphalt",.72),
    "RepairFaded":("#737069",.86,0,"DepotAsphalt",.60),
    "SealedCrack":("#252420",.55,0,None,0),
    "ZebraPaint":("#e1dfce",.72,0,"DepotAsphalt",.75),
    "ParkingPaint":("#d7d2be",.77,0,"DepotAsphalt",.88),
    "WornConcrete":("#aca39a",.78,0,"WornConcrete",.74),
    "KerbEdge":("#b2ad9d",.86,0,"WornConcrete",.64),
    "TrackGravel":("#9b8874",.91,0,"TrackGravel",.95),
    "SleeperConcrete":("#a59a7d",.86,0,"WornConcrete",.66),
    "SteelRunning":("#9c9b99",.25,.84,None,0),
    "SteelRust":("#77563d",.57,.58,None,0),
    "RollIron":("#55514b",.73,.65,None,0),
    "Galvanized":("#999c9b",.39,.67,None,0),
    "RailGreenGrey":("#565b52",.68,.22,None,0),
    "BallastDark":("#5e5147",.91,0,"TrackGravel",.72),
    "TactileYellow":("#c7a841",.80,0,"WornConcrete",.31),
    "GrassVerge":("#647452",.93,0,None,0),
    "GrassDark":("#475340",.93,0,None,0),
    "TreeBark":("#8e8176",.86,0,"TreeBark",.60),
    "LightBark":("#a4a295",.86,0,"TreeBark",.29),
    "PineBark":("#766957",.89,0,"TreeBark",.62),
    "NeedleGreen":("#4e6050",.86,0,None,0),
    "LeafDeep":("#435838",.87,0,None,0),
    "LeafLime":("#6a784d",.88,0,None,0),
    "LeafGold":("#8a7049",.81,0,None,0),
    "SoilWarm":("#69604c",.92,0,"TrackGravel",.28),
    "Upholstery":("#403d3a",.92,0,None,0),
    "CabinPolymer":("#373938",.68,0,None,0),
    "CabinStitch":("#9a8f7a",.81,0,None,0),
    "DriverGlass":("#aebfc2",.10,0,None,0),
    "IndicatorBlue":("#294a66",.45,.05,None,0),
    "RailWhite":("#deddd1",.58,0,None,0),
    "RailBlue":("#427481",.42,.34,None,0),
}
TILE={"WalkPavers":2.05,"DrivewayPavers":2.05,"PlatformPavers":2.05}
texture_metadata=OUT/"Materials/materials.json"
if texture_metadata.is_file():
    TILE.update({name: round(values["meters_per_repeat"][0], 4)
                 for name, values in json.loads(texture_metadata.read_text(encoding="utf-8")).items()})
SHARED={"WalkPavers":"Concrete","DrivewayPavers":"Concrete","PlatformPavers":"Concrete"}


def material(name):
    if (m:=bpy.data.materials.get(name)) is not None:
        return m
    if name in SHARED:
        source=old_material(SHARED[name])
        m=source.copy();m.name=name
        return m
    if name not in PAINT:
        return old_material(name)
    color,rough,metal,pattern,weight=PAINT[name]
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=original.linear_hex(color)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=mat.diffuse_color
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    if name=="DriverGlass":
        bs.inputs["IOR"].default_value=1.48
        mat.diffuse_color=(*mat.diffuse_color[:3],.22)
        # Thin glazing for single-surface windshield meshes. Real glass thickness is not modelled.
        clear=nodes.new("ShaderNodeBsdfTransparent")
        clear.inputs[0].default_value=(.94,.97,.99,1)
        facing=nodes.new("ShaderNodeLayerWeight")
        power=nodes.new("ShaderNodeMath")
        power.operation="POWER"
        power.inputs[1].default_value=5.
        reflect=nodes.new("ShaderNodeMath")
        reflect.operation="MULTIPLY_ADD"
        reflect.inputs[1].default_value=.96
        reflect.inputs[2].default_value=.04
        mix=nodes.new("ShaderNodeMixShader")
        links.new(facing.outputs["Facing"],power.inputs[0])
        links.new(power.outputs[0],reflect.inputs[0])
        links.new(reflect.outputs[0],mix.inputs[0])
        links.new(clear.outputs[0],mix.inputs[1])
        links.new(bs.outputs[0],mix.inputs[2])
        links.new(mix.outputs[0],nodes.get("Material Output").inputs["Surface"])
    if name=="ZebraPaint":
        bs.inputs["Coat Roughness"].default_value=.60
    if pattern:
        texdir=OUT/"Materials"
        im=original.texture(nodes,texdir/f"{pattern}_Color.png")
        blend=nodes.new("ShaderNodeMixRGB")
        blend.blend_type="MULTIPLY"
        blend.inputs[0].default_value=weight
        # The color is a shader parameter. Photoalbedo is not tinted twice.
        blend.inputs[1].default_value=(.82,.81,.76,1) if name==pattern else mat.diffuse_color
        links.new(im.outputs["Color"],blend.inputs[2])
        links.new(blend.outputs[0],bs.inputs["Base Color"])
        normal_image=original.texture(nodes,texdir/f"{pattern}_NormalGL.png",True)
        normal=nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value=.36 if name.endswith("Paint") else .82
        links.new(normal_image.outputs["Color"],normal.inputs["Color"])
        links.new(normal.outputs[0],bs.inputs["Normal"])
        gloss=original.texture(nodes,texdir/f"{pattern}_Roughness.png",True)
        links.new(gloss.outputs["Color"],bs.inputs["Roughness"])
        if name in {"ZebraPaint","ParkingPaint"}:
            # Very small surface wear mottles the painted overlay, without changing its outline.
            base=mat.diffuse_color
            noise=nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=128
            uv=nodes.new("ShaderNodeTexCoord")
            links.new(uv.outputs["UV"],noise.inputs["Vector"])
            m=nodes.new("ShaderNodeMixRGB")
            m.inputs[1].default_value=base
            m.inputs[2].default_value=tuple(u*.77 if i<3 else u for i,u in enumerate(base))
            links.new(noise.outputs["Fac"],m.inputs[0])
            links.new(m.outputs[0],bs.inputs["Base Color"])
    elif name.startswith("Grass") or name=="Upholstery":
        n=nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value=66. if name=="Upholstery" else 125.
        bump=nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.28
        bump.inputs["Distance"].default_value=.017 if name=="Upholstery" else .042
        links.new(n.outputs["Fac"],bump.inputs["Height"])
        links.new(bump.outputs["Normal"],bs.inputs["Normal"])
        m=nodes.new("ShaderNodeMixRGB")
        m.inputs[1].default_value=mat.diffuse_color
        m.inputs[2].default_value=tuple(u*.54 if i<3 else u for i,u in enumerate(mat.diffuse_color))
        links.new(n.outputs["Fac"],m.inputs[0])
        links.new(m.outputs[0],bs.inputs["Base Color"])
    return mat


original.material=material


def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def as_local(x,y,z,anchor):
    return (x-anchor[0],anchor[1]-y,z-anchor[2])


def triangle_uv(name, points):
    if name in SHARED:
        period=2.05
    else:
        pattern=PAINT.get(name,(None,None,None,None))[3]
        period=TILE.get(pattern,1.)
    return [(x/period,-y/period) for x,y,_ in points]


def draped(geometry, group, tris, mat, origin):
    for tri in tris:
        vertex=[as_local(*p,origin) for p in tri]
        geometry.face(group,vertex[::-1],mat,triangle_uv(mat,tri)[::-1])


def section_sample(data, gap):
    lengths=[0.]
    for p,q in zip(data,data[1:]):
        lengths.append(lengths[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    a=np.asarray(data)
    ds=np.linspace(0,lengths[-1],1+max(1,ceil(lengths[-1]/gap)))
    m=np.stack([np.interp(ds,lengths,a[:,i]) for i in range(3)],axis=1)
    return [Vector(v) for v in m]


def ribbon(g,group,samples,cross,mat,faces=None):
    """Sweep a lateral/vertical cross-section along a metric polyline."""
    slices=[]
    for i,point in enumerate(samples):
        a,b=samples[max(i-1,0)],samples[min(i+1,len(samples)-1)]
        forward=(b-a).normalized()
        side=Vector((-forward.y,forward.x,0)).normalized()
        slices.append([point+side*y+Vector((0,0,z)) for y,z in cross])
    distance=0.0
    for i,(before,after) in enumerate(zip(slices,slices[1:])):
        step=(samples[i+1]-samples[i]).length
        for j in range(len(cross)-1):
            if faces is None or j in faces:
                pts=[before[j+1],before[j],after[j],after[j+1]]
                g.face(group,pts,mat,[(distance,cross[j+1][0]),(distance,cross[j][0]),
                        (distance+step,cross[j][0]),(distance+step,cross[j+1][0])])
        distance+=step


def object_metrics(objset):
    positions=[]
    triangles=0
    names=set()
    for obj in objset:
        if obj.type!="MESH":
            continue
        obj.data.calc_loop_triangles()
        triangles+=len(obj.data.loop_triangles)
        names.update(m.name for m in obj.data.materials)
        positions.extend(tuple(obj.matrix_world @ v.co) for v in obj.data.vertices)
    p=np.asarray(positions)
    return {"bounds_blender_m":[p.min(axis=0).round(5).tolist(),p.max(axis=0).round(5).tolist()],
            "triangles":triangles,"vertices":len(p),"materials":sorted(names),
            "objects":[obj.name for obj in objset]}


def save_blend(path):
    bpy.context.preferences.filepaths.save_version=0
    for image in bpy.data.images:
        if image.source=="FILE" and image.filepath and not image.filepath.startswith("//"):
            image.filepath="//"+Path(relpath(image.filepath,path.parent)).as_posix()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=False,compress=True)


def part_catalog(path, objects, role, **meta):
    return {"file":path.name,"role":role,**meta,**object_metrics(objects)}


def move_to_collection(name, objects, location=None):
    collection=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    for obj in objects:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
        if location is not None:
            obj.location=location
    return collection


def local_bounds_to_ue(bounds):
    low,high=bounds
    return [[round(low[0]*100,3),round(-high[1]*100,3),round(low[2]*100,3)],
            [round(high[0]*100,3),round(-low[1]*100,3),round(high[2]*100,3)]]
