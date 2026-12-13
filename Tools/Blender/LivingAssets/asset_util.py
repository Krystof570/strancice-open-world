"""Shared PBR, measured mesh construction, export and studio lighting."""
from math import cos, sin, tau
import math
from os.path import relpath
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "Assets/Source/LivingWorld"
sys.path.insert(0, str(HERE.parent/"Environment"))
import common
import mesh as original

Geometry = original.Geometry
FALLBACK = common.material
TINTS = {"forest":"#406c54","ink":"#314c67","champagne":"#b9a17c","maroon":"#8a3337",
         "silver":"#9dabad","cream":"#d7d2c4","graphite":"#474c51","yellow":"#d2a534"}
FINISH = {
    "PaintBlue":("#406c54", .265, .60, "Clearcoat", .32),
    "Trim":("#171e20", .54, .02, "Polymer", .0),
    "Tire":("#232424", .76, .0, "Tire", .0),
    "Fabric":("#3d4245", .69, .0, "Textile", .0),
    "FabricTrim":("#656668", .72, .0, "Textile", .0),
    "Leather":("#222526", .61, .0, "Polymer", .0),
    "Aluminum":("#a1a8ad", .3, .88, None, .0),
    "BrakeDisc":("#555b60", .44, .75, None, .0),
    "ChassisDark":("#101414", .63, .02, None, .0),
    "GlassDark":("#7f9ba9", .14, .0, None, .0),
    "Headlight":("#d7eef8", .19, .23, None, .0),
    "Taillight":("#c82b39", .23, .14, None, .0),
    "Amber":("#e7a734", .25, .1, None, .0),
    "Plate":("#e5e3d3", .34, .0, None, .0),
    "PlateBlue":("#294984", .35, .02, None, .0),
    "Letters":("#11191b", .55, .0, None, .0),
    "Display":("#172731", .30, .1, None, .0),
    "Readout":("#73b5b4", .36, 0, None, .0),
    "StudioFloor":("#303839", .50, .0, None, .0),
}
PAINT = "forest"


def tex(nodes, channels, channel):
    path = OUT / "Materials" / f"{channels}_{channel}.png"
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = "sRGB" if channel=="Color" else "Non-Color"
    tex_node = nodes.new("ShaderNodeTexImage")
    tex_node.image = im
    return tex_node


def material(name):
    if (m := bpy.data.materials.get(name)) is not None:
        return m
    if name not in FINISH:
        return FALLBACK(name)
    color, roughness, metallic, mapped, coat = FINISH[name]
    if name == "PaintBlue":
        color = TINTS[PAINT]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = original.linear_hex(color)
    nodes = m.node_tree.nodes
    links = m.node_tree.links
    bs = nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = m.diffuse_color
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Coat Roughness"].default_value = .18
    if mapped:
        color_map = tex(nodes, mapped, "Color")
        color_mix = nodes.new("ShaderNodeMixRGB")
        color_mix.blend_type = "MULTIPLY"
        color_mix.inputs[0].default_value = .75
        color_mix.inputs[1].default_value = m.diffuse_color
        links.new(color_map.outputs[0],color_mix.inputs[2])
        links.new(color_mix.outputs[0], bs.inputs["Base Color"])
        links.new(tex(nodes,mapped,"Roughness").outputs[0],bs.inputs["Roughness"])
        normal = nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = .42 if name == "PaintBlue" else .62
        links.new(tex(nodes,mapped,"NormalGL").outputs[0],normal.inputs["Color"])
        links.new(normal.outputs[0],bs.inputs["Normal"])
    if name == "GlassDark":
        m.surface_render_method = "DITHERED"
        clear = nodes.new("ShaderNodeBsdfTransparent")
        clear.inputs[0].default_value = (.86,.91,.94,1)
        fresnel = nodes.new("ShaderNodeFresnel")
        fresnel.inputs[0].default_value = 1.48
        blend = nodes.new("ShaderNodeMixShader")
        links.new(fresnel.outputs[0], blend.inputs[0])
        links.new(clear.outputs[0], blend.inputs[1])
        links.new(bs.outputs[0], blend.inputs[2])
        links.new(blend.outputs[0], nodes.get("Material Output").inputs["Surface"])
    if name in {"Headlight","Taillight","Amber","Readout"}:
        bs.inputs["Emission Color"].default_value = m.diffuse_color
        bs.inputs["Emission Strength"].default_value = {"Headlight":.23,"Taillight":.28,"Amber":.20,"Readout":.35}[name]
    return m


def start(paint="forest"):
    global PAINT
    PAINT=paint
    scene=original.new_scene()
    original.material=material
    return scene


def strip(g, name, rings, mat, reverse=False, smooth=True):
    for row_index, (a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(a)-1):
            face=(a[j],b[j],b[j+1],a[j+1])
            uv=((row_index*.13,j*.13),((row_index+1)*.13,j*.13),((row_index+1)*.13,(j+1)*.13),(row_index*.13,(j+1)*.13))
            g.face(name,face[::-1] if reverse else face,mat,uv[::-1] if reverse else uv,smooth=smooth)


def capsule(g,name,center,size,mat,n=24):
    ax,ay,az=(v*.5 for v in size)
    x,y,z=center
    rings=[]
    for f, r in ((-.50,.65),(-.38,.94),(-.12,1),(.26,.97),(.47,.80),(.50,.62)):
        rings.append([(x + ax*r*cos(tau*i/n),y+ay*r*sin(tau*i/n),z+2*az*f) for i in range(n+1)])
    strip(g,name,rings,mat,reverse=True)
    g.face(name,rings[0][-2::-1],mat)
    g.face(name,rings[-1][:-1],mat)


def face_panel(g,name,face,mat,normal,depth=.014,border=.009):
    """Rounded highlight bevel made of a recessed rim, bevel rings and a face."""
    verts=[Vector(p) for p in face]
    normal=Vector(normal).normalized()
    if (verts[1]-verts[0]).cross(verts[2]-verts[0]).dot(normal)<0:
        verts.reverse()
    # Chamfer each control corner before creating a shallow bevel.
    ring=[]
    for i,p in enumerate(verts):
        ring.extend((p.lerp(verts[i-1],.11),p.lerp(verts[(i+1)%len(verts)],.11)))
    center=sum(ring,Vector())/len(ring)
    inner=[p+(center-p).normalized()*min(border,(center-p).length*.18)+normal*depth for p in ring]
    rings=[ring+[ring[0]],inner+[inner[0]]]
    strip(g,name,rings,mat,reverse=True,smooth=False)
    g.face(name, inner,mat)


def label(g,name,body,loc,normal,width,mat):
    """Convert built-in glyph outlines into the target object's mesh geometry."""
    curve=bpy.data.curves.new("Label","FONT")
    curve.body=body
    curve.align_x="CENTER"
    curve.align_y="CENTER"
    curve.size=1
    obj=bpy.data.objects.new("TempLabel",curve)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    eval_obj=obj.evaluated_get(deps)
    me=eval_obj.to_mesh()
    scale=width/max(v.co.x for v in me.vertices) / 2
    rotation=Vector(normal).to_track_quat("Z","Y")
    for p in me.polygons:
        g.face(name,[Vector(loc)+rotation@(me.vertices[i].co*scale) for i in p.vertices],mat)
    eval_obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(curve)


def export(path, objects, *, skeletal=False, morphs=False, animation=False, all_actions=False):
    original.select(objects)
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
        object_types={"ARMATURE","MESH"} if skeletal else {"MESH"},
        axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        use_mesh_modifiers=not morphs, use_triangles=True, mesh_smooth_type="FACE",
        primary_bone_axis="Y", secondary_bone_axis="X", add_leaf_bones=False, bake_anim=animation,
        bake_anim_use_all_actions=all_actions, bake_anim_use_nla_strips=False, path_mode="RELATIVE",
        use_custom_props=True)


def save(path):
    bpy.context.preferences.filepaths.save_version=0
    for image in bpy.data.images:
        if image.source=="FILE" and image.filepath and not image.filepath.startswith("//"):
            image.filepath="//"+Path(relpath(image.filepath,path.parent)).as_posix()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False, compress=True)


def stage(length, views=None, samples=36):
    sc=bpy.context.scene
    background=bpy.data.worlds.new("Soft overcast")
    background.use_nodes=True
    background.node_tree.nodes["Background"].inputs[0].default_value=(.24,.32,.4,1)
    background.node_tree.nodes["Background"].inputs[1].default_value=.44
    sc.world=background
    lights=bpy.data.collections.new("Studio · preview only")
    sc.collection.children.link(lights)
    def light(name,color,power,at,aim,sx,sy):
        d=bpy.data.lights.new(name,"AREA")
        d.shape="RECTANGLE"
        d.size=sx
        d.size_y=sy
        d.energy=power
        d.color=color
        o=bpy.data.objects.new(name,d)
        lights.objects.link(o)
        o.location=at
        o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
    factor=max(1,length/4)
    light("Key softbox",(1,.933,.79),1400*factor,(3,1.8*factor,4.6*factor),(.3,0,.7),5.5*factor,2.4)
    light("Front strip",(.71,.84,1),920*factor,(5.1*factor,-2.6,2.35*factor),(0,0,.58),2.6,1.3)
    light("Rim softbox",(1,.89,.73),1750*factor,(-4.3*factor,1.8,3.8*factor),(0,0,.7),3.7*factor,1.2)
    light("Fill strip",(.78,.89,1),1080*factor,(-2,-4*factor,2.7*factor),(0,0,.55),4.3*factor,1.5)
    g=Geometry()
    g.box("Studio floor",(0,0,-.045),(160,160,.08),"StudioFloor")
    for obj in g.build():
        for ancestor in list(obj.users_collection):
            ancestor.objects.unlink(obj)
        lights.objects.link(obj)
    if views is None:
        views=[("Front",(6.3,4.6,2.5),(.05,0,.69),54),
               ("Rear",(-5.65,-4.75,2.42),(-.1,0,.69),53)]
    for name,position,aim,focal in views:
        camera=bpy.data.cameras.new(name)
        camera.lens=focal
        camera.clip_end=220
        node=bpy.data.objects.new(name,camera)
        lights.objects.link(node)
        node.location=position
        node.rotation_euler=(Vector(aim)-node.location).to_track_quat("-Z","Y").to_euler()
        if sc.camera is None:
            sc.camera=node
    sc.render.engine="CYCLES"
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.adaptive_threshold=.035
    sc.cycles.transparent_max_bounces=12
    sc.render.resolution_x=1120
    sc.render.resolution_y=700
    sc.render.image_settings.file_format="JPEG"
    sc.render.image_settings.quality=93
    sc.view_settings.view_transform="AgX"
    sc.render.resolution_percentage=100
    return lights


def render(name,path):
    sc=bpy.context.scene
    sc.camera=bpy.data.objects[name]
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
