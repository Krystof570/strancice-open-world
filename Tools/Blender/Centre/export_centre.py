"""Build locally anchored visual replacements. Reimport both interchange formats."""
import sys
from pathlib import Path
import math
from hashlib import sha256
from collections import defaultdict
import bpy,bmesh,numpy as np
from mathutils import Vector, Matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'RealisticWorld'))
import world_base as c

sc=bpy.context.scene
school=bool(sc.get('school_review'))
area='School' if school else 'Centre'
prefix='SCH_' if school else 'CTR_'
OUT=c.ROOT/'Geo'/area
ART=c.ROOT/'Assets/Source/DigitalTwin'/area
ART.mkdir(parents=True,exist_ok=True)
report=c.read(OUT/'build.json')
sys.path.insert(0,str(HERE))
if school:
    sys.path.insert(0,str(HERE.parent/'School'))
    from check_school import check
    c.dump(OUT/'check.json',check(sc,report))
else:
    from check_centre import check
    check(sc,report)
base=c.read(c.ROOT/'Assets/Source/DigitalTwin/exports.json')
models={r['group'] for r in base['files'] if r['prototype']}
assert all(row['model'] in models for row in report['instances'])
groups=defaultdict(list)
if school:
    shells={'Skola':dict(id=c.read(OUT/'plan.json')['ruian'])}
    sources={'Skola':'ZS_Emila_Kolbena'}
    for o in bpy.data.collections['Škola · 18. 12. 2026'].all_objects:
        if 'school_group' in o:groups[o['school_group']].append(o)
    assert set(groups)=={'Skola','Vstup','Pivovarska'}
else:
    shells=c.read(OUT/'plan.json')['shells']
    sources={'Stanice':'Strancice_Station','Jih':'Namesti_Jih','Vychod':'Namesti_Vychod','Sever':'Namesti_Sever'}
    for o in bpy.data.collections['Centrum · 15. 12. 2026'].all_objects:
        if 'centre_group' in o:groups[o['centre_group']].append(o)
    for k,name in sources.items():
        groups[k].extend(o for o in bpy.data.collections[name].objects if o.type=='MESH' and not o.hide_render)
    assert len(groups)==8
swatches={}
def plain(mat):
    # Interchange models use solid swatches to avoid embedding inherited image paths.
    k=('S18_' if school else 'C15_')+mat.name.replace('.','_')
    if k in swatches:return bpy.data.materials[k]
    srgb=lambda x:min(1,max(0,12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055))
    rgb=mat.diffuse_color[:3]
    tint='#'+''.join(f'{round(srgb(v)*255):02x}' for v in rgb)
    old=mat.node_tree.nodes.get('Principled BSDF') if mat.use_nodes else None
    r=old.inputs['Roughness'].default_value if old else .8
    m=old.inputs['Metallic'].default_value if old else 0
    swatches[k]=[tint,round(r,3),round(m,3)]
    result=bpy.data.materials.new(k)
    result.diffuse_color=(*rgb,1)
    result.use_nodes=True
    bs=result.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=r
    bs.inputs['Metallic'].default_value=m
    return result

def bake(group,obs,offset):
    copies=[]
    for src in obs:
        mesh=src.data.copy()
        mesh.transform(Matrix.Translation(-offset)@src.matrix_world)
        for i,slot in enumerate(src.material_slots):mesh.materials[i]=plain(slot.material)
        ob=bpy.data.objects.new('Working',mesh)
        sc.collection.objects.link(ob)
        copies.append(ob)
    c.u.original.select(copies)
    if len(copies)>1:bpy.ops.object.join()
    obj=copies[0]
    obj.name=prefix+group
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.verts.index_update()
    seen=set()
    discard=[]
    for f in bm.faces:
        key=tuple(sorted(v.index for v in f.verts))
        if f.calc_area()<1.e-10 or key in seen:discard.append(f)
        else:seen.add(key)
    bmesh.ops.delete(bm,geom=discard,context='FACES')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    # Clipping the original school wing can leave a source slot with no faces.
    # glTF omits it, so remove it before either writer and the manifest see it.
    used={p.material_index for p in obj.data.polygons}
    for i in reversed(range(len(obj.data.materials))):
        if i not in used:obj.data.materials.pop(index=i)
    assert obj.data.uv_layers and c.face_count([obj])>0
    return obj

files=[]
for group,obs in sorted(groups.items()):
    coords=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
    anchor=Vector([round((min(q[i] for q in coords)+max(q[i] for q in coords))/2,2)for i in range(3)])
    # Keep the large architectural assemblies in spatially coherent, independently editable pieces.
    batches=[[]]
    tally=0
    for o in sorted(obs,key=lambda v:v.name):
        weight=c.face_count([o])
        if tally and tally+weight>29500:batches.append([]);tally=0
        batches[-1].append(o)
        tally+=weight
    for part,batch in enumerate(batches):
        mesh=bake(f'{group}_{part:02}',batch,anchor)
        for ext in ('.fbx','.glb'):
            target=ART/(mesh.name+ext)
            c.u.original.select([mesh])
            if ext=='.glb':
                bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
                    export_yup=True,export_extras=False,export_materials='EXPORT')
            else:c.u.original.fbx(target,[mesh])
            files.append(dict(file=target.name,group=group,part=part,sha256=sha256(target.read_bytes()).hexdigest(),
                bytes=target.stat().st_size,anchor_cm=c.ue(anchor),ruian=shells.get(group,{}).get('id'),
                mode='replace_visual' if group in sources else 'add_visual',collision=False,
                blender_bounds_m=c.u.original.volume(mesh),triangles=c.face_count([mesh]),
                materials=sorted(m.name for m in mesh.data.materials)))
        bpy.data.objects.remove(mesh,do_unlink=True)

def validate(r):
    path=ART/r['file']
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    else:bpy.ops.import_scene.gltf(filepath=str(path))
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==1 and obs[0].data.uv_layers and len(obs[0].data.materials),path
    assert {m.name for m in obs[0].data.materials}==set(r['materials']),path
    assert c.face_count(obs)==r['triangles'],(path,c.face_count(obs),r['triangles'])
    observed=np.array(c.u.original.volume(obs[0]))
    delta=float(np.max(np.abs(observed-np.array(r['blender_bounds_m']))))
    assert np.isfinite(observed).all() and delta<.001,(path,delta)
    return dict(file=r['file'],triangles=r['triangles'],max_error_m=round(delta,7))
checks=[validate(r)for r in files]
c.dump(ART/'exports.json',dict(origin_en_bpv_m=c.ORIGIN,ue_axis='X east, Y south, Z up, cm',
       variant='visual only',files=files,swatches=swatches,instances=report['instances'],
       prototypes='../exports.json',replace_collections=sources))
c.dump(OUT/'roundtrip.json',dict(blender=bpy.app.version_string,checks=checks))
print(area,'REIMPORT',len(checks),max(v['max_error_m'] for v in checks))
