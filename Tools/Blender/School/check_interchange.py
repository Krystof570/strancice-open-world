"""Independent check of files already in Git. Does not rebuild the models."""
from pathlib import Path
import bpy,sys,json
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/RealisticWorld'))
import world_base as c

def check(area):
    src=ROOT/'Assets/Source/DigitalTwin'/area
    manifest=c.read(src/'exports.json')
    result=[]
    for row in manifest['files']:
        p=src/row['file']
        assert sha256(p.read_bytes()).hexdigest()==row['sha256']
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if p.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(p),use_anim=False)
        else:bpy.ops.import_scene.gltf(filepath=str(p))
        meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
        assert len(meshes)==1 and c.face_count(meshes)==row['triangles'],p
        o=meshes[0]
        assert o.data.uv_layers,p
        lo,hi=np.array(c.u.original.volume(o))
        drift=float(np.abs(np.stack([lo,hi])-np.array(row['blender_bounds_m'])).max())
        assert drift<.001,p
        names={m.name for m in o.data.materials}
        expected=set(row['materials'])
        if names!=expected:print('DIFFERENCE',p.name,'extra',names-expected,'missing',expected-names,flush=True)
        assert names==expected,(p.name,names^expected)
        assert all(m in manifest['swatches'] for m in names)
        result.append(dict(file=p.name,materials=len(names),triangles=row['triangles'],max_error_m=round(drift,7)))
    return result
report={area:check(area) for area in ('Centre','School')}
c.dump(ROOT/'Geo/School/interchange.json',report)
print('VERIFIED',sum(map(len,report.values())),'files')

