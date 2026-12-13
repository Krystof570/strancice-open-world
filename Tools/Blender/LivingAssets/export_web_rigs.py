"""Export glTF rigs for the two playable residents and the hatchback."""
import json
from pathlib import Path
import struct
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from build_people import ACTIONS,BONES

OUT=u.OUT/"Web"/"Rigged"


def glb_json(path):
    with path.open("rb") as f:
        magic,version,length=struct.unpack("<4sII",f.read(12))
        assert magic==b"glTF" and version==2 and length==path.stat().st_size
        size,kind=struct.unpack("<I4s",f.read(8))
        assert kind==b"JSON"
        return json.loads(f.read(size))


def materials():
    for image in bpy.data.images:
        if image.source=="FILE" and image.size[0]>128:
            image.scale(128,128)
            image.pack()
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        tree=mat.node_tree
        shader=tree.nodes.get("Principled BSDF")
        if shader is None:
            continue
        for link in list(shader.inputs["Base Color"].links):
            tree.links.remove(link)
        if mat.name=="GlassDark":
            shader.inputs["Alpha"].default_value=.47
            tree.links.new(shader.outputs[0],tree.nodes.get("Material Output").inputs["Surface"])


def export(name, *, human):
    category="People" if human else "Vehicles"
    lvl="LOD2" if human else "LOD0"
    file=u.OUT/category/name/(name+".blend")
    manifest=json.loads((file.parent/"asset.json").read_text())
    bpy.ops.wm.open_mainfile(filepath=str(file))
    coll=bpy.data.collections[lvl]
    coll.hide_viewport=False
    coll.hide_render=False
    pieces=list(coll.all_objects)
    meshes=[o for o in pieces if o.type=="MESH"]
    rigs=[o for o in bpy.context.scene.objects if o.type=="ARMATURE" and
          any(m.find_armature()==o for m in meshes)]
    assert len(rigs)==1 and meshes,(name,pieces)
    rig=rigs[0]
    clips=set(ACTIONS) if human else set()
    if human:
        rig.animation_data.action=None
    materials()
    if human:
        for obj in meshes:
            obj.data.validate(clean_customdata=False)
    u.original.select([*rigs,*meshes])
    path=OUT/(name+".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(path),export_format="GLB",use_selection=True,
        export_animations=human,export_animation_mode="ACTIONS",
        export_anim_single_armature=True,export_reset_pose_bones=True,
        export_rest_position_armature=True,export_morph=not human,
        export_morph_normal=False,export_all_influences=False,export_extras=False)
    spec=glb_json(path)
    assert len(spec["skins"])==1
    joints={spec["nodes"][i]["name"] for i in spec["skins"][0]["joints"]}
    expected=set(BONES) if human else set(manifest["bones"])
    assert joints==expected,(name,expected-joints,joints-expected)
    rigid_morphs=set(manifest.get("morph_targets",[]))
    saved_morphs={target for mesh in spec["meshes"] for target in mesh.get("extras",{}).get("targetNames",[])}
    assert saved_morphs==rigid_morphs,(name,saved_morphs,rigid_morphs)
    actual_clips={clip["name"] for clip in spec.get("animations",[])}
    assert actual_clips==clips,(name,actual_clips)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[ob for ob in bpy.context.scene.objects if ob.type=="ARMATURE"]
    assert set(rig.data.bones.keys())==joints
    shapes={key.name for ob in bpy.context.scene.objects
            if ob.type=="MESH" and ob.data.shape_keys
            for key in list(ob.data.shape_keys.key_blocks)[1:]}
    assert shapes==rigid_morphs,(name,shapes)
    if human:
        assert len(bpy.data.actions)==len(clips),(name,bpy.data.actions.keys())
        assert all(action.frame_range[1]>action.frame_range[0] for action in bpy.data.actions)
    else:
        for ob in bpy.context.scene.objects:
            if ob.type!="MESH" or not ob.data.shape_keys:
                continue
            base,*targets=ob.data.shape_keys.key_blocks
            for key in targets:
                assert max((a.co-b.co).length for a,b in zip(key.data,base.data))>.02,key.name
    print("PASS",name,len(joints),"joints",len(clips),"clips",len(shapes),"morphs",flush=True)
    return {"id":name,"file":path.name,"source":file.relative_to(u.OUT).as_posix(),
           "lod":lvl,"joint_count":len(joints),"clips":sorted(clips),"morph_targets":sorted(shapes),
           "actor_scale":manifest.get("actor_scale",1.0),"bytes":path.stat().st_size}


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    entries=[export("Jiskra_City",human=False),export("Player_30",human=True),export("Student_15",human=True)]
    (OUT/"rigged.json").write_text(json.dumps({"format":"glTF 2.0 binary","blender":bpy.app.version_string,
        "assets":entries},indent=2)+"\n")


if __name__=="__main__":
    main()
