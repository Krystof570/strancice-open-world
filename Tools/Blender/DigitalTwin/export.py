"""Export spatial groups and instanced foliage, excluding inherited gameplay and terrain."""
import sys
import math
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/RealisticWorld'))
import world_base as c
from restore_sources import split
ART=ROOT/'Assets/Source/DigitalTwin'
ART.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
assert tuple(sc['origin_en_bpv_m'])==c.ORIGIN
root=bpy.data.collections['V075 · Strančice']
# A small editable delta carries the new scenery. Terrain edits are rebuilt against the pinned source.
lib=ART/'Strancice_Details.blend'
if sc.get('v075'):
    snapshot=bpy.data.scenes.new('V075_Details')
    snapshot.collection.children.link(root)
    snapshot.unit_settings.system='METRIC'
    snapshot['origin_en_bpv_m']=c.ORIGIN
    snapshot['scope']='Additive visual layers only. See DIGITAL_TWIN_HANDOFF.md for full assembly.'
    snapshot['attribution']=sc['attribution']
    bpy.data.libraries.write(str(lib),{snapshot},path_remap='RELATIVE_ALL',compress=True)
    split(lib)
    bpy.ops.wm.open_mainfile(filepath=str(lib))
    sc=bpy.context.scene
    root=bpy.data.collections['V075 · Strančice']
assert sc.name=='V075_Details'
def hexcol(col):
    return '#'+''.join(f'{round(255*min(1,x*12.92 if x<.0031308 else 1.055*x**(1/2.4)-.055)):02x}' for x in col[:3])

swatches={}
def plain(mat):
    key=mat.name
    if key not in swatches:
        bs=mat.node_tree.nodes.get('Principled BSDF')
        tint='#525457' if key.startswith('V07_Asphalt') else '#a7a399' if key.startswith('V07_Sidewalk') else hexcol(mat.diffuse_color)
        swatches[key]=[tint,round(bs.inputs['Roughness'].default_value,3),
                       round(bs.inputs['Metallic'].default_value,3)]
    # Retain clean FBX slot names. The UE palette supplies the colours.
    return bpy.data.materials.get(key,mat)

def combine(objects,origin,proto):
    copies=[]
    for src in objects:
        ob=bpy.data.objects.new('Export',src.data.copy())
        sc.collection.objects.link(ob)
        if not proto:ob.data.transform(Matrix.Translation(-origin)@src.matrix_world)
        for i,mat in enumerate(ob.data.materials):ob.data.materials[i]=plain(mat)
        copies.append(ob)
    c.u.original.select(copies)
    if len(copies)>1:bpy.ops.object.join()
    obj=copies[0]
    obj.name='DT_Export'
    return obj

def triangulate(ob):
    # Bake a single topology before decimation, storing only non-zero triangles.
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    # Collinear prisms may share a cap. Decimation can also collapse two
    # sides onto identical triangles. The Blender FBX importer removes them.
    bm.verts.index_update()
    seen=set()
    degenerate=[]
    for f in bm.faces:
        key=tuple(sorted(v.index for v in f.verts))
        if f.calc_area()<1.e-10 or key in seen:
            degenerate.append(f)
        else:
            seen.add(key)
    if degenerate:bmesh.ops.delete(bm,geom=degenerate,context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    assert all(len(f.vertices)==3 for f in ob.data.polygons)

def write(ob,file,anchor,group,lod,prototype):
    c.u.original.select([ob])
    if file.suffix=='.glb':
        bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,
                                  export_yup=True,export_extras=False,export_materials='EXPORT')
    else:c.u.original.fbx(file,[ob])
    coords=[v.co for v in ob.data.vertices]
    return dict(file=file.name,sha256=sha256(file.read_bytes()).hexdigest(),anchor_cm=c.ue(anchor),
                group=group,lod=lod,prototype=prototype,mesh_count=1,triangles=c.face_count([ob]),
                blender_bounds_m=[[round(op(v[i] for v in coords),6) for i in range(3)] for op in (min,max)],
                materials=sorted({m.name for m in ob.data.materials}),collision=False)

groups=defaultdict(list)
instances=[]
for ob in root.all_objects:
    if key:=ob.get('dt_model'):
        if not groups[key]:groups[key].append(ob)
        instances.append(dict(model=key,point_cm=c.ue(ob.location),yaw=round(-math.degrees(ob.rotation_euler.z),5),
                              scale=[round(x,5) for x in ob.scale],precision='C'))
    else:groups[ob['dt_group']].append(ob)
records=[]
for group,obs in sorted(groups.items()):
    proto=bool(obs[0].get('dt_model'))
    coords=[o.matrix_world@Vector(corner) for o in obs for corner in o.bound_box]
    anchor=Vector((0,0,0)) if proto else Vector([round((min(q[i] for q in coords)+max(q[i] for q in coords))/2,2) for i in range(3)])
    obj=combine(obs,anchor,proto)
    triangulate(obj)
    records.append(write(obj,ART/f'{group}_LOD0.fbx',anchor,group,0,proto))
    if proto:
        records.append(write(obj,ART/f'{group}.glb',anchor,group,0,True))
        mod=obj.modifiers.new('Far visual','DECIMATE')
        mod.ratio=.22
        bpy.ops.object.modifier_apply(modifier=mod.name)
        triangulate(obj)
        records.append(write(obj,ART/f'{group}_LOD1.fbx',anchor,group,1,True))
        assert records[-1]['triangles']<records[-2]['triangles']
    bpy.data.objects.remove(obj,do_unlink=True)
c.dump(ART/'exports.json',dict(origin_en_bpv_m=c.ORIGIN,unit='metres',ue_axis='X east, Y south, Z up, cm',
       variant='visual only',files=records,instances=instances,swatches=swatches))
print('EXPORT',len(records),len(instances))
