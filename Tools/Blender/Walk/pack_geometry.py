"""Pack a bounded, low-cost WebGL review from the assembled school scene."""
from pathlib import Path
import bpy,sys,math,json,random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict, Counter

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Saved/Walk'
OUT.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
assert scene.get('school_review') and tuple(scene['origin_en_bpv_m'])==(475997,5533933,425)
# East, height, south -> positive model axes on the GPU. Keep small raised surfaces distinct.
north=732 if scene.get('photo_revision') else 804
bias=np.array([600,-45,718 if scene.get('photo_revision') else 770])
factor=np.array([128,512,128])
box=(630,1056,north+1,1216)
rng=random.Random(582)
chunks=[]
counts=Counter()
floor_v=[];floor_f=[]
barriers=[]
trunks=[]

def barrier(o):
    # Project actual meshes, keeping gaps such as the two folded school gate leaves.
    # Do not project elevated obstacles (balcony rails, overhead wires, canopies).
    key=o.users_collection[0].name
    if o.get('photo_group') in ('Well','Lifts','Play'):return 'furniture'
    if key.startswith(('Lípa 1.6','Vltava ·')):return 'vehicles'
    if o.name.startswith(('DT_Fence_','ZS_Vstup_Plot','ZS_Vstup_Branka',
                           'ZS_Pivovarska_PlotProtistrana','ZS_Pivovarska_PilirePlotu',
                           'ZS_Pivovarska_Zidka','CTR_Sokolska_Zidka')):return 'fences_walls'
    if o.name.startswith(('CTR_Lavicky_','CTR_Plochy_Sloupky','ZS_Pivovarska_Kose',
                           'ZS_Vstup_Lavice','ZS_Vstup_Sloup','DT_Bin','DT_Pole','DT_Seat',
                           'CTR_Stanice_Kos')):return 'furniture'
    if key.startswith('Public_') and any(part in o.name for part in (
            '_Bus pole_','_Tapered powder coated mast_','_Shelter back gla',
            '_Shelter side gla','_Bench slat_','_Concrete bearing piers_')):return 'furniture'
    return None

def append(v,rgb,k):
    if not len(v):return
    xyz=np.rint((v-bias)*factor)
    if not (xyz.min()>=0 and xyz.max()<65536):
        ok=((xyz>=0)&(xyz<65536)).all(axis=(1,2))
        v,xyz,rgb,k=v[ok],xyz[ok],rgb[ok],k[ok]
    table=np.zeros((len(v),3,10),np.uint8)
    table[:,:,:6]=np.ascontiguousarray(xyz,dtype='<u2').view(np.uint8)
    table[:,:,6:9]=rgb
    table[:,:,9]=k[:,None]
    tile=((v.mean(axis=1)-bias)//32).astype(np.int32)
    chunks.append((tile[:,0]*20+tile[:,2],table))

def tone(mat):
    if not mat:return [150,147,138,0]
    name=mat.name.lower()
    color=np.array(mat.diffuse_color[:3])
    rgb=np.round(255*np.clip(color,0,1)**(1/2.2)).astype(np.uint8)
    kind=0
    if any(w in name for w in ['glass','glaz','skyPane'.lower(),'solar','unlitpane']):kind=2
    if any(w in name for w in ('water','hladina','dt_pond','dt_stream')):kind=3
    if 'asphalt' in name:kind=4
    if any(w in name for w in ['pavers','sidewalk','paving','buff','setts']):kind=5
    if name=='pr_pane':kind=7
    if name.startswith('pr_paver'):kind=5
    return [*rgb,kind]

def push(o):
    mesh=o.data
    coords=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get('co',coords.ravel())
    matrix=np.asarray(o.matrix_world)
    world=(coords@matrix[:3,:3].T)+matrix[:3,3]
    coords=world[:,[0,2,1]]*[1,1,-1]
    terrain=o.name.startswith('DMR_')
    layer=o.get('source_layer','')
    walking=terrain or layer in ('Walk','Asphalt','Curb','Setts','Square') or o.name.startswith(
        ('DT_Deck','DT_Walk','CTR_Plochy_Pas','ZS_Vstup_Chodnik','ZS_Pivovarska_Dlazba','ZS_Pivovarska_Stani','ZS_Pivovarska_Prijezd'))
    walking |= (o.name.startswith('CTR_') and o.name.endswith('_Schody')) or o.name.startswith(
        ('CTR_Stanice_Pristup','CTR_Sokolska_Chodnik','ZS_Pivovarska_Propojeni'))
    if scene.get('photo_revision'):
        walking |= o.get('photo_group')=='CivicPavers' or (
            o.users_collection[0].name=='Station_Platform' and 'paving' in o.name)
    mesh.calc_loop_triangles()
    ids=np.empty((len(mesh.loop_triangles),3),np.int32)
    mesh.loop_triangles.foreach_get('vertices',ids.ravel())
    tri=coords[ids]
    center=tri.mean(axis=1)
    keep=(center[:,0]>box[0])&(center[:,0]<box[1])&(center[:,2]>box[2])&(center[:,2]<box[3])
    if not keep.any():return
    kind=barrier(o)
    if kind:
        counts[kind]+=1
        barriers.append(tri[keep][:,:,[0,2]].astype('<f4'))
    if walking:
        start=len(floor_v)
        floor_v.extend(world.tolist())
        floor_f.extend((ids[keep]+start).tolist())
    # Remove sub-centimetre fittings first and smaller triangles on secondary facades.
    if not walking:
        mag=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
        if o.get('photo_group') in ('Shelters','Bridge','Lifts'):
            # Preserve the small triangles forming direction boards and station lettering.
            keep &= mag>1e-8
        elif o.get('v07') and not o.get('centre_group'):keep &= (mag>.028)
        elif o.users_collection[0].name=='Station_Track':keep &= (mag>.024)
        else:keep &= mag>.00038
    if not keep.any():return
    pal=np.array([tone(slot.material)for slot in o.material_slots] or [[161,150,144,0]],np.uint8)
    ix=np.empty(len(ids),np.int32)
    mesh.loop_triangles.foreach_get('material_index',ix)
    colors=pal[np.minimum(ix[keep],len(pal)-1)]
    if terrain:
        attr=mesh.color_attributes.get('Landcover')
        if attr and attr.domain=='POINT':
            co=np.empty((len(attr.data),4),np.float32)
            attr.data.foreach_get('color',co.ravel())
            colors[:,:3]=np.clip(co[ids[keep],:3].mean(axis=1),0,1)**.46*255
        else:colors[:,:3]=[133,149,100]
        colors[:,3]=1
    append(tri[keep],colors[:,None,:3],colors[:,3])
    counts['mesh_triangles']+=int(keep.sum())

# Compact crowns for the interactive viewer, retaining each visible plant's centre and size.
def crowns(o,lo,hi):
    center=(lo+hi)*.5
    half=(hi-lo)*.5
    tree=o.get('dt_model','').startswith('Tree') or hi[2]-lo[2]>3.8
    verts=[];colors=[]
    def tri(a,b,c,rgb):
        verts.append((a,b,c));colors.append(rgb)
    def oval(p,r,base,sides=7):
        x,y,z=p
        u,v,w=r
        rings=[]
        for j,hgt in enumerate((-.56,.0,.62)):
            ring=[]
            for i in range(sides):
                a=2*math.pi*(i+j*.35)/sides
                d=rng.uniform(.84,1.1)*(.78 if j!=1 else 1)
                ring.append((x+u*math.cos(a)*d,y+v*math.sin(a)*d,z+w*(hgt+rng.uniform(-.16,.16))))
            rings.append(ring)
        paint=lambda gain:[int(k*gain)for k in base]
        for i in range(sides):
            tri(rings[2][i-1],rings[2][i],(x,y,z+w*.93),paint(rng.uniform(.95,1.08)))
            tri(rings[0][i],rings[0][i-1],(x,y,z-w),paint(.67))
            for j in (0,1):
                a,b=rings[j],rings[j+1]
                gain=.79+j*.15
                tri(a[i-1],a[i],b[i-1],paint(gain*rng.uniform(.82,1.14)))
                tri(b[i-1],a[i],b[i],paint(gain*rng.uniform(.82,1.14)))
    h=half[2]
    base=rng.choice([(62,100,51),(81,114,52),(69,93,55),(93,117,64),(70,105,42)])
    if tree:
        x,y,z=center
        trunks.append([x,-y,min(.23,h*.039)])
        for i in range(6):
            def trunk(j,t):
                r=min(.23,h*.039)*(1-t*.37)
                return (x+math.cos(math.pi*j/3)*r,y+math.sin(math.pi*j/3)*r,lo[2]+t*h*1.35)
            tri(trunk(i,0),trunk(i+1,0),trunk(i,1),(102,82,62))
            tri(trunk(i,1),trunk(i+1,0),trunk(i+1,1),(102,82,62))
        oval([x,y,z+h*.49],half*[.75,.75,.58],base,8)
        for j in range(7):
            a=j*2.399
            p=center+half*[.49*math.cos(a),.49*math.sin(a),rng.uniform(.08,.51)]
            oval(p,half*[.54,.54,rng.uniform(.37,.51)],base)
    else:
        # A world-space bounding box overestimates rotated hedges at corners.
        if o.get('dt_model','').startswith('Hedge'):
            half[:2]=np.minimum(half[:2]*.74,[.68,.64])
        else:half[:2]*=.84
        oval(center,half,base)
        for j in range(3):
            a=rng.uniform(-.4,.4)+j*2.094
            oval(center+half*[.52*math.cos(a),.52*math.sin(a),rng.uniform(.10,.41)],half*[.56,.54,.674],base,5)
    vs=np.array(verts)[:,:,[0,2,1]]*[1,1,-1]
    append(vs,np.asarray(colors,np.uint8)[:,None,:],np.full(len(vs),6,np.uint8))
    counts['trees' if tree else 'low_plants']+=1

for o in sorted(scene.objects,key=lambda o:o.name):
    if o.type!='MESH' or o.hide_render or not o.visible_get() or not len(o.data.polygons):continue
    co=np.array([o.matrix_world@Vector(p) for p in o.bound_box])
    lo,hi=co.min(axis=0),co.max(axis=0)
    if hi[0]<box[0] or lo[0]>box[1] or -hi[1]>box[3] or -lo[1]<box[2]:continue
    if o.get('dt_model') or o.get('source_layer')=='Foliage':
        crowns(o,lo,hi)
    else:
        push(o)
indices=np.concatenate([q[0]for q in chunks])
table=np.concatenate([q[1]for q in chunks])
order=np.argsort(indices,kind='stable')
table=table[order]
tiles=[]
for tile,i,n in zip(*np.unique(indices[order],return_index=True,return_counts=True)):
    # Bound the actual vertices. A triangle assigned by centroid can extend outside its tile.
    verts=np.ascontiguousarray(table[i:i+n,:,:6]).view('<u2').reshape(-1,3)
    lo,hi=verts.min(axis=0)/factor+bias,verts.max(axis=0)/factor+bias
    mid=(hi+lo)/2
    ext=(hi-lo)/2
    radius=float(np.linalg.norm(ext))
    tiles.append([*mid.tolist(),round(radius+.001,4),int(i)*3,int(n)*3])
assert sum(t[-1] for t in tiles)==len(table)*3
(OUT/'geometry.bin').write_bytes(table.tobytes())
np.concatenate(barriers).tofile(OUT/'barriers.bin')
np.asarray(trunks,dtype='<f4').tofile(OUT/'trunks.bin')
print('WALK GEOMETRY',len(table),len(tiles),counts,flush=True)
# A separate 50 cm field for the review camera. No physics or NavMesh modification.
tree=BVHTree.FromPolygons(floor_v,floor_f,all_triangles=True)
heights=np.full(((1216-north)*2+1,853),-32768,dtype='<i2')
for iz,row in enumerate(heights):
    for ix in range(len(row)):
        hit=tree.ray_cast((630+ix*.5,-north-iz*.5,90),(0,0,-1),180)[0]
        if hit is not None:row[ix]=round(hit.z*1000)
(OUT/'surface.bin').write_bytes(heights.tobytes())
assert (heights[12:-12,12:-12]!=-32768).mean()>.995
info=dict(tiles=tiles,triangles=len(table),stats=dict(counts),bounds=box)
if scene.get('photo_revision'):
    info.update(north=north,bias=int(bias[2]))
    info['photo']=json.loads((ROOT/'Geo/Photo/build.json').read_text('utf8'))['navigation']
(OUT/'index.json').write_text(json.dumps(info,separators=(',',':')),encoding='utf-8')
print('WALK HEIGHTS',int(heights.min()),int(heights.max()))

