"""Outdoor school revision on an intact copy of the centre. All dimensions in metres."""
import sys,math,random
from pathlib import Path
from collections import Counter
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Centre')]
from school_views import SHOTS
from render_centre import c,camera
from exterior import P,Wall,Z,material,geo,pave
from check_centre import check as check_centre

sc=bpy.context.scene
assert sc.get('centre_review') and not sc.get('school_review')
prior=c.read(c.ROOT/'Geo/Centre/build.json')
check_centre(sc,prior)
OUT=c.ROOT/'Geo/School'
data=c.read(OUT/'plan.json')
assert tuple(data['origin_en_bpv_m'])==tuple(sc['origin_en_bpv_m'])==c.ORIGIN
assert data['area_error_m2']<1.e-5
P.update(HallYellow='#e6ac21',BlueClad='#8baac5',DarkRed='#6b4437',OldWall='#d9c7aa',
         WarmWhite='#efede6',Graphite='#50565c',FrameGrey='#818b93',Solar='#273747',
         Wire='#325946',Gate='#3f504e',Kerb='#aaa595',ThinLeaf='#47622f',GrassStrip='#6c8046',
         Notice='#c6b99b',RedRing='#cf2924',SkyPane='#86a4b9',GlassShade='#374956')
rng=random.Random(2418)
U,V=[c.b((*q,0)) for q in data['basis']]
O=c.b((*data['origin'],0))
shape=[c.b((*q,0)) for q in data['shape_es_m']]
def uv(u,v,z=0):return O+U*u+V*v+Z*z
def local(p):return (p-O).dot(U),(p-O).dot(V)
def flags(o):
    return o.name.startswith('DMR_') or o.get('source_layer') in ('Asphalt','Walk','Setts','Curb') or o.name.startswith('DT_Walk_Pivovarska')
def surface():
    coords=[];faces=[]
    for o in sc.objects:
        if o.type!='MESH' or not flags(o) or o.hide_render:continue
        lo,hi=geo.volume(o)
        if lo[0]>787 or hi[0]<650 or lo[1]>-1060 or hi[1]<-1200:continue
        n=len(coords)
        coords.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(n+i for i in p.vertices)for p in o.data.polygons)
    return BVHTree.FromPolygons(coords,faces)
ground_mesh=surface()
def ground(p):
    q=ground_mesh.ray_cast(Vector((p.x,p.y,100)),-Z,200)[0]
    assert q is not None,p
    return q.z
def on(u,v,lift=0):
    p=uv(u,v)
    return p+Z*(ground(p)+lift)
root=c.collection('Škola · 18. 12. 2026')
groups={}
features=[];hidden=[];instances=[];counts=Counter()
def group(name):
    if name not in groups:groups[name]=c.collection('ZS_'+name,root)
    return groups[name]
def record(o,key,refs):
    c.collect(o,group(key))
    o.name='ZS_'+key+'_'+o.name
    o['school_group']=key
    o['collision']=False
    o['ref_id']='14545942' if key=='Skola' else ''
    lo,hi=geo.volume(o)
    features.append(dict(id=o.name,group=key,sources=refs,precision='C',ruian=o['ref_id'],
                         bounds_es_m=[round(x,4)for x in [lo[0],-hi[1],lo[2],hi[0],-lo[1],hi[2]]]))
def emit(g,key,refs):
    original=geo.material
    geo.material=material
    try:obs=g.build()
    finally:geo.material=original
    for o in obs:record(o,key,refs)
def hide(o):
    hidden.append(o.name)
    o.hide_viewport=True;o.hide_render=True
def reuse_west(g):
    # Keep the older pitched wing exactly up to the join defined by RU vertices 3 and 48.
    cut=shape[3]
    normal=Z.cross(shape[48]-cut).normalized()
    assert normal.dot(U)>.99
    seam=Wall(g,shape[3],shape[48])
    seam.box('Napojeni',seam.w/2,-.028,12.305,seam.w,.051,1.66,'OldWall')
    for old in list(bpy.data.collections['ZS_Emila_Kolbena'].objects):
        if old.type!='MESH':continue
        if min((old.matrix_world@Vector(v)-cut).dot(normal) for v in old.bound_box)<0:
            bm=bmesh.new()
            bm.from_mesh(old.data)
            bm.transform(old.matrix_world)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                  dist=.0002,plane_co=cut,plane_no=normal,clear_outer=True)
            if bm.faces:
                if old.name=='School roof massing':
                    # Close the exposed upper profile where the low annex meets the older roof.
                    for e in bm.edges:
                        pts=[v.co.copy() for v in e.verts]
                        if not all(abs((p-cut).dot(normal))<.001 for p in pts):continue
                        a,b=sorted([((p-cut).dot(seam.t),max(13.13,p.z)) for p in pts])
                        if b[0]-a[0]<.001 or max(a[1],b[1])<13.14:continue
                        seam.face('Stit',[(a[0],13.125),(b[0],13.125),b,a],-.008,'OldWall')
                me=bpy.data.meshes.new('West_'+old.name)
                for slot in old.material_slots:
                    m=slot.material
                    if old.name=='School roof massing':m=material('Tile')
                    elif m.name.startswith('LimeWhite'):m=material('OldWall')
                    me.materials.append(m)
                bm.to_mesh(me)
                me.update()
                obj=bpy.data.objects.new('West_'+old.name,me)
                sc.collection.objects.link(obj)
                record(obj,'Skola',['RU','ORT','Z25A'])
            bm.free()
        hide(old)
    for name in ['DT_SchoolInfill','Facade_03_05_School_L0']:
        hide(sc.objects[name])

def shell(g,key,z):
    section=data['sections'][key]
    for tri in section['triangles']:
        pts=[c.b((*p,z)) for p in tri]
        if (pts[1]-pts[0]).cross(pts[2]-pts[0]).z<0:pts.reverse()
        g.face('Strecha_'+key,pts,'Bedding')
    ids=section['indices']
    for i,j in zip(ids,ids[1:]+ids[:1]):
        f=Wall(g,shape[i],shape[j])
        f.face('Obvod_'+key,[(0,.8),(f.w,.8),(f.w,z),(0,z)],0,'WarmWhite')
        f.box('Atika',f.w/2,-.038,z+.092,f.w+.008,.12,.199,'WarmWhite')
        f.box('Oplechovani',f.w/2,-.038,z+.209,f.w+.065,.18,.036,'Zinc')
        f.box('Sokl',f.w/2,.006,2.52,f.w,.048,3.54,'Kerb')
    for arr in data['solar']:
        if arr['wing']!=key:continue
        for u,w,intensity in arr['cells']:
            p=uv(u,w,z+.178)
            g.box('FV_Ram',p,(1.026,1.694,.083),'FrameGrey',U)
            g.box('FV_Panely',p+.048*Z,(.983,1.651,.021),'Solar',U)
            for s in [-.58,.58]:g.box('FV_Nosnik',p+V*s-Z*.108,(.8,.058,.14),'Graphite',U)
            counts['solar_modules']+=1
def band(f,k,z,h,width,n,out=.065):
    u0=(f.w-width)/2
    f.box(k,u0+width/2,out,z,width+.08,.06,h+.07,'Graphite')
    for i in range(n):
        pos=u0+width*(i+.5)/n
        t=rng.choice(['Glass','PaleGlass','PaleGlass','SkyPane','GlassShade'])
        f.box(k,pos,out+.035,z,width/n-.07,.023,h-.104,t)
        f.box('Profily',pos-width/(2*n),out+.052,z,.064,.067,h,'FrameGrey')
        counts['panes']+=1
    f.box('Profily',u0+width,out+.052,z,.066,.067,h,'FrameGrey')
    for s in (-1,1):f.box('Profily',f.w/2,out+.052,z+s*(h-.039)/2,width+.053,.08,.058,'FrameGrey')
    f.box('Parapety',f.w/2,out+.08,z-h/2-.039,width+.09,.165,.062,'Zinc')


def architecture():
    g=geo.Geometry()
    reuse_west(g)
    shell(g,'Hall',11.92)
    shell(g,'Classrooms',11.54)
    # The tall end wall to Revoluční is blank. The two long sides have different infill.
    f=Wall(g,shape[14],shape[15])
    for i in range(1,21):
        f.box('Spary',i*f.w/21,.005,8.225,.017,.027,7.44,'Soffit')
    for i,clad,n in [(17,'HallYellow',20),(13,'BlueClad',22)]:
        f=Wall(g,shape[i],shape[i+1])
        edge=.22 if i==17 else 1.12
        width=f.w-2*edge
        low,high=4.34,9.37
        for col in range(8):
            pos=edge+width*(col+.5)/8
            for row in range(4):
                z=low+(high-low)*(row+.5)/4
                f.box('Kazety_'+clad,pos,.045,z,width/8-.016,.077,(high-low)/4-.018,clad)
        band(f,'PasHaly',10.22,1.66,width,n,.09)
        deep=1.28 if i==17 else .32
        for u in [edge/2,f.w-edge/2]:
            f.box('Osteni',u,deep/2,8.035,edge,deep,7.77,'DarkRed')
            f.box('Svody',u,deep+.014,8.02,.105,.106,7.8,'Zinc')
        f.box('Podhled',f.w/2,deep/2,11.50,f.w,deep,.8,'DarkRed')
        f.box('Rimsa',f.w/2,deep,11.825,f.w+.1,.098,.192,'WarmWhite')
        if i==17:
            f.box('DvereHaly',f.w*.58,.114,5.71,1.15,.082,2.185,'Sepia')
            f.box('DvereHaly',f.w*.58,.167,5.69,1.06,.044,2.12,'Turmeric')
            f.box('DvereHaly',f.w*.58,.31,4.62,1.42,.51,.156,'Plinth')
            f.box('Kovani',f.w*.58-.41,.235,5.71,.155,.066,.042,'Zinc')
    # Inset strips facing the car park and the junction. Repeat only on long bays.
    for i in (8,9,23,30,31,32,35,39,43,46,47):
        f=Wall(g,shape[i],shape[i+1])
        if f.w<3.6:continue
        span=f.w-.66
        for z in [6.43,9.56]:
            f.box('Obklad',f.w/2,.029,z,span+.16,.078,2.84,'DarkRed')
            f.box('ModryPas',f.w/2,.106,z-1.11,span,.136,.51,'BlueClad')
            band(f,'Ucebny',z,1.67,span,max(3,round(span/1.26)),.139)
            f.box('Rimsy',f.w/2,.247,z-1.51,f.w,.56,.165,'WarmWhite')
            for x in [.138,f.w-.138]:
                f.box('Pilire',x,.26,z,.274,.608,3.184,'WarmWhite')
            f.box('Nadprazi',f.w/2,.268,z+1.314,span+.12,.509,.25,'DarkRed')
        f.box('Rimsy',f.w/2,.291,11.28,f.w,.664,.52,'WarmWhite')
    f=Wall(g,shape[8],shape[9])
    f.box('Vstup',2.30,.42,6.12,2.52,.109,2.39,'FrameGrey')
    for x in (1.72,2.89):
        f.box('Vstup',x,.489,6.13,1.09,.064,2.24,'GlassShade')
        f.box('Vstup',x,.534,5.871,1.09,.04,.055,'Zinc')
        f.box('Vstup',x,.54,6.27,1.09,.03,.046,'Turmeric')
    f.box('Striska',2.33,.96,7.55,3.81,1.97,.16,'Graphite')
    emit(g,'Skola',['RU','ORT','SV-S','Z25A','Z25B','Z25C','Z25D','TR19'])

models={}
for obj in sc.objects:
    if key:=obj.get('dt_model'):models.setdefault(key,obj)
def plant(key,p,s,refs):
    k=key+str(rng.randrange(3))
    o=models[k].copy()
    o.name='ZS_Zelen_'+k
    o.location=p
    o.scale=s
    o.rotation_euler.z=rng.random()*math.tau
    group('Zelen').objects.link(o)
    instances.append(dict(id=o.name,model=k,point_cm=c.ue(p),scale=[round(v,5)for v in o.scale],
                          yaw=round(-math.degrees(o.rotation_euler.z),5),precision='C',sources=refs))
    counts[key]+=1
def rail(g,p,q,ht,tag='Plot',gate=False):
    p,q=p.copy(),q.copy()
    p.z+=.06;q.z+=.06
    shrink=.045
    for z in (shrink,ht):
        g.beam(tag,p+Z*z,q+Z*z,.047,.044,'Gate')
    for v in [p,q]:g.box(tag,v+Z*ht/2,(.068,.068,ht+.19),'Gate',U)
    n=math.ceil((p-q).length/(.109 if gate else .178))
    for j in range(1,n):
        v=p.lerp(q,j/n)
        g.beam(tag,v+Z*shrink,v+Z*ht,.012,.012,'Wire')
    for j in range(1,8):
        g.beam(tag,p+Z*(j*ht/8),q+Z*(j*ht/8),.013,.014,'Wire')
def line(x):return -3.09-.111*x
def entry():
    g=geo.Geometry()
    for o in list(sc.objects):
        if o.name.startswith(('public-planter-4_','public-planter-5_','public-planter-6_')):hide(o)
    # The hedge breaks at the gate. A second, lower row follows the green verge.
    gate=-2.83
    for a,b in [(-16.45,gate-1.18),(gate+1.18,18.3)]:
        m=math.ceil((b-a)/2.12)
        for k in range(m):
            x=a+(b-a)*k/m
            end=a+(b-a)*(k+1)/m
            p=on(x,line(x))
            q=on(end,line(end))
            rail(g,p,q,1.52)
            g.beam('Podezdivka',p+Z*.09,q+Z*.09,.24,.209,'Kerb')
        for k in range(math.floor((b-a)/.56)):
            x=a+.36+.56*k
            plant('Hedge',on(x,line(x)+.64),(.95,.94,1.76+rng.uniform(-.08,.08)),['ORT','Z25A','Z25B'])
        for k in range(math.floor((b-a)/.68)):
            x=a+.25+.68*k
            v=line(x)-2.57
            if x>12:v-=.15*(x-12)
            plant('Shrub',on(x,v),(.51,.49,.42),['Z25A'])
    for a,b,w in [((-16.7,line(-16.7)-1.04),(18.93,line(18.93)-1.04),1.85),
                  ((gate,-7.32),(gate,31.8),1.99),((gate,31.8),(gate,33.96),2.88)]:
        pave(ground,g,'Chodnik',uv(*a),uv(*b),w,'Sidewalk',.032 if a[0]==gate else .023,.33)
    p=on(gate-1.17,line(gate));q=on(gate+1.17,line(gate))
    # Two leaves folded into the yard leave the access route open.
    for o in [p,q]:rail(g,o,o+V*1.11,1.29,'Branka',True)
    p=on(gate-2.2,line(gate-2.2)-.102)
    g.box('Oznaceni',p+Z*1.007,(1.59,.091,.491),'RedRing',U)
    g.box('Oznaceni',p+Z*1.007-V*.048,(1.56,.016,.376),'Sash',U)
    c.u.label(g,'Napis','BUDOVA C',p+Z*1.02-V*.06,-V,1.133,'Charcoal')
    pole=on(gate+1.44,line(gate)-.19)
    g.pipe('Sloup',pole-Z*.24,pole+Z*7.51,.163,'Kerb',12,.1)
    for z in [1.01,1.28,6.81]:g.pipe('Sloup',pole+Z*z,pole+Z*(z+.065),.172 if z<2 else .13,'Metal',10)
    last=on(19.65,-7.21)
    g.pipe('Sloup',last-Z*.24,last+Z*8.46,.163,'Kerb',12,.1)
    for level in [7.13,7.44]:
        for i in range(16):
            def cable(t):
                return pole.lerp(last,t)+Z*(level+t-.46*math.sin(math.pi*t))
            g.pipe('Vedeni',cable(i/16),cable((i+1)/16),.017,'Charcoal',5)
    # Small flowering shrubs mark the break in the low hedge by the gate.
    for start in [-5.45,-1.23,15.46]:
        for i in range(30):
            x=start+rng.random()*1.14
            p=on(x,line(x)-2.57+rng.uniform(-.24,.24),rng.uniform(.32,.54))
            g.pipe('Kvet',p-Z*.205,p,.009,'ThinLeaf',4)
            for dx,dy in [(0,0),(.04,.015),(-.035,.023)]:
                q=p+U*dx+V*dy
                g.pipe('Kvet',q,q+.046*Z,.031,'Flower',5,.044)
    p=on(-5.3,17.4)
    for i in [-.86,.86]:
        g.box('Lavice',p+V*i+Z*.23,(.45,.08,.51),'Graphite',U)
    for i in range(5):g.box('Lavice',p+U*(.101*i-.21)+Z*.496,(.087,2.05,.05),'Oak',U)
    for i in range(3):g.box('Lavice',p-.232*U+Z*(.634+.101*i),(.045,2.05,.086),'Oak',U)
    emit(g,'Vstup',['Z25A','Z25B','ORT','DMR'])


def street():
    g=geo.Geometry()
    # Local tangent and offsets to the one-way lane of OSM 38280844.
    a,b=[uv(*p) for p in data['road_axis'][-2:]]
    along=(b-a).normalized()
    side=-Z.cross(along)
    def road(t,d):
        p=a+along*t+side*d
        return p+Z*ground(p)
    # Sign faces oncoming traffic at the entrance to Pivovarská.
    p=road(.57,5.63)
    f=Wall(g,p,p+side)
    if f.n.dot(along)>0:f=Wall(g,p,p-side)
    g.pipe('Znacky',p-Z*.09,p+Z*3.23,.045,'Zinc',9)
    for d,r,m in [(.084,.371,'RedRing'),(.109,.298,'Sash')]:
        g.pipe('Znacky',f.p(0,d,2.104),f.p(0,d+.023,2.104),r,m,48)
    f.label('30',0,.139,2.105,.402,'Charcoal')
    f.box('Znacky',0,.082,2.835,.608,.042,.608,'Sash')
    f.box('Znacky',0,.109,2.835,.562,.02,.564,'RailBlue')
    f.box('Znacky',0,.124,2.76,.083,.012,.293,'Letters')
    f.face('Znacky',[(-.143,2.87),(.142,2.87),(0,3.051)],.132,'Letters')
    for d,m in [(6.38,'Wire'),(7.21,'Sepia')]:
        v=road(-.33,d)
        g.pipe('Kose',v,v+Z*.87,.18,m,12,.238)
        g.pipe('Kose',v+.86*Z,v+Z*.902,.24,'Charcoal',12)
    for t in range(9):
        x=road(4.6+t*2.15,-3.48)
        y=road(6.75+t*2.15,-3.48)
        g.beam('Zidka',x+.19*Z,y+.19*Z,.33,.53,'Plinth')
        g.beam('Zakryt',x+.462*Z,y+.462*Z,.411,.077,'Bedding')
        for k in range(12):
            g.box('PlotProtistrana',x.lerp(y,k/12)+Z*1.122,(.138,.061,1.25),'Sepia',along)
        for h in [.66,1.53]:
            g.beam('PlotProtistrana',x+h*Z,y+h*Z,.064,.071,'Oak')
        g.box('PilirePlotu',x+.88*Z,(.276,.301,1.91),'Kerb',along)
    # Pavers follow the existing road and the angled parking apron without altering the drive mesh.
    pave(ground,g,'Dlazba',road(.05,0),road(51.5,0),3.49,'Sidewalk',.019,.39)
    pave(ground,g,'Stani',road(.1,3.54),road(45,3.54),3.59,'Buff',.021,.39)
    pave(ground,g,'Prijezd',road(-3.24,1.73),road(2.07,1.73),7.04,'Pavers',.04,.26)
    pave(ground,g,'Propojeni',uv(18.8,line(18.8)-1.04),road(-1,5.98),1.87,'Sidewalk',.034,.23)
    for i in range(8):
        d=-1.52+i*.882
        pave(ground,g,'Pas',road(.15,d),road(1.94,d),.399,'Sidewalk',.049,.229)
    # White divider markings replace the previous lines under the new paving.
    hide(sc.objects['DT_Edge_bay'])
    for i in range(16):
        t=4.2+i*2.52
        pave(ground,g,'StaniCary',road(t,1.91),road(t+1.26,5.17),.083,'WhiteLine',.044,.32)
    for t in (4.25,10.4,29):
        p=road(t,5.83)
        g.pipe('Parkovani',p-Z*.11,p+Z*2.422,.038,'Zinc',8)
        f=Wall(g,p,p+side)
        if f.n.dot(along)>0:f=Wall(g,p,p-side)
        f.box('Parkovani',0,0,2.139,.548,.063,.699,'Sash')
        f.box('Parkovani',0,.035,2.139,.505,.01,.657,'StLogo')
        f.label('P',0,.046,2.164,.266,'Letters')
    # The existing fence and ground cover along Pivovarská are retained.
    for j in range(29):
        p=road(4+j*.61,7.44+rng.uniform(-.35,.35))
        plant('Shrub',p,(.79,.65,.694),['Z25C','Z25D'])
    emit(g,'Pivovarska',['OSM','DMR','ORT','Z25B','Z25C','Z25D'])
def main():
    architecture()
    entry()
    street()
    for k in SHOTS:camera(k,SHOTS,'School')
    sc.camera=camera('Telocvicna',SHOTS,'School')
    sc['school_review']='2026-12-18'
    sc['attribution']=sc['attribution']+' · podklady školy Geo/School/README.md'
    bpy.context.view_layer.update()
    report=dict(blender=bpy.app.version_string,base=prior['base'],origin=c.ORIGIN,objects=len(sc.objects),
                hidden=hidden,features=features,instances=instances,counts=dict(counts),
                groups={k:len(v.objects)for k,v in groups.items()})
    assert len(set(hidden))==len(hidden) and len(hidden)>=21
    c.dump(OUT/'build.json',report)
    dest=c.ROOT/'Saved/School/Strancice_Skola.blend'
    dest.parent.mkdir(parents=True,exist_ok=True)
    c.u.save(dest)
    print('SCHOOL',report['groups'],report['counts'],len(hidden),len(sc.objects))
if __name__=='__main__':main()

