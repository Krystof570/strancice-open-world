"""Visual replacements for a separate review level. Check the actual files after reimport."""
import bpy, json, hashlib, collections
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Geo/Photo'
ART=ROOT/'Saved/Photo/Models'
ART.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
assert sc['photo_revision']=='0.7.6'
groups=collections.defaultdict(list)
for o in sc.objects:
    if o.get('photo_group'):
        assert not o.hide_render and o.visible_get(),o.name
        groups[o['photo_group']].append(o)
def bounds(obs):
    points=[o.matrix_world@Vector(p) for o in obs for p in o.bound_box]
    return [[round(fn(p[i] for p in points),6) for i in range(3)] for fn in (min,max)]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
swatches={}
def plain(m):
    # Sanitize suffixes before FBX import and avoid inherited file links.
    k=m.name if m.name.startswith('PR_') else 'PR76_'+m.name.replace('.','_')
    if k in swatches:return bpy.data.materials[k]
    rgb=m.diffuse_color[:3]
    def gamma(x):return min(1,max(0,12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055))
    tint='#'+''.join(f'{round(gamma(v)*255):02x}' for v in rgb)
    swatches[k]=[tint,round(m.roughness,3),round(m.metallic,3)]
    if k==m.name:return m
    n=bpy.data.materials.new(k)
    n.diffuse_color=(*rgb,1)
    n.use_nodes=True
    node=n.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Roughness'].default_value=m.roughness
    node.inputs['Metallic'].default_value=m.metallic
    return n

def bake(group,obs):
    lo,hi=bounds(obs)
    anchor=Vector([(l+h)*.5 for l,h in zip(lo,hi)])
    verts=[];faces=[];slots=[];mats=[];uv=[]
    for o in obs:
        mesh=o.data
        start=len(verts)
        verts.extend([o.matrix_world@v.co-anchor for v in mesh.vertices])
        tex=mesh.uv_layers.active
        for tri in mesh.loop_triangles:
            if tri.area<1e-10:continue
            f=tuple(start+i for i in tri.vertices)
            faces.append(f)
            material=plain(o.material_slots[tri.material_index].material)
            if material not in slots:slots.append(material)
            mats.append(slots.index(material))
            if tex:uv.extend([tuple(tex.data[i].uv)for i in tri.loops])
            else:uv.extend([tuple(verts[i][:2])for i in f])
    name='SM_PR76_'+group
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    assert not me.validate()
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set('material_index',mats)
    tex=me.uv_layers.new(name='Surface')
    tex.data.foreach_set('uv',[x for pair in uv for x in pair])
    me.update()
    ob=bpy.data.objects.new(name,me)
    sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.context.view_layer.update()
    for ext in ('.glb','.fbx'):
        path=ART/(name+ext)
        if ext=='.glb':
            bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                export_yup=True,export_extras=False,export_materials='EXPORT')
        else:
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,axis_forward='-Y',axis_up='Z',
                apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_tspace=False,
                use_triangles=True,mesh_smooth_type='FACE',object_types={'MESH'},
                add_leaf_bones=False,bake_anim=False,path_mode='STRIP',use_custom_props=False)
            # Blender records ApplicationNativeFile even with STRIP. Preserve binary offsets.
            src=bpy.data.filepath.encode('utf8')
            data=path.read_bytes()
            if src in data:
                assert data.count(src)==1
                path.write_bytes(data.replace(src,b'Strancice_V076.blend'.ljust(len(src))))
            assert src not in path.read_bytes()
        files.append(dict(file=path.name,group=group,sha256=digest(path),bytes=path.stat().st_size,
              anchor_cm=[round(x*100,3)for x in (anchor.x,-anchor.y,anchor.z)],collision=False,
              triangles=len(faces),materials=sorted(m.name for m in slots),blender_bounds_m=bounds([ob])))
    bpy.data.objects.remove(ob,do_unlink=True)
for group,obs in sorted(groups.items()):bake(group,obs)
for r in files:
    path=ART/r['file']
    assert digest(path)==r['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    else:bpy.ops.import_scene.gltf(filepath=str(path))
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==1 and obs[0].data.uv_layers,path.name
    assert {m.name for m in obs[0].data.materials}==set(r['materials']),(path.name,r['materials'],list(obs[0].data.materials))
    assert len(obs[0].data.loop_triangles)==r['triangles'],path.name
    err=max(abs(x-y)for p,q in zip(bounds(obs),r['blender_bounds_m'])for x,y in zip(p,q))
    assert err<.001,(path.name,err)
    r['max_error_m']=round(err,7)
report=dict(origin_en_bpv_m=[475997,5533933,425],ue_axis='X east, Y south, Z up, cm',
            variant='isolated visual review',files=files,swatches=swatches,blender=bpy.app.version_string)
for d in [OUT,ART]:(d/'exports.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('REIMPORT',len(files),max(r['max_error_m'] for r in files))
