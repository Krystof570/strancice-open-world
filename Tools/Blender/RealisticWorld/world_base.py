"""Shared paths, georeferencing, static export and source-scene loading."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ART=ROOT/"Assets/Source/RealisticWorld"
GEO=ROOT/"Geo/RealisticWorld"
SOURCE=ROOT/"Geo/CompleteWorld/Strancice_Complete_World.blend"
ORIGIN=(475997,5533933,425)

sys.path.insert(0,str(HERE.parent/"LivingAssets"))
import asset_util as u


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def b(value):
    return Vector((value[0],-value[1],value[2]))


def ue(v):
    return [round(100*v[0],4),round(-100*v[1],4),round(100*v[2],4)]


def fix_textures(library=None):
    for image in bpy.data.images:
        if image.source!="FILE" or image.packed_file:
            continue
        path=image.filepath.replace("\\","/")
        if "Assets/" in path:
            fixed=ROOT/path[path.index("Assets/"):]
            if not fixed.is_file():
                fixed=None
        else:
            fixed=None
        if fixed is None and image.library:
            fixed=Path(bpy.path.abspath(path,library=image.library))
        if fixed is None and library and path.startswith("//"):
            relative=(library.parent/path[2:]).resolve()
            if relative.is_file():
                fixed=relative
        if fixed is None:
            fixed=Path(bpy.path.abspath(path))
        if fixed.is_file():
            image.filepath=str(fixed)


def append_collections(file,names=None):
    file=Path(file).resolve()
    old=set(bpy.data.images)
    with bpy.data.libraries.load(str(file),link=False) as (source,dest):
        dest.collections=[name for name in source.collections if names is None or name in names]
    for coll in dest.collections:
        bpy.context.scene.collection.children.link(coll)
    for image in set(bpy.data.images)-old:
        if image.filepath.startswith("//"):
            candidate=(file.parent/image.filepath[2:]).resolve()
            if candidate.is_file():
                image.filepath=str(candidate)
    fix_textures()
    return dest.collections


def world(file=SOURCE, *, baseline=True):
    bpy.ops.wm.open_mainfile(filepath=str(file))
    fix_textures()
    scene=bpy.context.scene
    assert tuple(scene["origin_en_bpv_m"])==ORIGIN and scene["world_m"]==2016
    if baseline:
        facades=ROOT/"Assets/Source/LivingWorld/Architecture"
        site=read(facades/"site.json")
        append_collections(facades/"Facade_Overrides.blend",{r["id"] for r in site["buildings"]})
    bpy.context.view_layer.update()
    return scene


def signature(scene):
    digest=sha256()
    count=0
    for ob in sorted(scene.objects,key=lambda o:o.name):
        if ob.type!="MESH" or not (ob.name.startswith("DMR_") or ob.get("ruian_id") or ob.get("source_layer")):
            continue
        if ob.get("appearance")=="approximation" or ob.get("v07"):
            continue
        count+=1
        digest.update(ob.name.encode("utf-8"))
        digest.update(struct.pack("<12f",*(c for row in ob.matrix_world[:3] for c in row)))
        co=np.empty(len(ob.data.vertices)*3,np.float32)
        ob.data.vertices.foreach_get("co",co)
        digest.update(co.tobytes())
        indices=np.empty(len(ob.data.loops),np.int32)
        ob.data.loops.foreach_get("vertex_index",indices)
        digest.update(indices.tobytes())
    return {"sha256":digest.hexdigest(),"objects":count}


def ground(x,y, *, height=180, layers=None):
    scene=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    z=height
    for _ in range(10):
        hit,pt,normal,_,obj,_=scene.ray_cast(graph,Vector((x,y,z)),Vector((0,0,-1)),distance=340)
        if not hit:
            return None
        layer=obj.get("source_layer","Terrain" if obj.name.startswith("DMR_") else "")
        if layers is None or layer in layers:
            return pt,normal,obj
        z=pt.z-.035
    return None


def collection(name,parent=None):
    layer=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(layer)
    return layer


def collect(ob,coll):
    for other in list(ob.users_collection):
        other.objects.unlink(ob)
    coll.objects.link(ob)


def face_count(objects):
    total=0
    for ob in objects:
        ob.data.calc_loop_triangles()
        total+=len(ob.data.loop_triangles)
    return total
