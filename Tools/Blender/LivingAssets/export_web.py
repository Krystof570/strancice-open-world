"""Export lightweight ambient traffic and props to self-contained web GLBs."""
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from review_cars import load_fbx, read_bounds, extent_error

OUT=u.OUT/"Web"


def web_material(name):
    mat=u.material(name)
    if not mat.use_nodes:
        return mat
    nodes=mat.node_tree.nodes
    surface=nodes.get("Principled BSDF")
    if surface is None:
        return mat
    # Core glTF carries base tints, textured normals and roughness without custom Blender nodes.
    for link in list(surface.inputs["Base Color"].links):
        mat.node_tree.links.remove(link)
    if name=="GlassDark":
        surface.inputs["Alpha"].default_value=.47
        mat.node_tree.links.new(surface.outputs[0],nodes.get("Material Output").inputs["Surface"])
    return mat


def export_one(folder,source,tint):
    name=folder.name
    objects=[o for o in load_fbx(source) if o.type=="MESH"]
    assert objects,source
    if tint:
        u.PAINT=tint
    for imported in list(bpy.data.materials):
        original_name=imported.name.partition(".")[0]
        if original_name not in u.FINISH:
            continue
        imported.name=imported.name+"_FBX"
        new=web_material(original_name)
        imported.user_remap(new)
    for image in bpy.data.images:
        if image.source=="FILE" and image.size[0]>128:
            image.scale(128,128)
            image.pack()
    files=OUT/(name+".glb")
    bounds=read_bounds(objects)
    source_mesh_count=len(objects)
    u.original.select(objects)
    bpy.ops.export_scene.gltf(filepath=str(files), export_format="GLB",
        use_selection=True, export_materials="EXPORT",export_cameras=False,export_lights=False,
        export_animations=False,export_extras=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(files))
    imported=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    deviation=extent_error(bounds,read_bounds(imported))
    assert len(imported)==source_mesh_count and deviation<.001,(name,deviation)
    assert all(o.data.uv_layers for o in imported),name
    return {"id":name,"file":files.name,"source":source.relative_to(u.OUT).as_posix(),
            "format":"glTF 2.0 binary, +Y up, -Z forward","role":"ambient traffic" if tint else "prop",
            "bytes":files.stat().st_size,"maximum_texture_px":128,"triangles":sum(len(o.data.polygons) for o in imported),
            "reimport_bbox_delta_m":deviation}


def main():
    OUT.mkdir(exist_ok=True)
    results=[]
    for category in ("Vehicles","Props"):
        for path in sorted((u.OUT/category).glob("*/asset.json")):
            data=json.loads(path.read_text())
            folder=path.parent
            tint=data.get("default_paint")
            file=data["traffic_static"] if tint else data["lods"][1]["file"]
            results.append(export_one(folder,folder/file,tint))
    (OUT/"web.json").write_text(json.dumps({"blender":bpy.app.version_string,"assets":results},indent=2)+"\n")
    print("PASS",len(results),"web GLB reimports",flush=True)


if __name__=="__main__":
    main()
