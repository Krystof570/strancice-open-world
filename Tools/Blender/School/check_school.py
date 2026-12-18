"""Reopen the whole scene and check geometry identity, ground contact and camera clearance."""
import sys
from pathlib import Path
import bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Centre')]
from school_views import SHOTS
from render_centre import c

def tree(obs):
    coords=[];faces=[]
    for o in obs:
        start=len(coords)
        coords.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(start+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(coords,faces)
def height(mesh,p):
    hit=mesh.ray_cast(Vector((p.x,p.y,99)),Vector((0,0,-1)),180)[0]
    assert hit is not None, p
    return hit.z
def check(sc,report):
    assert sc.get('school_review') and sc.get('centre_review') and sc.camera.name=='School_Telocvicna'
    assert len(sc.objects)==report['objects']
    baseline=c.read(c.ROOT/'Geo/Centre/build.json')
    assert report['base']==baseline['base']==c.read(c.ROOT/'Geo/DigitalTwin/build.json')['signature_after']
    assert tuple(sc['origin_en_bpv_m'])==c.ORIGIN==tuple(report['origin'])
    olds=[sc.objects[name] for name in baseline['hidden']+report['hidden']]
    assert len(olds)==len(set(olds)) and all(o.hide_render and o.hide_viewport for o in olds)
    try:
        for obj in olds:obj.hide_viewport=False
        bpy.context.view_layer.update()
        assert c.signature(sc)==report['base']
    finally:
        for obj in olds:obj.hide_viewport=True
        bpy.context.view_layer.update()
    for coll,rep in [('Škola · 18. 12. 2026',report),('Centrum · 15. 12. 2026',baseline)]:
        objects=bpy.data.collections[coll].all_objects
        ids=[r['id']for r in rep['features']+rep['instances']]
        assert len(objects)==len(set(ids))==len(ids)
        assert set(ids)=={o.name for o in objects if not o.hide_render and not o.hide_viewport}
    assert len(sc.objects)==baseline['objects']+len(report['instances'])+len(report['features'])+len(SHOTS)
    group=bpy.data.collections['Škola · 18. 12. 2026'].all_objects
    floors=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and
            (o.name.startswith('DMR_') or o.get('source_layer') in ('Asphalt','Walk','Setts','Curb') or o.name.startswith('DT_Walk_Pivovarska'))]
    floor=tree(floors)
    contact=[]
    for r in report['instances']:
        ob=sc.objects[r['id']]
        p=ob.matrix_world.translation
        error=abs(height(floor,p)-p.z)
        assert error<.002 and c.ue(p)==r['point_cm'],(ob.name,p,error)
        contact.append(error)
    path=tree([o for o in group if o.name.startswith('ZS_Vstup_Chodnik')])
    plan=c.read(c.ROOT/'Geo/School/plan.json')
    o=c.b((*plan['origin'],0))
    u,v=[c.b((*q,0)) for q in plan['basis']]
    clearances=[]
    for i in range(146):
        p=o-2.83*u+v*(-3.12+i*.25)
        clearances.append(height(path,p)-height(floor,p))
    assert min(clearances)>-.005 and max(clearances)<.1,(min(clearances),max(clearances))
    heights={}
    deps=bpy.context.evaluated_depsgraph_get()
    for k,(eye,aim,*_) in SHOTS.items():
        eye=c.b(eye)
        heights[k]=round(eye.z-height(floor,eye),3)
        assert heights[k]>1.1
        cam=sc.objects['School_'+k]
        assert (cam.location-eye).length<.001
        for dx in (-.22,0,.22):
            direction=(cam.matrix_world.to_quaternion()@Vector((dx,0,-1))).normalized()
            hit,_,_,_,ob,_=sc.ray_cast(deps,eye,direction,distance=.65)
            assert not hit, (k,ob)
    result=dict(original=report['base'],checked_hidden=len(olds),camera_heights_m=heights,plants=len(contact),
                max_root_delta_m=round(max(contact),6),walk_samples=len(clearances),
                paving_above_ground_m=[round(min(clearances),5),round(max(clearances),5)])
    print('SCHOOL CHECK',result)
    return result
if __name__=='__main__':
    out=c.ROOT/'Geo/School'
    c.dump(out/'check.json',check(bpy.context.scene,c.read(out/'build.json')))

