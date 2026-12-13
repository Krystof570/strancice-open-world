"""Compose V0.7 visual materials and LOD0 collections over the geographic reference."""
import re

import bpy
from mathutils import Vector

import world_base as c
from build_streetscape import wall_material


def surface(key, variant, tint, rough=None):
    name=f"V07_{key}_{variant}_{tint.removeprefix('#')}"
    if material:=bpy.data.materials.get(name):
        return material
    folder=c.ART/"Materials"
    scale=c.read(folder/"surfaces.json")[key]["meters_per_tile"]
    material=bpy.data.materials.new(name)
    material.use_nodes=True
    material.diffuse_color=c.u.original.linear_hex(tint)
    nodes=material.node_tree.nodes
    links=material.node_tree.links
    bs=nodes.get("Principled BSDF")
    geom=nodes.new("ShaderNodeNewGeometry")
    mapping=nodes.new("ShaderNodeVectorMath")
    mapping.operation="SCALE"
    mapping.inputs["Scale"].default_value=1/scale
    links.new(geom.outputs["Position"],mapping.inputs[0])
    maps={}
    for channel in ("Color","Roughness","NormalGL"):
        n=nodes.new("ShaderNodeTexImage")
        n.image=bpy.data.images.load(str(folder/f"{key}_{channel}.png"),check_existing=True)
        n.image.colorspace_settings.name="sRGB" if channel=="Color" else "Non-Color"
        n.projection="BOX"
        n.projection_blend=.28
        links.new(mapping.outputs[0],n.inputs["Vector"])
        maps[channel]=n
    project_color=nodes.new("ShaderNodeMixRGB")
    project_color.blend_type="MULTIPLY" if key in {"Asphalt","Sidewalk","RailGravel","Grass"} else "MIX"
    project_color.inputs[0].default_value=.82 if project_color.blend_type=="MULTIPLY" else .45
    links.new(maps["Color"].outputs[0],project_color.inputs[1])
    project_color.inputs[2].default_value=material.diffuse_color
    links.new(project_color.outputs[0],bs.inputs["Base Color"])
    if rough is None:
        links.new(maps["Roughness"].outputs[0],bs.inputs["Roughness"])
    else:
        bs.inputs["Roughness"].default_value=rough
    # World-space box projection is shared by terrain, walls and sloped roofs.
    # A height derivative keeps their normals local to the actual polygon.
    height=nodes.new("ShaderNodeSeparateColor")
    links.new(maps["NormalGL"].outputs[0],height.inputs[0])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.24 if rough else .38
    bump.inputs["Distance"].default_value=.008
    links.new(height.outputs["Red"],bump.inputs["Height"])
    links.new(bump.outputs[0],bs.inputs["Normal"])
    return material


def replace(obj, material):
    if not obj.data.materials:
        obj.data.materials.append(material)
    else:
        for i in range(len(obj.data.materials)):
            obj.material_slots[i].link="OBJECT"
            obj.material_slots[i].material=material


def facade_materials(facades, variant):
    walls={}
    roofs={}
    shades={"RoofRust":"#904738","RoofSlate":"#535251","RoofMetalDark":"#545d60"}
    for kind in set(x["wall"] for x in facades.values()):
        from build_streetscape import COLOURS
        walls[kind]=surface("Plaster",variant,COLOURS[kind])
    for kind,tint in shades.items():
        key="RoofMetal" if kind=="RoofMetalDark" else "RoofCeramic"
        roofs[kind]=surface(key,variant,"#aeb4b6" if variant=="Winter" else tint)
    for obj in bpy.context.scene.objects:
        match=re.fullmatch(r"RÚIAN ([^ ]+) · ([^.]+)(?:\.\d+)?",obj.name)
        if not match:
            continue
        key,part=match.groups()
        data=facades.get(key)
        if not data:
            continue
        if part=="Walls":
            replace(obj,walls[data["wall"]])
        elif part=="Roof":
            replace(obj,roofs[data["roof"]])
        elif data["original_frames"] and part in {"Frames","Window glass","Sills"}:
            obj.hide_render=True


def environmental_materials(variant):
    asphalt=surface("Asphalt",variant,"#868b8f" if variant=="Rain" else "#e1dddb",.25 if variant=="Rain" else None)
    pavement=surface("Sidewalk",variant,"#bdb9ac",.38 if variant=="Rain" else None)
    gravel=surface("RailGravel",variant,"#c0b9a6")
    winter="#ffffff" if variant!="Winter" else "#e7f2ef"
    grass=surface("Grass",variant,winter)
    if variant=="Winter":
        shade=grass.node_tree.nodes.get("Mix")
        if shade:
            shade.blend_type="MIX"
            shade.inputs[0].default_value=.79
    for obj in bpy.context.scene.objects:
        if obj.type!="MESH":
            continue
        layer=obj.get("source_layer")
        if layer=="Asphalt":
            replace(obj,asphalt)
        elif layer in {"Walk","Square","Parking","Setts"}:
            replace(obj,pavement)
        elif layer=="Ballast" or "ballast" in obj.name.lower():
            replace(obj,gravel)
        elif obj.name.startswith("DMR_"):
            replace(obj,grass)


def environment_light(variant):
    if variant=="Day":
        return
    scene=bpy.context.scene
    sun=next(o for o in scene.objects if o.type=="LIGHT" and o.data.type=="SUN")
    if variant=="Winter":
        sun.data.energy=2.3
        sun.data.color=(.96,.97,1)
        return
    bg=scene.world.node_tree.nodes.get("Background")
    for link in list(bg.inputs[0].links):
        scene.world.node_tree.links.remove(link)
    if variant=="Night":
        bg.inputs[0].default_value=(.025,.040,.092,1)
        bg.inputs[1].default_value=.36
        sun.data.energy=.055
        sun.data.color=(.50,.64,1)
    else:
        bg.inputs[0].default_value=(.36,.40,.48,1)
        bg.inputs[1].default_value=.65
        sun.data.energy=.28
        sun.data.angle=.45


def apply(variant):
    fac=c.ART/"Facades"
    data=c.read(fac/"facades.json")
    c.append_collections(fac/"Streetscape.blend",{r["lods"][0]["collection"] for r in data["tiles"]})
    facade_materials(data["buildings"],variant)
    environmental_materials(variant)
    if (c.ART/"Public/PublicRealm.blend").is_file():
        from build_public import place_lights
        public=c.read(c.ART/"Public/public.json")
        c.append_collections(c.ART/"Public/PublicRealm.blend",{row["collection"] for row in public["groups"] if row["lod"]==0})
        for name in public["hide_baseline_preview"]:
            if (obj:=bpy.data.objects.get(name)):
                obj.hide_render=True
        if variant=="Night":
            place_lights(public["lights"])
    environment_light(variant)
    bpy.context.view_layer.update()
