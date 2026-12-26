"""Reversible P0 visual revision on the assembled school scene, Blender 4.3."""
from pathlib import Path
import bpy,bmesh,json,sys,math,hashlib,random
from math import sin,cos,pi,ceil
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Geo/Photo'
PLAN=json.loads((OUT/'plan.json').read_text())
S=bpy.context.scene
assert tuple(S['origin_en_bpv_m'])==tuple(PLAN['origin'])==(475997,5533933,425)
assert S['school_review'] and not S.get('photo_revision')
assert (S['horizontal_epsg'],S['vertical_epsg'])==(25833,8357)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def es(x,s,h=0):return V((x,-s,h))
def xyz(p):return [round(float(i),5) for i in [p.x,-p.y,p.z]]
rng=random.Random(761)
colors=dict(Coral='b96660',Slide='269563',Berry='c4353f',RedTin='9d4342',Steel='d7d9d4',Zinc='898e91',Iron='344153',Dark='293238',Light='f4f4ec',Pane='8fb9b6',
            Glass='62919a',Sun='ffce25',Sign='154f90',Oak='795444',Larch='a56950',Rust='9b6047',Grate='777b7a',
            Cream='e3ded0',Clay='b08580',Rose='d88c71',Pale='e1d4bb',Shade='77756e',Paver='ae8d7a',
            Paver2='b89984',Paver3='917268',Moss='52693b',Leaf='6d893f',Petal='a7454e',Sand='b7ad9a',
            White='f2eedd',Screen='235e5e',Boards='584739',Shingle='413e39',Gravel='9b9186',Hedge='426035')
M={}
for k,c in colors.items():
    m=bpy.data.materials.new('PR_'+k)
    col=[(int(c[i:i+2],16)/255.)**2.2 for i in (0,2,4)]+[1.]
    m.use_nodes=True;m.diffuse_color=col
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=col
    m.roughness=.24 if k in ('Glass','Pane') else .47 if k in ('Iron','Steel','Zinc','Grate') else .82
    m.metallic=.38 if k in ('Steel','Zinc','Grate','Iron') else 0
    for field in ('Roughness','Metallic'):node.inputs[field].default_value=getattr(m,field.lower())
    if k=='Pane':
        node.inputs['Alpha'].default_value=.32
        m.diffuse_color=col[:3]+[.32]
    M[k]=m
spare=[]; replacements=[]; G={}; stats=Counter()
def hide(o):
    assert not o.hide_render and o.name not in spare
    spare.append(o.name)
    o.hide_render=True;o.hide_set(True);o.hide_viewport=True

def surfaces(select):
    verts=[];faces=[]
    for o in S.objects:
        if o.type!='MESH' or o.hide_render or not select(o):continue
        i=len(verts);verts.extend([o.matrix_world@v.co for v in o.data.vertices])
        faces.extend([tuple(i+j for j in f.vertices) for f in o.data.polygons])
    return BVHTree.FromPolygons(verts,faces)
ground=surfaces(lambda o:o.name.startswith('DMR_') or o.get('source_layer','') in ('Walk','Asphalt','Curb','Setts','Square'))
peron=surfaces(lambda o:o.users_collection[0].name=='Station_Platform' and 'paving' in o.name)
def level(p,t=ground):
    hit=t.ray_cast(V((p.x,p.y,45)),-Z,100)[0]
    if hit is None:raise ValueError(('no surface',xyz(p)))
    return hit.z
def on(p,extra=0,t=ground):return V((p.x,p.y,level(p,t)+extra))
def flat(p):return V((p.x,p.y,0))
def axis(a,b):return flat(b-a).normalized()
def side(u):return Z.cross(u).normalized()
def group(name):
    global batch
    batch=name
def face(pts,mat):
    k=(batch,'Solid' if mat!='Pane' else 'Pane')
    v,f,m=G.setdefault(k,([],[],[]))
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).length<1.e-7:return
    f.append(tuple(range(len(v),len(v)+len(pts))))
    v.extend(pts);m.append(mat)
def prism(bottom,top,k):
    face(bottom[::-1],k);face(top,k)
    for i in range(len(top)):
        face([bottom[i-1],bottom[i],top[i],top[i-1]],k)
def box(p,w,d,h,k,u=X):
    a=flat(u).normalized()*w/2;b=side(u)*d/2
    pts=[p-a-b,p+a-b,p+a+b,p-a+b]
    prism([q-Z*h/2 for q in pts],[q+Z*h/2 for q in pts],k)
def beam(a,b,w,h,k):
    if (b-a).length<.001:return
    u=(b-a).normalized()
    v=side(u) if abs(u.z)<.999 else u.cross(Y).normalized()
    t=u.cross(v);v*=w/2;t*=h/2
    offsets=[-v-t,v-t,v+t,-v+t]
    prism([a+d for d in offsets],[b+d for d in offsets],k)
def pipe(a,b,r,k,n=8,r2=None):
    if (b-a).length<.001:return
    u=(b-a).normalized();v=side(u) if abs(u.z)<.999 else u.cross(Y).normalized()
    t=u.cross(v)
    ring=[v*cos(j*pi*2/n)+t*sin(j*pi*2/n) for j in range(n)]
    prism([a+d*r for d in ring],[b+d*(r if r2 is None else r2) for d in ring],k)
def pave(a,b,w,k,extra=.025):
    n=ceil((a-b).length/.38);v=side(axis(a,b))
    for j in range(n):
        p=a.lerp(b,j/n);q=a.lerp(b,(j+1)/n)
        face([on(x,extra)for x in (p-v*w/2,q-v*w/2,q+v*w/2,p+v*w/2)],k)
def label(p,u,text,height,k='White'):
    # Simple lettering baked to triangles. No images or live departures.
    ft=bpy.data.curves.new('Sign','FONT')
    ft.body=text;ft.align_x='CENTER';ft.align_y='CENTER';ft.size=height;ft.resolution_u=3
    ob=bpy.data.objects.new('Lettering',ft);S.collection.objects.link(ob)
    bpy.context.view_layer.update()
    mesh=ob.to_mesh()
    pts=[p+u*v.co.x+Z*v.co.y for v in mesh.vertices]
    for tri in mesh.loop_triangles:face([pts[i]for i in tri.vertices],k)
    ob.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(ft)
def flush():
    root=bpy.data.collections.new('PR76');S.collection.children.link(root)
    for (name,kind),(v,f,mats) in G.items():
        key='PR76_'+name+'_'+kind
        anchor=V(tuple(round(sum(p[i] for p in v)/len(v),2)for i in range(3)))
        me=bpy.data.meshes.new(key);me.from_pydata([p-anchor for p in v],[],f)
        if me.validate():raise ValueError(key)
        keys=list(dict.fromkeys(mats))
        for k in keys:me.materials.append(M[k])
        me.polygons.foreach_set('material_index',[keys.index(k) for k in mats])
        me.update()
        uv=me.uv_layers.new(name='Surface_m')
        for poly in me.polygons:
            n=max(range(3),key=lambda j:abs(poly.normal[j]))
            for i in poly.loop_indices:
                p=me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv=(p[(n+1)%3],p[(n+2)%3])
        o=bpy.data.objects.new(key,me);o.location=anchor;root.objects.link(o)
        o['photo_group']=name;o['approximate']=True
    bpy.context.view_layer.update()

def guard():
    # Digest the original source geometry, including the hidden originals.
    import numpy as np
    sig=hashlib.sha256(); count=0
    for o in sorted(S.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.get('photo_group'):continue
        sig.update(o.name.encode());sig.update(np.asarray(o.matrix_world,dtype='<f4').tobytes())
        for data,prop,n,dt in [(o.data.vertices,'co',3,'<f4'),(o.data.loops,'vertex_index',1,'<i4')]:
            a=np.empty(len(data)*n,dtype=dt);data.foreach_get(prop,a);sig.update(a.tobytes())
        count+=1
    return [count,sig.hexdigest()]
original=guard()
def path(k):return [es(*p) for p in PLAN['routes'][str(k)]]


DECK=-7.55
nav=[]
def rail(a,b,iron='Iron',mesh=True):
    beam(a+Z*1.22,b+Z*1.22,.058,.054,iron)
    beam(a+Z*.91,b+Z*.91,.048,.045,iron)
    if mesh:
        for i in range(1,9):beam(a+Z*(i*.105),b+Z*(i*.105),.012,.013,'Zinc')
        for i in range(1,ceil((b-a).length/.19)):
            p=a.lerp(b,i/ceil((b-a).length/.19))
            beam(p+.08*Z,p+.915*Z,.011,.011,'Zinc')
    beam(a,a+Z*1.24,.058,.058,iron)
    beam(b,b+Z*1.24,.058,.058,iron)
def canopy(a,b,w,k,rise=.29):
    v=side(axis(a,b))
    def rib(p,i):return p+v*w*(i/8-.5)+Z*(1-(i/4-1)**2)*rise
    for i in range(8):
        face([rib(a,i),rib(b,i),rib(b,i+1),rib(a,i+1)],k)
        beam(rib(a,i),rib(a,i+1),.065,.068,'Steel')
    for i in [0,4,8]:beam(rib(a,i),rib(b,i),.087,.104,'Steel')
def lift(at,u,z):
    group('Lifts')
    v=side(u)
    base=at+Z*z;top=at+Z*(DECK+2.8)
    for t in [-1,1]:
        for d in [-1,1]:
            delta=u*1.09*t+v*1.04*d
            beam(base+delta-Z*.21,top+delta,.112,.112,'Zinc')
        for a,b in [(base+u*1.08*t,top+u*1.08*t),(base+v*1.03*t,top+v*1.03*t)]:
            p=u if abs((a-base).dot(u))<.5 else v
            if (a-base).dot(u)<.9:
                box((a+b)/2,2.1,.048,b.z-a.z,'Pane',p)
                for k in range(3):
                    x=a.lerp(b,k/3);y=a.lerp(b,(k+1)/3)
                    for d in [-1,1]:beam(x+p*d,y-p*d,.042,.044,'Steel')
    box(top,2.46,2.37,.17,'Zinc',u)
    box(base+.5*(top-base)-u*.64,1.63,.43,top.z-z,'Shade',v)
    for h in [z,DECK]:
        p=at+Z*h+u*1.085
        for sign in (-1,1):box(p+sign*v*.405+Z*1.06,.79,.07,2.12,'Zinc',v)
        for sign in (-1,1):box(p+sign*v*.88+Z*1.117,.12,.15,2.235,'Iron',v)
        box(p+Z*2.18,1.83,.11,.14,'Iron',v)
        box(p+Z*2.41,1.12,.15,.28,'Sign',v)
        label(p+Z*2.41+u*.081,v,'VÝTAH',.186)
    for i in range(5):box(base+(top-base)*i/5,2.22,2.18,.076,'Zinc',u)
    stats['lift_shafts']+=1
def stairs(key,start,end,width,landing):
    group('Stairs')
    line=path(key)
    if key=='367956649':line.reverse()
    if key=='196689677':
        # Bevel the sharp junction between the landing and the spiral within its width.
        # Allow room for the shaft. OSM is a walking line, not the inner stair stringer.
        shaft=es(902.04,887.54)
        for i in range(2,len(line)-1):
            delta=line[i]-shaft
            if delta.length<2.45:line[i]=shaft+delta.normalized()*2.45
        c=line[1]
        line[1:2]=[c+axis(c,line[0])*.65,c+axis(c,line[2])*.65]
        landing=(line[1]-line[0]).length+(line[2]-line[1]).length
    branch=key in ('375916696','375916699')
    if branch:
        landing=2.65
        line.insert(1,line[0]+axis(line[0],line[-1])*landing)
    lengths=[(b-a).length for a,b in zip(line,line[1:])]
    total=sum(lengths);dist=0
    sidev=[side(axis(line[max(0,i-1)],line[min(i+1,len(line)-1)]))for i in range(len(line))]
    def z(d):return start+(end-start)*max(0,(d-landing)/(total-landing))
    for j,(a,b,ln) in enumerate(zip(line,line[1:],lengths)):
        d1,d2=dist,dist+ln;dist=d2
        n=max(1,math.ceil(abs(z(d2)-z(d1))/.168))
        def tread(t,s):return a.lerp(b,t)+sidev[j].lerp(sidev[j+1],t).normalized()*s
        for i in range(n):
            t=i/n;u=(i+1)/n
            h=z(d1+t*ln)
            pts=[tread(r,s*width/2)+Z*h for r,s in [(t,-1),(u,-1),(u,1),(t,1)]]
            prism([p-Z*.092 for p in pts],pts,'Grate')
            if i%10==0 or i==n-1:
                beam(pts[1]+Z*.005,pts[2]+Z*.005,.065,.01,'Sun')
            if n>1:stats['stair_treads']+=1
        for sign in [-1,1]:
            if j==0 and (branch or (key=="196689677" and sign==1)):continue
            count=math.ceil(ln/1.53)
            for i in range(count):
                def edge(q):return tread(q,sign*width/2)+Z*z(d1+ln*q)
                l,r=edge(i/count),edge((i+1)/count)
                beam(l-.095*Z,r-.095*Z,.117,.235,'Steel')
                rail(l,r,'Iron' if key=='196689677' else 'Steel')
        nav.append([xyz(a+Z*z(d1)),xyz(b+Z*z(d2)),width/2-.22,key])
    if key!='196689677':
        for t in [.36,.69]:
            p=line[0].lerp(line[-1],t)
            v=side(axis(line[0],line[-1]))
            for sign in [-1,1]:
                q=p+v*sign*(width/2-.1)
                beam(on(q,-.21),q+Z*(z(t*total)-.09),.163,.163,'Steel')
def station():
    for k in ['Public_Bridge_LOD0','Public_Canopy_LOD0','Public_StationSign_LOD0']:
        for o in bpy.data.collections[k].objects:
            if o.type=='MESH' and not o.hide_render:hide(o)
    group('Bridge')
    points=path('196689676')[::-1]
    a,b=points[0],points[-1]
    u=axis(a,b);v=side(u)
    for l,r in zip(points,points[1:]):
        nav.append([xyz(l+Z*DECK),xyz(r+Z*DECK),1.08,'196689676'])
    # Follow the changes in the registered centreline. Share edge vertices at the bends.
    joints=[side(axis(points[max(0,i-1)],points[min(len(points)-1,i+1)]))for i in range(len(points))]
    for j,(l,r) in enumerate(zip(points,points[1:])):
        span=(r-l).length
        count=ceil(span/.196)
        def P(t,d,h):return l.lerp(r,t)+joints[j].lerp(joints[j+1],t).normalized()*d+Z*(DECK+h)
        for i in range(count):
            corners=[P(t,d,0) for t,d in [(i/count,-1.46),((i+1)/count,-1.46),((i+1)/count,1.46),(i/count,1.46)]]
            prism([p-.139*Z for p in corners],corners,['Boards','Oak','Boards'][i%3])
            if i:
                beam(corners[0]+Z*.002,corners[3]+Z*.002,.01,.006,'Dark')
        n=ceil(span/2.42)
        for i in range(n):
            t=i/n;q=(i+1)/n
            canopy(P(t,0,2.59),P(q,0,2.59),3.41,'Pane')
            for sign in (-1,1):
                d=sign*1.415
                # Platform 1 leaves to the east, platform 2 to the west.
                opened=(j==0 and i==0 and sign==-1) or (
                    j==0 and i==n-1 or j==1 and i in (0,n-1) or j==2 and i==0)
                beam(P(t,d,-.17),P(q,d,-.17),.19,.25,'Steel')
                beam(P(t,d,2.53),P(q,d,2.53),.14,.16,'Steel')
                if opened:continue
                rail(P(t,d,0),P(q,d,0),'Steel')
                beam(P(t,d,-.2),P(t,d,2.59),.095,.095,'Steel')
                beam(P(t,d,-.09 if i%2 else 2.5),P(q,d,2.5 if i%2 else -.09),.147,.134,'Steel')
        if span>8:
            box(P(.48,0,2.31),1.12,.095,.34,'Dark',v)
            for s in [-1,1]:beam(P(.48,s*.42,2.42),P(.48,s*.42,2.77),.025,.025,'Iron')
            for sign in [-1,1]:label(P(.48,0,2.31)+u*sign*.052,v*sign,'1   •   2',.19)
    for key in ['375916696','375916699']:
        A,B=path(key)
        U=axis(A,B)
        for sign in [-1,1]:
            q=A+side(U)*sign*1.24
            beam(on(q,-.14),q+Z*(DECK-.12),.233,.25,'Steel')
        stairs(key,DECK,level(B,peron)+.015,2.03,0)
    stairs('196689677',DECK,level(path('196689677')[-1])+.015,1.68,(path('196689677')[1]-a).length)
    stairs('367956649',DECK,level(path('367956649')[0])+.015,2.14,0)
    group('Bridge')
    box(a-u*.58+Z*(DECK-.08),1.16,2.26,.16,'Boards',u)
    shaft=es(902.04,887.54)
    lift(shaft,axis(shaft,a),level(a))
    lift(b+v*2.56,-v,level(b))
    for key,shift in [('375916696',4.24),('375916699',3.13)]:
        A,B=path(key);U=axis(A,B)
        center=A-U*shift
        lift(center,U,level(center,peron))
        if shift>2.5:
            group('Bridge')
            box(A-U*((shift-1.08)/2)+Z*(DECK-.08),shift-1.08,2.25,.16,'Boards',U)
            nav.append([xyz(A+Z*DECK),xyz(center+U*1.19+Z*DECK),.86,'lift'])
    group('Shelters')
    for row in PLAN['roofs']:
        l,r=[es(*p) for p in row['ends']]
        if row['platform']=='367958156':l,r=r,l
        U=axis(l,r);D=side(U);length=(r-l).length
        def pos(d):return l+U*d
        def roof(d):
            f=max(0,min(1,(d-12)/18))
            return pos(d)+Z*(-4.84-5.62*(f*f*(3-2*f)))
        for i in range(int(length)):
            a1=roof(i);a2=roof(i+1)
            for sign in [-1,1]:
                v1=a1+D*sign*2.38+Z*.38;v2=a2+D*sign*2.38+Z*.38
                face([a1,a2,v2,v1],'Steel')
                beam(v1,v2,.089,.136,'Zinc')
                if i%3==0:beam(a1,v1,.081,.11,'Zinc')
            beam(a1,a2,.28,.138,'Zinc')
        for d in [12,19,27,34,41,48,55,62]:
            p=pos(d);q=roof(d)
            for sign in ([-1,1] if d<26 else [0]):
                v0=D*sign*1.33
                beam(on(p+v0,-.1,peron),q+v0-Z*.14,.16,.17,'Steel')
                for t in ([-1,1] if sign==0 else [sign]):
                    beam(q+v0-Z*1.1,q+D*t*2.23+Z*.24,.141,.15,'Steel')
                    stats['canopy_braces']+=1
        for d in [32,57]:
            p=on(pos(d),0,peron)
            for i in (-1,1):pipe(p+U*i*1.2,p+U*i*1.2+Z*2.97,.048,'Steel')
            box(p+Z*2.65,2.73,.125,.552,'Sign',U)
            for sign in [-1,1]:label(p+Z*2.65-D*sign*.07,U*sign,'Strančice',.365)
            for i in range(3):
                c=p+U*(i-1)*.609
                box(c+Z*.48,.565,.48,.071,'Zinc',U)
                box(c+Z*.752+D*.232,.555,.057,.52,'Zinc',U)
                for t in [-1,1]:box(c+U*t*.21+Z*.246,.05,.39,.45,'Iron',U)
        stats['shelters']+=1


def copy_layer(o,kind):
    c=o.copy();c.data=o.data.copy();c.name='PR76_'+o.name
    o.users_collection[0].objects.link(c)
    c['photo_group']=kind
    replacements.append([o.name,c.name])
    hide(o)
    return c

def courtyard():
    # Keep the RUIAN building above the covered passage. Only clip copies below its lintel.
    a,b=[es(*p) for p in PLAN['passage']]
    u=axis(a,b);v=side(u)
    width=2.43
    mid=a.lerp(b,.49)
    bottom=level(mid)
    ceiling=bottom+2.74
    boxes=[(a,u),(b,-u),(mid-v*width/2,v),(mid+v*width/2,-v),(mid+Z*ceiling,-Z)]
    def inside(p):return all((p-x).dot(n)>-.00005 for x,n in boxes)
    for o in list(bpy.data.collections['Obecni_Dum'].objects):
        if o.type!='MESH' or o.hide_render:continue
        bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
        if any(all((p.co-x).dot(n)<0 for p in bm.verts)for x,n in boxes):
            bm.free();continue
        for x,n in boxes:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=x,plane_no=n,dist=.00001)
        remove=[f for f in bm.faces if inside(f.calc_center_median())]
        if remove:
            bmesh.ops.delete(bm,geom=remove,context='FACES')
            if bm.faces:
                c=copy_layer(o,'CivicShell')
                bm.transform(c.matrix_world.inverted())
                bm.to_mesh(c.data);c.data.update()
            else:hide(o)
            stats['passage_cut_layers']+=1
        bm.free()
    assert stats['passage_cut_layers']
    group('Civic')
    # The roof line and two public noticeboards follow the opening; no real postings.
    m=es(918.64,922.14)
    box(m+Z*(ceiling+.072),5.18,2.52,.164,'Oak',u)
    for side0 in [-1,1]:
        box(m+v*side0*1.235+Z*(ceiling-1.6),5.15,.135,3.23,'Cream',u)
        for t in [-2.56,2.56]:
            box(m+u*t+v*side0*1.165+Z*(ceiling-1.46),.172,.163,2.94,'Larch',u)
        c=m+v*side0*1.124+Z*(bottom+1.54)
        box(c,2.91,.083,1.02,'Zinc',u)
        box(c-v*side0*.054,2.82,.024,.954,'Shade',u)
        for j in range(7):
            box(c+u*(j-3)*.389-v*side0*.074+Z*(.07 if j%2 else -.082),.323,.012,.51,'White' if j!=3 else 'Pale',u)
    for t in [-1.4,1.4]:box(m+u*t+Z*(ceiling-.048),.25,.25,.085,'Light',u)
    for p,q in [(es(921.1,923.18),es(923.36,925.38)),(es(919.33,924.93),es(921.36,927.16)),
                (es(923.38,925.47),es(928.88,920.12)),(es(917.49,919.47),es(912.23,913.77))]:
        w=axis(p,q);n=side(w);ln=(q-p).length
        for j in range(ceil(ln/1.53)):
            a1=p.lerp(q,j/ceil(ln/1.53));b1=p.lerp(q,(j+1)/ceil(ln/1.53))
            for z in [bottom+.22,bottom+1.32,bottom+2.5,bottom+3.68]:
                box((a1+b1)/2+Z*(z+.55),(b1-a1).length,.101,1.09,'Glass',w)
                beam(a1+Z*z,b1+Z*z,.193,.119,'Larch')
            for d in [a1,b1]:beam(on(d,-.06),d+Z*(bottom+4.94),.14,.176,'Larch')
        beam(p+Z*(bottom+4.89),q+Z*(bottom+4.89),.205,.195,'Iron')
        if ln<4:
            for ss in [-1,1]:
                beam(p+Z*(bottom+.12)+ss*n*.12,q+Z*(bottom+4.81)+ss*n*.12,.167,.177,'Larch')
    group('CivicPavers')
    # Separate draped pavers from protected source terrain and keep access to the street.
    for i in range(-10,21):
        for j in range(-18,17):
            c=es(911.4,918.35)+u*(i*.5)+v*((j+.25*(i%2))*.29)
            along=(c-a).dot(u); across=abs((c-a).dot(v))
            if not ((c-es(911.4,918.35)).length<4.96 or (-1.9<along<12.15 and across<1.38)):continue
            base=[on(c+u*dx+v*dy,.042)for dx,dy in [(-.25,-.145),(.25,-.145),(.25,.145),(-.25,.145)]]
            face(base,rng.choice(['Paver','Paver2','Paver','Paver3']))
    pave(a-u*2.7,b+u*.44,2.31,'Paver',.032)
    group('Well')
    p=on(es(*PLAN['well']),.062)
    for z,r,h,k in [(-.081,1.19,.124,'Shade'),(.02,.892,.64,'Boards'),(.633,.95,.092,'Shingle'),(.726,.807,.041,'Dark')]:
        pipe(p+Z*z,p+Z*(z+h),r,k,8)
    for j in range(8):
        d=V((cos(pi*j/4),sin(pi*j/4),0))
        beam(p+d*.88,p+d*.88+Z*.66,.057,.044,'Dark')
    for s in [-1,1]:
        c=p+v*s*.72
        beam(c+Z*.691,c+Z*2.47,.137,.137,'Boards')
        for d in [-1,1]:beam(c+Z*1.7,c+Z*2.34+u*d*.63,.075,.075,'Boards')
    center=p+Z*1.56
    pipe(center-v*1.02,center+v*1.02,.083,'Oak')
    wheel=center+v*.85
    for i in range(32):
        def spoke(j):return u*cos(pi*j/16)+Z*sin(pi*j/16)
        beam(wheel+spoke(i)*.611,wheel+spoke(i+1)*.611,.068,.071,'Shingle')
        if i%4==0:beam(wheel,wheel+spoke(i)*.614,.047,.044,'Boards')
    for j in range(4):pipe(p+Z*(2.28+.228*j),p+Z*(2.54+.228*j),1.35-j*.294,'Shingle',8,1.012-j*.294)
    pipe(p+Z*3.2,p+Z*3.62,.147,'Boards',8,.012)
    for j in range(24):
        d=V((cos(j*2.4),sin(j*2.4),0))
        base=p+d*(.69*rng.random())+Z*.76
        pipe(base,base+Z*.17,.118,'Moss',6,.061)
        if j%2:pipe(base+Z*.136,base+Z*.205,.051,'Petal',6)
    stats['wells']+=1

def square():
    group('Corner')
    # Keep original arcade and windows. Rebuild only the three undersized bow balconies.
    for k in ['Balkony','Zasteny']:hide(S.objects['CTR_Sever_'+k])
    for key,mat in [('CTR_Sever_Omitka','Cream'),('CTR_Sever_Pilire','Clay'),('CTR_Sever_Oblouky','Clay'),
                    ('CTR_Sever_Podhled','Clay'),('Tiled roof.002','Boards')]:
        c=copy_layer(S.objects[key],'NorthFront')
        for slot in c.material_slots:slot.material=M[mat]
    a,p,b=[es(*v)for v in PLAN['corner']]
    u=axis(p,a);v=axis(p,b)
    # Reverse the rounded edge around the outside of the two perpendicular faces.
    for j in range(3):
        h=-8.20+j*2.39
        edge=[p+u*3.22,p+u*3.22-v*1.19]+[
            p-u*1.19*sin(i*pi/32)-v*1.19*cos(i*pi/32) for i in range(17)]+[p-v*(-2.35)-u*1.19,p+v*2.35]
        edge=[c+Z*h for c in edge]
        for c,d in zip(edge,edge[1:]):
            prism([p+Z*(h-.189),c-Z*.189,d-Z*.189],[p+Z*h,c,d],'Cream')
            for h0 in [.065,1.01]:pipe(c+Z*h0,d+Z*h0,.026,'Zinc',6)
            count=ceil((c-d).length/.127)
            for i in range(count):
                q=c.lerp(d,i/count)
                pipe(q,q+Z*1.014,.016,'Zinc',5)
            if j==0:
                t=flat((c+d)/2-p).normalized()*.03
                def top(q):return .648+.172*cos((q-p).dot(u)*1.24+.4)
                face([c+t+Z*.12,d+t+Z*.12,d+t+Z*top(d),c+t+Z*top(c)],'Screen')
        stats['corner_balconies']+=1
    # Public bench between the piers.
    q=on(p+u*1.77-v*.41,.02)
    for i in [-1,1]:
        beam(q+u*i*.841-Z*.07,q+u*i*.841+Z*.89,.063,.078,'Steel')
    for j in range(4):box(q+Z*.51-v*(.07+j*.101),1.89,.092,.057,'Boards',u)
    for j in range(3):box(q+Z*(.633+j*.109),1.9,.064,.089,'Oak',u)

def intersection():
    # Existing crosswalk remains. Add the inset gutter, kerb returns and low inner verge.
    group('Junction')
    c=es(*PLAN['crossing']);d=axis(c,es(890.8,998.9));v=side(d)
    for i in [-1,1]:
        m=c+v*(PLAN['width']/2+.082)*i
        for a,b in [(-6,-1.98),(-1.98,1.98),(1.98,5.4)]:
            k=ceil(b-a)
            for t in range(k):
                p=m+d*(a+(b-a)*t/k);q=p+d*((b-a)/k)
                beam(on(p,.033 if a==-1.98 else .083),on(q,.033 if a==-1.98 else .083),.179,.136,'Sand')
        for j in [-1,1]:
            p=m+d*j*2.63-v*i*.32
            box(on(p,.04),.532,.34,.031,'Iron',d)
            for k in range(7):box(on(p+(k-3)*d*.068,.06),.028,.324,.018,'Zinc',d)
    pts=[es(*p) for p in PLAN['island']]
    center=sum(pts,V((0,0,0)))/len(pts)
    for p,q in zip(pts,pts[1:]+pts[:1]):
        k=ceil((p-q).length/.55)
        for i in range(k):
            l,r=p.lerp(q,i/k),p.lerp(q,(i+1)/k)
            beam(on(l,.074),on(r,.074),.185,.147,'Sand')
            face([on(l,.085),on(r,.085),on(center,.13)],'Moss')
    for i in range(6):
        base=on(es(893.32,1013.32+i*.91),.107)
        pipe(base,base+Z*.48,.438,'Hedge',8,.39)
        pipe(base+Z*.48,base+Z*.609,.396,'Moss',8,.21)
    stats['green_island']=1
def run():
    station();courtyard();square();intersection()
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import north
    north.build(sys.modules[__name__])
    flush()
    assert original==guard()
    objects=[o for o in S.objects if o.get('photo_group')]
    S['photo_revision']='0.7.6'
    report=dict(origin=PLAN['origin'],original=original,counts=dict(stats),hidden=spare,substitutions=replacements,
                objects=[o.name for o in objects],triangles=sum(len(o.data.loop_triangles) for o in objects),navigation=nav)
    (OUT/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    path=ROOT/'Saved/Photo/Strancice_V076.blend'
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    print('BUILD OK',stats,len(spare),len(objects),report['triangles'])
if __name__=='__main__':run()
