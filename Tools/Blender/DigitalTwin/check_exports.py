"""Reopen the editable delta, then independently read back each GLB and FBX."""
import sys
import json
from hashlib import sha256
from pathlib import Path
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/RealisticWorld'))
import world_base as c
from restore_sources import restore

ART=ROOT/'Assets/Source/DigitalTwin'
GEO=ROOT/'Geo/DigitalTwin'
manifest=c.read(ART/'exports.json')
restore(ART/'Strancice_Details.blend.parts.json')
bpy.ops.wm.open_mainfile(filepath=str(ART/'Strancice_Details.blend'))
sc=bpy.context.scene
assert tuple(sc['origin_en_bpv_m'])==c.ORIGIN
assert len(sc.objects)==sum(c.read(GEO/'build.json')['groups'].values())
stats=dict(blender=bpy.app.version_string,editable_objects=len(sc.objects),files=[])
expected={v['model'] for v in manifest['instances']}
assert len(manifest['instances'])==sum(c.read(GEO/'build.json')['instances'].values())
for suffix in ['_LOD0.fbx','_LOD1.fbx','.glb']:
    assert {row['group'] for row in manifest['files'] if row['prototype'] and row['file'].endswith(suffix)}==expected
for row in manifest['files']:
    assert set(row['materials'])<=set(manifest['swatches'])
    file=ART/row['file']
    assert sha256(file.read_bytes()).hexdigest()==row['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if file.suffix=='.glb':
        bpy.ops.import_scene.gltf(filepath=str(file))
    else:
        bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False)
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==row['mesh_count'] and c.face_count(obs)==row['triangles']>0,file
    assert all(o.data.uv_layers and len(o.data.materials) for o in obs),file
    v=np.asarray([tuple(o.matrix_world @ q.co) for o in obs for q in o.data.vertices])
    error=float(np.max(np.abs(np.stack([v.min(0),v.max(0)])-np.array(row['blender_bounds_m']))))
    assert np.isfinite(v).all() and error < .005,(file,error)
    stats['files'].append(dict(file=file.name,triangles=c.face_count(obs),max_bounds_error_m=round(error,7)))
c.dump(GEO/'roundtrip.json',stats)
print('Verified',len(stats['files']),'files and',stats['editable_objects'],'objects')
