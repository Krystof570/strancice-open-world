"""Sample the free corridor over the model's paths, independently of the web mask."""
import bpy, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(__file__).resolve().parents[3]/'Geo/Photo'
paths=json.loads((out/'build.json').read_text())['navigation']
trees={}
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render or not o.visible_get():continue
    co=[o.matrix_world@Vector(p) for p in o.bound_box]
    if min(v.x for v in co)>941 or max(v.x for v in co)<897 or min(-v.y for v in co)>930 or max(-v.y for v in co)<838:continue
    trees[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def pt(a):return Vector((a[0],-a[1],a[2]))
up=Vector((0,0,1))
hits={}; n=0
for a,b,r,k in paths:
    a,b=pt(a),pt(b)
    v=up.cross(b-a).normalized()
    m=math.ceil((a-b).length/.12)
    for i in range(m+1):
        for d in [0,.28,-.28]:
            p=a.lerp(b,i/m)+v*d
            n+=1
            for key,tree in trees.items():
                hit=tree.ray_cast(p+.24*up,up,1.76)[0]
                if hit is not None:
                    hits.setdefault((key,k),[]).append([round(q,2)for q in (*p,hit.z-p.z)])
a,b=[pt([*p,0]) for p in json.loads((out/'plan.json').read_text())['passage']]
v=up.cross(b-a).normalized()
floor=trees['PR76_CivicPavers_Solid']
for i in range(101):
    for d in [0,.38,-.38]:
        p=floor.ray_cast(a.lerp(b,i/100)+v*d,-up,30)[0]
        assert p is not None
        n+=1
        for key,tree in trees.items():
            hit=tree.ray_cast(p+.24*up,up,1.76)[0]
            if hit is not None:hits.setdefault((key,'passage'),[]).append(list(p))
for k,vs in hits.items():print(k,len(vs),vs[0],vs[-1])
print('samples',n)
assert not hits
