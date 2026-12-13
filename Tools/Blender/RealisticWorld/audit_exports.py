"""Reimport V0.7 exported meshes and check mesh counts, UVs and LOD budgets."""
import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import world_base as c


def check(path,record):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix==".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    elif path.suffix==".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        raise ValueError(path)
    meshes=[ob for ob in bpy.context.scene.objects if ob.type=="MESH"]
    tris=c.face_count(meshes)
    assert tris>0 and tris==record["triangles"],(path.name,tris,record["triangles"])
    assert len(meshes)==record["mesh_count"],(path.name,len(meshes))
    assert all(o.data.uv_layers and len(o.data.materials)>0 for o in meshes),path.name
    return {"file":str(path.relative_to(c.ART)),"triangles":tris,"meshes":len(meshes),
            "status":"reimported","size_bytes":path.stat().st_size}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group",choices=("Facades","Public"))
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    folder=c.ART/args.group
    records=c.read(folder/("facades.json" if args.group=="Facades" else "public.json"))
    if args.group=="Facades":
        entries=[]
        for tile in records["tiles"]:
            lods=tile["lods"]
            assert lods[0]["triangles"]>=lods[-1]["triangles"],tile["tile"]
            entries.extend(lods)
    else:
        entries=records["groups"]+records.get("glb",[])
    results=[check(folder/entry["file"],entry) for entry in entries]
    c.dump(c.GEO/f"{args.group.lower()}_roundtrip.json",{"blender":bpy.app.version_string,"files":results})
    print(f"V07 {args.group}: {len(results)} verified exports, {sum(x['triangles'] for x in results)} triangles")


if __name__=="__main__":
    main()
