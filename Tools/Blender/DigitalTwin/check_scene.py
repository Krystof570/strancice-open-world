"""Measure the actual V0.7 and V0.7.5 triangles instead of testing only the plan."""
from pathlib import Path
from math import hypot
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/RealisticWorld'))
import world_base as c

GEO=ROOT/'Geo/DigitalTwin'
TEMP=ROOT/'Saved/V075'
plan=c.read(TEMP/'plan.json')
build=c.read(GEO/'build.json')

def tree(meshes):
    verts,faces=[],[]
    for ob in meshes:
        n=len(verts)
        verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
        faces.extend(tuple(n+i for i in p.vertices) for p in ob.data.polygons)
    return BVHTree.FromPolygons(verts,faces)

def height(mesh,x,y):
    hit=mesh.ray_cast(Vector((x,-y,160)),Vector((0,0,-1)),320)[0]
    return None if hit is None else hit.z

def signature(ob):
    from hashlib import sha256
    coords=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get('co',coords)
    idx=np.empty(len(ob.data.loops),np.int32)
    ob.data.loops.foreach_get('vertex_index',idx)
    return sha256(coords.tobytes()+idx.tobytes()+np.array(ob.matrix_world,dtype=np.float32).tobytes()).hexdigest()

def assess(file,after):
    bpy.ops.wm.open_mainfile(filepath=str(file))
    sc=bpy.context.scene
    assert c.signature(sc)==build['signature_after' if after else 'source']
    assert tuple(sc['origin_en_bpv_m'])==(475997,5533933,425)
    protected={o.name:signature(o) for o in sc.objects if o.type=='MESH' and
        (o.get('ruian_id') or o.get('source_layer') in ('Asphalt','Walk','Track','Setts','Ballast','Square','Curb'))}
    terrain=tree([o for o in sc.objects if o.name in build['terrain_patches']])
    water=tree([o for o in sc.objects if o.get('height_status')])
    drive=tree([o for o in sc.objects if o.get('source_layer')=='Asphalt' or o.name.startswith('DT_Deck')])
    out={}
    for row in plan['water']:
        z=row['level']
        samples=hidden=0
        a,b=np.array(row['banks']).reshape(-1,3)[:,:2].T
        for x in np.arange(min(a)+.21,max(a),.53):
            for y in np.arange(min(b)+.19,max(b),.53):
                h=height(water,x,y)
                if h is None or abs(h-z)>.002:continue
                ground=height(terrain,x,y)
                assert ground is not None, (row['id'],x,y)
                samples+=1
                hidden+=int(ground>h-.005)
        assert samples>10
        out[row['id']]=dict(samples=samples,terrain_above_or_within_5mm=hidden)
    start,end=plan['deck']['centre'][0][:2],plan['deck']['centre'][-1][:2]
    dx,dy=np.subtract(end,start)
    n=hypot(dx,dy)
    zrows=[]
    for offset in (-1.35,-.65,0,.65,1.35):
        zs=[height(drive,start[0]+(dx*s-dy*offset)/n,start[1]+(dy*s+dx*offset)/n)
            for s in np.linspace(-1,n+1,173)]
        steps=[abs(x-y) for x,y in zip(zs,zs[1:]) if x is not None and y is not None]
        zrows.append(dict(offset_m=offset,misses=zs.count(None),samples=len(zs),max_neighbour_step_m=round(max(steps),5)))
    missed=sum(height(drive,x,y) is None for x,y,z in plan['road_span'])
    return protected,dict(water=out,bridge=zrows,axis_misses=missed,axis_samples=len(plan['road_span']))

a,before=assess(ROOT/'Saved/V07/Strancice_V07.blend',False)
b,after=assess(TEMP/'Strancice_V075.blend',True)
assert a==b
result=dict(blender=bpy.app.version_string,protected_meshes=len(a),protected_changes=0,before=before,after=after)
c.dump(GEO/'scene_check.json',result)
print('RESULT',result,flush=True)
assert all(v['terrain_above_or_within_5mm']==0 for v in after['water'].values())
assert after['axis_misses']==0
assert all(v['misses']==0 and v['max_neighbour_step_m']<.06 for v in after['bridge'])
