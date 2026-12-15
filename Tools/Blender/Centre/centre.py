"""Additional V0.7.5 exterior survey. Only the derived Blender scene is changed."""
from pathlib import Path
import math,sys,random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import cos,sin,pi,tau,ceil
from collections import Counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from render_centre import c,camera,SHOTS
geo=c.u.original
Z=Vector((0,0,1))
sc=bpy.context.scene
OUT=c.ROOT/'Geo/Centre'
TEMP=c.ROOT/'Saved/Centre'
data=c.read(OUT/'plan.json')
assert tuple(sc['origin_en_bpv_m'])==c.ORIGIN==tuple(data['origin_en_bpv_m'])
assert sc.get('v075') and not sc.get('centre_review')
base=c.signature(sc)
assert base==c.read(c.ROOT/'Geo/DigitalTwin/build.json')['signature_after']
root=c.collection('Centrum · 15. 12. 2026')
rng=random.Random(8781)
groups={}
counts=Counter()
records=[]
hidden=[]
P={
 'Lime':'#ede4cf','Ivory':'#f1e7cf','Turmeric':'#e7b66b','Tangerine':'#d78353','Salmon':'#d99776',
 'Porch':'#966754','Clay':'#ae8067','Apricot':'#eab489','Ash':'#9699a1','Weather':'#74665c',
 'Plinth':'#85766e','Granite':'#a79c8f','Soffit':'#c6b8a6','Sash':'#f3f0e2','Zinc':'#858989',
 'Metal':'#363d40','Screen':'#285752','Glass':'#455760','PaleGlass':'#7a878c','Interior':'#263032',
 'OchreGlass':'#a3987a','Tile':'#ac5336','Flashing':'#634c44','Letters':'#f7f5e6','RailBlue':'#164b90',
 'Birch':'#64503f','Leaf0':'#294323','Leaf1':'#3e5b29','Leaf2':'#648342','Leaf3':'#829c4f','Leaf4':'#9da95a',
 'Earth':'#554639','Gravel':'#bcb09a','Bedding':'#8c8672','Asphalt':'#61605f','WhiteLine':'#ece9da',
 'Stone':'#887b69','StoneB':'#6d665d','Pavers':'#ae8b77','Buff':'#d0b782','Sidewalk':'#aaa395',
 'Charcoal':'#27272a','Moss':'#284a2b','Flower':'#b25276','Iron':'#667079','Oak':'#83512f',
 'StLogo':'#124890','Quoin':'#9d8b81','Facade':'#e2d9cb','Evergreen':'#3e5937','Sepia':'#785d4a'}
def material(key):
    name='CTR_'+key
    if name in bpy.data.materials:return bpy.data.materials[name]
    col=geo.linear_hex(P[key])
    m=bpy.data.materials.new(name)
    m.diffuse_color=col
    m.use_nodes=True
    nodes=m.node_tree.nodes
    connect=m.node_tree.links.new
    bs=nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=col
    glass=key in ('PaleGlass','Glass','OchreGlass','Interior')
    metal=key in ('Zinc','Metal','Iron','Flashing')
    bs.inputs['Roughness'].default_value=.17 if glass else .38 if metal else .81
    bs.inputs['Metallic'].default_value=.46 if glass else .62 if metal else 0
    if key in ['Sash','Letters','WhiteLine','RailBlue','StLogo','Charcoal'] or key.startswith('Leaf'):return m
    world=nodes.new('ShaderNodeNewGeometry').outputs['Position']
    vec=nodes.new('ShaderNodeVectorRotate')
    vec.rotation_type='Z_AXIS'
    vec.inputs['Angle'].default_value=.64 if key in ('Pavers','Buff') else 0
    connect(world,vec.inputs['Vector'])
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=6 if glass else 14 if key in ('Stone','Bedding','Earth','Gravel') else 3.2
    noise.inputs['Detail'].default_value=5
    connect(world,noise.inputs[0])
    rgb=nodes.new('ShaderNodeValToRGB')
    for el,k in zip(rgb.color_ramp.elements,(.68,1.26)):
        el.color=tuple(min(1,v*k) for v in col[:3])+(1,)
    connect(noise.outputs['Fac'],rgb.inputs['Fac'])
    result=rgb.outputs['Color']
    bumptex=noise.outputs['Fac']
    paved=key in ('Pavers','Buff','Sidewalk')
    if paved:
        tile=nodes.new('ShaderNodeTexBrick')
        connect(vec.outputs[0],tile.inputs['Vector'])
        tile.inputs['Scale'].default_value=1
        tile.inputs['Brick Width'].default_value=.235 if key!='Sidewalk' else .2
        tile.inputs['Row Height'].default_value=.13
        tile.inputs['Mortar Size'].default_value=.005
        tile.inputs['Mortar Smooth'].default_value=.024
        for chan,k in [('Color1',.84),('Color2',1.14),('Mortar',.36)]:
            tile.inputs[chan].default_value=tuple(min(1,v*k) for v in col[:3])+(1,)
        mix=nodes.new('ShaderNodeMixRGB')
        mix.inputs[0].default_value=.77
        connect(result,mix.inputs[1]);connect(tile.outputs[0],mix.inputs[2])
        result=mix.outputs[0]
        bumptex=tile.outputs[1]
    connect(result,bs.inputs[0])
    if not glass:
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.42 if paved else .24
        bump.inputs['Distance'].default_value=.014 if paved else .006
        bump.invert=paved
        connect(bumptex,bump.inputs['Height'])
        connect(bump.outputs[0],bs.inputs['Normal'])
    return m

def emit(g,group,sources,accuracy='C',rid='',usage='add'):
    coll=groups.setdefault(group,None)
    if coll is None:coll=groups[group]=c.collection('CTR_'+group,root)
    original=geo.material
    geo.material=material
    try:obs=g.build()
    finally:geo.material=original
    for o in obs:
        o.name='CTR_'+group+'_'+o.name
        o['centre_group']=group
        o['mode']=usage
        o['collision']=False
        o['ref_id']=rid
        c.collect(o,coll)
        lo,hi=geo.volume(o)
        records.append(dict(id=o.name,group=group,ruian=rid,sources=sources,mode=usage,precision=accuracy,
            bounds_es_m=[round(x,3)for x in [lo[0],-hi[1],lo[2],hi[0],-lo[1],hi[2]]]))
    return obs

def hide(o):
    hidden.append(o.name)
    o.hide_render=True
    o.hide_viewport=True

def surfaces():
    coords=[];polys=[]
    for o in sc.objects:
        if o.get('source_layer') not in ('Asphalt','Walk','Setts','Curb','Square') and not o.name.startswith('DMR_'):continue
        if not any((840 < q.x < 1040 and -1070 < q.y < -840) for q in (o.matrix_world@Vector(b) for b in o.bound_box)) and not o.name.startswith('DMR_'):continue
        start=len(coords)
        coords.extend(o.matrix_world @ v.co for v in o.data.vertices)
        polys.extend(tuple(start+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(coords,polys)
terrain=surfaces()
def ground(p):
    v=terrain.ray_cast(Vector((p.x,p.y,100)),-Z,200)[0]
    assert v is not None, p
    return v.z

def at(x,s,z=0):return Vector((x,-s,z))
def on(x,s):
    p=at(x,s)
    p.z=ground(p)
    return p

class Wall:
    def __init__(self,g,a,b):
        self.g=g
        self.a=a
        self.w=(b-a).length
        self.t=(b-a).normalized()
        self.n=Z.cross(self.t)
    def p(self,u,d,z):return self.a+u*self.t+d*self.n+z*Z
    def box(self,name,u,d,z,w,b,h,mat):
        self.g.box(name,self.p(u,d,z),(w,b,h),mat,self.t)
    def bar(self,name,v1,v2,r,mat,sides=7):
        self.g.pipe(name,self.p(*v1),self.p(*v2),r,mat,sides)
    def floor(self,u,d=.2):return ground(self.p(u,d,0))
    def face(self,name,coords,d,mat):
        self.g.face(name,[self.p(u,d,z) for u,z in reversed(coords)],mat)
    def label(self,body,u,d,z,w,key):
        c.u.label(self.g,'Pismo',body,self.p(u,d,z),self.n,w,key)

def window(f,u,z,w=1.38,h=1.51,d=.13,split=2,rail=False):
    counts['window_units']+=1
    k='Okna'
    f.box(k,u,d+.015,z,w+.14,.042,h+.13,'Soffit')
    f.box(k,u,d+.041,z,w,.03,h,'Interior')
    tint=rng.choice(['PaleGlass','Glass','Glass','Interior','PaleGlass','OchreGlass'])
    for j in range(split):
        x=u-w/2+w/split*(j+.5)
        f.box(k,x,d+.063,z,w/split-.054,.028,h-.086,tint)
        if rng.random()<.30:
            f.box(k,x,d+.079,z+h*.32,w/split-.068,.014,h*.27,'Soffit')
    for j in range(split+1):
        f.box(k,u-w/2+j*w/split,d+.075,z,.052,.086,h+.05,'Sash')
    for s in (-1,1):
        f.box(k,u,d+.075,z+s*h/2,w,.086,.055,'Sash')
    f.box(k,u,d+.1,z-h/2-.046,w+.19,.245,.054,'Zinc')
    if rail:
        for i in range(10):
            x=u-w*.51+i*w*1.02/9
            f.bar('Zabradli',(x,d+.27,z-h/2),(x,d+.27,z-h/2+.92),.013,'Metal',5)
        f.bar('Zabradli',(u-w*.57,d+.27,z-h/2+.93),(u+w*.57,d+.27,z-h/2+.93),.024,'Metal')

def balcony(f,x,z,w,d,curve=False,screen=False):
    counts['balconies']+=1
    n=12 if curve else 1
    def depth(t):return d+(.56*sin(t*pi) if curve else 0)
    pts=[(x-w/2,.095),(x+w/2,.095)]+[(x+w*(i/n-.5),depth(i/n))for i in reversed(range(n+1))]
    f.g.prism('Balkony',[f.p(a,b,z-.18) for a,b in pts],[f.p(a,b,z)for a,b in pts],'Lime')
    for (a,b),(m,q) in zip(pts[1:],pts[2:]+pts[:1]):
        for h in (.09,.97):f.bar('Balkony',(a,b,z+h),(m,q,z+h),.022,'Zinc')
        count=ceil(math.hypot(m-a,q-b)/.133)
        for j in range(count):
            u,v=a+(m-a)*j/count,b+(q-b)*j/count
            f.bar('Balkony',(u,v,z+.01),(u,v,z+.97),.013,'Iron',5)
        if screen:f.g.face('Zasteny',[f.p(a,b,z+.1),f.p(m,q,z+.1),f.p(m,q,z+.89),f.p(a,b,z+.89)],'Screen')
    if rng.random()<.52:
        f.box('Truhlik',x,depth(.5)-.16,z+.2,w*.47,.28,.26,'Sepia')
        for j in range(9):
            u=x+w*.045*(j-4)
            f.bar('Truhlik',(u,depth(.5)-.15,z+.3),(u+.06,depth(.5)-.09,z+rng.uniform(.39,.54)),.084,'Flower' if j%3==0 else 'Leaf1',5)


checks=[]
def steps(f,x,z,w):
    # Choose the step count from the actual run to the sloping public surface.
    n=1
    for _ in range(6):
        outer=.71+.3*n
        depths=[f.floor(x+u,outer) for u in (-w/2,0,w/2)]
        estimate=ceil((z-min(depths))/.173)
        if estimate==n:break
        n=max(1,estimate)
    base=min(depths)
    if z-base<.095:return
    rise=(z-base)/n
    checks.append(dict(center=list(f.p(x,outer,base)),run=outer,risers=n,step_m=round(rise,4)))
    for i in range(n):
        d=.71+.3*i
        level=z-i*rise
        bottom=min(base,f.floor(x,d))-.25
        f.box('Schody',x,.04+d/2,(level+bottom)/2,w,d+.08,level-bottom,'Granite')
        f.box('Nosy',x,d+.071,level-.018,w+.025,.082,.041,'Soffit')
    for s in (-1,1):
        u=x+s*(w/2-.055)
        for t in (0,.5,1):
            d=.45+t*(outer-.5)
            level=z-t*rise*(n-1)
            f.bar('Zabradli',(u,d,level-.16),(u,d,level+.91),.023,'Zinc')
        for h in (.48,.91):
            f.bar('Zabradli',(u,.45,z+h),(u,outer-.05,z-(n-1)*rise+h),.024,'Zinc')
        f.bar('Zabradli',(u,-.12,z+.91),(u,.45,z+.91),.024,'Zinc')

def arcade(f,left,right,z,ceiling,depth,kind,word=None):
    counts['arches']+=1
    w=right-left
    x=(left+right)*.5
    gap=w*.8
    back=-depth
    top=ceiling-.18
    spring=top-.49
    start=min(z-.28,f.floor(x)-.54)
    col='Porch' if kind!='Jih' else 'Clay'
    f.box('Zapusti',x,back-.08,(start+ceiling)/2,w,.16,ceiling-start,col)
    f.box('Sokl',x,back+.015,z-.39,w-.02,.088,.78,'Plinth')
    f.box('Podhled',x,(back+.08)/2,ceiling-.028,w,depth+.08,.055,'Soffit')
    for s in (-1,1):
        f.box('Pilire',x+s*(w+gap)/4,(back+.07)/2,(start+ceiling)/2,(w-gap)/2,depth+.07,ceiling-start,col)
    arc=[(x-gap/2+i*gap/16,spring+(top-spring)*sin(i*pi/16)**.85) for i in range(17)]
    for (a,b),(m,q) in zip(arc,arc[1:]):
        f.face('Oblouky',[(a,b),(m,q),(m,ceiling),(a,ceiling)],.07,col)
        f.g.face('Podhled',[f.p(a,.07,b),f.p(m,.07,q),f.p(m,back,q),f.p(a,back,b)],'Soffit')
    f.box('Pasaz',x,back/2,z-.082,gap,depth+.17,.164,'Bedding')
    storefront=kind in ('Jih','Hodiny')
    ww=gap*.93
    h=min(2.2,spring-z+.17)
    f.box('Vylohy',x,back+.045,z+h/2,ww,.073,h,'Interior')
    for j in range(3):
        xx=x+ww*(j-1)/3
        f.box('Vylohy',xx,back+.09,z+h/2,ww/3-.055,.03,h-.09,rng.choice(['PaleGlass','Glass','Interior']))
        f.box('Vylohy',xx,back+.116,z+.135,ww/3-.04,.04,.22,'Sash')
        if storefront and j!=1:
            for a in range(2):
                f.box('Vylohy',xx,back+.114,z+.48+.42*a,ww/3-.09,.02,.025,'Zinc')
                for i in range(3):
                    f.box('Vylohy',xx+(i-1)*ww*.072,back+.121,z+.575+.42*a,ww*.055,.024,rng.uniform(.09,.2),rng.choice(['Soffit','Apricot','PaleGlass','Evergreen']))
    for j in range(4):f.box('Vylohy',x-ww/2+ww*j/3,back+.109,z+h/2,.058,.081,h+.05,'Sash')
    for level in (.025,h-.018,h-.38):f.box('Vylohy',x,back+.109,z+level,ww,.086,.055,'Sash')
    f.bar('Kovani',(x+.27,back+.22,z+.82),(x+.27,back+.22,z+1.23),.019,'Metal')
    if word:
        f.box('Stity',x,.109,ceiling-.15,min(w-.25,3.55),.13,.345,'Screen' if len(word)%2 else 'Sepia')
        f.label(word,x,.182,ceiling-.15,min(w-.55,len(word)*.157),'Letters')
    if f.floor(x)<z-.1:steps(f,x,z,min(gap,2.1))

def clock_front(f,z,ceiling,eaves):
    x=f.w/2
    width=5.25
    f.box('Stred',x,.27,(ceiling+eaves)/2,width,.59,eaves-ceiling,'Ash')
    curve=[(x-width/2+i*width/32,eaves+.42+1.29*sin(pi*i/32)**.8) for i in range(33)]
    for (a,b),(m,q) in zip(curve,curve[1:]):
        f.face('Stit',[(a,eaves-.02),(m,eaves-.02),(m,q),(a,b)],.566,'Ash')
        f.bar('Stit',(a,.6,b),(m,.6,q),.067,'Lime')
        f.g.panel('Stit',[f.p(a,.63,b+.01),f.p(m,.63,q+.01),f.p(m,-2.14,q-.19),f.p(a,-2.14,b-.19)],.089,'Zinc')
    mid=eaves+.61
    for d,r,m in [(.57,.53,'Iron'),(.621,.471,'Lime')]:
        f.bar('Hodiny',(x,d,mid),(x,d+.057,mid),r,m,48)
    for i in range(12):
        a=tau*i/12
        f.bar('Hodiny',(x+.367*sin(a),.685,mid+.367*cos(a)),(x+.432*sin(a),.685,mid+.432*cos(a)),.013,'Charcoal')
    for a,l in [(pi/3,.35),(-pi/3,.235)]:f.bar('Hodiny',(x,.71,mid),(x+l*sin(a),.71,mid+l*cos(a)),.023,'Metal')
    f.bar('Hodiny',(x,.694,mid),(x,.74,mid),.048,'Iron',12)
    for j in range(3):
        h=ceiling+(eaves-ceiling)/3*j
        for sign in (-1,1):window(f,x+sign*1.14,h+1.16,1.35,2.04,.575)
        balcony(f,x,h+.07,4.59,1.6,False,False)

def gable(f,x,w,top,tint):
    f.face('Stity',[(x-w/2,top-.08),(x+w/2,top-.08),(x,top+1.68)],.215,tint)
    for s in (-1,1):
        f.g.panel('Stity',[f.p(x,.47,top+1.68),f.p(x+s*(w/2+.24),.47,top-.07),
                           f.p(x+s*(w/2+.24),-2.95,top+.11),f.p(x,-2.95,top+1.68)],.1,'Tile')
        f.bar('Stity',(x,.5,top+1.66),(x+s*(w/2+.24),.5,top-.085),.075,'Lime')
    f.box('Stity',x,.24,top+.64,.66,.05,.35,'Glass')
    f.box('Stity',x,.28,top+.64,.04,.04,.35,'Sash')

def main_front(f,kind,index,top):
    north=kind=='Sever'
    east=kind=='Vychod'
    clock=kind=='Jih' and index==5
    typ='Hodiny' if clock else kind
    z=(-11.22 if north else -10.87 if east else -9.63 if clock else -9.81)
    ceiling=z+(2.93 if not clock else 2.73)
    floor_h=(top-ceiling)/3
    bays=max(2,round(f.w/3.3)) if north or east else 5 if clock else 12
    bay=f.w/bays
    colors=['Apricot','Ivory','Salmon','Turmeric','Ivory','Tangerine']
    for i in range(bays):
        x=bay*(i+.5)
        zone=i//2
        tint=('Ivory' if i<2 else 'Turmeric') if north else ('Lime' if i<2 else 'Tangerine') if east else 'Lime' if clock else colors[zone]
        if clock and i in (0,4):tint='Ivory'
        arcade(f,bay*i,bay*(i+1),z,ceiling,.94 if north or east else .32,typ,
            ({0:'KVETINY',3:'ATELIER',6:'DROGERIE',9:'STUDIO'}.get(i) if kind=='Jih' and not clock else None))
        depth=.035 if clock else .106 if i//2%2 else .16
        f.box('Omitka',x,(depth-.127)*.5,(ceiling+top)/2,bay,depth+.127,top-ceiling,tint)
        if clock and i==2:continue
        for j in range(3):
            h=ceiling+floor_h*j
            if (north and index==0 and i==3) or (north and index==1 and i==0):
                window(f,x,h+1.14,1.37,2.04,depth)
                if index==0:balcony(f,x-.11,h+.09,3.25,1.09,True,j==0)
            elif (east and i==1) or (kind=='Jih' and not clock and i in (7,10)):
                window(f,x,h+1.14,1.56,2,depth)
                balcony(f,x,h+.08,bay*.89,1.05,True,j==1)
            else:
                high=kind=='Jih' and not clock and i in (1,2,5,8,11)
                window(f,x,h+floor_h*.51,1.37 if high or clock else 1.65,2.03 if high else 1.32,
                       depth,2 if high or clock else 3,high)
    for u in ([.13,f.w-.13] if bays<=5 else [.13,4*bay,8*bay,f.w-.13]):
        f.bar('Svody',(u,.228,f.floor(u)+.03),(u,.228,top+.07),.054,'Zinc',9)
    f.box('Rimsa',f.w/2,.1,top-.053,f.w,.43,.115,'Lime')
    if clock:clock_front(f,z,ceiling,top)
    if kind=='Jih' and not clock:
        for i in (1,3,5,9,11):gable(f,bay*i,bay*1.73,top,colors[i//2])

def square():
    for kind,top in [('Sever',-1.12),('Vychod',-.01),('Jih',1.63)]:
        row=data['shells'][kind]
        ps=[at(*p) for p in row['perimeter']]
        old=bpy.data.collections['Namesti_'+kind]
        for o in old.objects:
            if not o.name.startswith(('Tiled roof','Gables','Chimney','Rendered chimney','Half-round gutter')):hide(o)
        g=geo.Geometry()
        special={'Sever':[0,1],'Vychod':[1,11,15],'Jih':[3,5]}[kind]
        if kind=='Jih':
            # Consecutive near-collinear segments are modelled as one continuous arcade.
            skip={4,1,2}
        else:skip=set()
        for i,a in enumerate(ps):
            if i in skip:continue
            end=i+1
            if kind=='Jih' and i==0:end=3
            if kind=='Jih' and i==3:end=5
            f=Wall(g,a,ps[end%len(ps)])
            if i in special:
                main_front(f,kind,i,top)
                continue
            basez=min(f.floor(0),f.floor(f.w/2),f.floor(f.w))-.66
            mid=top-8.42
            tint='Apricot' if kind=='Jih' else 'Ivory'
            f.box('Zdi',f.w/2,-.067,(basez+mid)/2,f.w,.134,mid-basez,'Clay')
            f.box('Zdi',f.w/2,-.052,(mid+top)/2,f.w,.146,top-mid,tint)
            if f.w>2.42:
                count=max(1,int(f.w/2.95))
                for j in range(count):
                    u=(j+.5)*f.w/count
                    edge=(kind=='Jih' and i in (22,27,31,0))
                    for level in range(3):
                        h=mid+level*2.805
                        window(f,u,h+1.36,1.43,2.02 if edge else 1.43,.04)
                        if edge:balcony(f,u,h+.12,min(f.w-.22,2.83),1.05,False,level==1)
                    if mid-f.floor(u)>1.94:window(f,u,mid-1.13,1.33,1.15,.04)
                f.bar('Svody',(.11,.13,basez+.65),(.11,.13,top),.05,'Zinc')
        emit(g,kind,['RU','ORT','WK1','WK2','P17','R25'],'B',row['id'],'replace_shell')


instances=[]
models={}
for o in sc.objects:
    if key:=o.get('dt_model'):models.setdefault(key,o)
def plant(key,p,s,j=None):
    k=key+str(j if j!=None else rng.randrange(3))
    o=models[k].copy()
    o.name='CTR_Zelen_'+k
    o.location=p
    o.scale=s if isinstance(s,tuple) else (s,s,s)
    o.rotation_euler.z=rng.random()*tau
    if 'Zelen' not in groups:groups['Zelen']=c.collection('CTR_Zelen',root)
    groups['Zelen'].objects.link(o)
    instances.append(dict(id=o.name,model=k,point_cm=c.ue(p),scale=[round(v,5) for v in o.scale],
                          yaw=round(-math.degrees(o.rotation_euler.z),5),precision='C',sources=['ORT','WK1','WK2','R25']))
    counts[key]+=1

def drape(g,name,a,b,w,mat,lift,div=.46):
    # Subdivide along both axes so the curb, drain and paving follow the ground mesh.
    path=b-a
    path.z=0
    side=Z.cross(path.normalized())
    nx,ny=max(1,ceil(path.length/div)),max(1,ceil(w/div))
    for i in range(nx+1):
        curr=[]
        for j in range(ny+1):
            p=a+path*(i/nx)+side*w*(j/ny-.5)
            p.z=ground(p)+lift
            curr.append(p)
        if i:
            for j in range(ny):
                g.face(name,[prev[j],curr[j],curr[j+1]],mat)
                g.face(name,[prev[j],curr[j+1],prev[j+1]],mat)
        prev=curr

def station():
    base=bpy.data.collections['Strancice_Station']
    for o in base.objects:
        if o.name in ('Street_Canopy','Original game sign','Strancice type'):hide(o)
        if o.name in ('Gable weatherboards','Street gable infill','End timber gables','End board battens','Timber verge'):
            for slot in o.material_slots:
                slot.link='OBJECT'
                slot.material=material('Bedding')
    g=geo.Geometry()
    row=data['shells']['Stanice']
    ps=[at(*p) for p in row['perimeter']]
    f=Wall(g,ps[5],ps[6])
    x=f.w/2+.088
    f.box('Cedule',x,.305,-10.29,3.54,.18,.663,'Zinc')
    f.box('Cedule',x,.41,-10.29,3.48,.044,.61,'StLogo')
    # Blender's bundled font does not carry a complete Czech alphabet.
    # Place the caron over the measured fifth character in this word.
    f.label('Strancice',x-.15,.445,-10.288,2.25,'Letters')
    for a in [-1,1]:
        f.bar('Hacek',(x-.15-.335+a*.064,.452,-10.089),(x-.15-.335,.452,-10.141),.014,'Letters')
    for s in (-1,1):
        for d in (.14,1.07):
            f.box('Brana',x+s*.996,d,-12.91,.042,.041,2.09,'Metal')
        for k in range(10):
            f.bar('Mriz',(x+s*.971,.155+k*.098,-13.91),(x+s*.971,.155+k*.098,-11.89),.01,'Iron',5)
        for h in [-13.84,-12.87,-11.923]:
            f.bar('Mriz',(x+s*.971,.13,h),(x+s*.971,1.068,h),.023,'Metal')
    for k in [3,5,7]:
        part=Wall(g,ps[k],ps[k+1])

        for s in (-1,1):
            u=.18 if s<0 else part.w-.18
            for j in range(17):
                part.box('Kvurry',u,.087,-13.41+.36*j,.46 if j%2==0 else .40,.18,.304,'Quoin')
    for u in [-.27,f.w+.28]:
        f.bar('Okap',(u,.182,-13.9),(u,.182,-7.11),.06,'Zinc',9)
    for i in range(33):
        a=(i-16)*.298
        z=-4.41-abs(a)*.524
        if z>-6.965 and abs(a)>.85:f.box('Stit',x+a,.618,(-7+z)/2,.023,.039,z+7,'Soffit')
    f.box('Pristup',x,.211,-13.954,1.85,.85,.134,'Granite')
    p=on(886.04,897.48)
    g.box('Kos',p+Z*.418,(.45,.45,.84),'Soffit')
    g.box('Kos',p+Z*.84,(.47,.47,.093),'Screen')
    g.box('Kos',p+Z*.89,(.38,.33,.06),'Charcoal')
    g.box('Kos',p+Z*.996,(.49,.46,.076),'Zinc')
    for s in (-1,1):g.box('Kos',p+Z*.927+Vector((s*.208,0,0)),(.043,.448,.17),'Zinc')
    emit(g,'Stanice',['RU','S25','S23','WN1','WN2'],'B',row['id'],'facade_trim')
    g=geo.Geometry()
    drape(g,'Chodnik',at(867.5,898.52),at(894.05,898.65),2.93,'Sidewalk',.034,.23)
    drape(g,'Vozovka',at(865.1,900.64),at(894.05,900.86),1.69,'Asphalt',.018,.14)
    drape(g,'Obruba',at(867.5,899.94),at(894,900.07),.19,'Granite',.065,.16)
    for x in [870.3,883.24,891.66]:
        p=on(x,900.33)
        g.box('Vpusti',p+Z*.016,(.606,.372,.03),'Charcoal')
        for j in range(11):g.box('Vpusti',p+Vector((.052*(j-5),0,.039)),(.027,.37,.017),'Iron')
    for x in (873.15,880.73,890.88):
        p=on(x,899.26)
        g.box('Poklopy',p+Z*.043,(.685,.55,.027),'Weather')
        g.box('Poklopy',p+Z*.06,(.602,.47,.011),'Sepia')
    # A retaining wall and a planted hedge opposite the public entrance.
    a,b=at(867.5,909.4),at(890,910)
    for i in range(34):
        h=a.lerp(b,(i+.5)/34)
        h.z=ground(h)
        g.box('Zidka',h+Z*.344,(.668,.425,.902),'Stone' if i%2 else 'StoneB')
        g.box('Koruna',h+Z*.808,(.67,.499,.094),'Granite')
        plant('Hedge',h+Z*.73,(.56,.64,.92))
    emit(g,'Sokolska',['ORT','S25','S23','OSM'])

def public():
    # Keep the existing ground triangles. New paving is explicitly draped against those triangles.
    g=geo.Geometry()
    for o in sc.objects:
        if o.get('source_layer')=='Square' and o.name=='SM_Square_02_01_Centrum':
            for slot in o.material_slots:
                slot.link='OBJECT'
                slot.material=material('Pavers')
    drape(g,'Pas',at(922.9,969),at(955.9,993.75),7.4,'Pavers',.032,.41)
    drape(g,'Predprostor',at(955,999.7),at(969.4,988.4),8.43,'Pavers',.052,.32)
    drape(g,'Pristup',at(951.2,982.3),at(964.77,992.56),6.31,'Pavers',.068,.3)
    drape(g,'Pasaz',at(945.23,958.17),at(933.1,967),2.85,'Buff',.045,.24)
    drape(g,'Pasaz',at(934.7,967.3),at(926.6,956.15),3.37,'Buff',.054,.25)
    drape(g,'Pasaz',at(941.9,971.6),at(954.21,963.26),1.69,'Buff',.04,.26)
    drape(g,'Parkovani',at(902.2,988.6),at(923.3,949.8),8.56,'Sidewalk',.043,.26)
    drape(g,'Prijezd',at(907.76,992.5),at(927.38,954.5),5.68,'Sidewalk',.054,.28)
    drape(g,'Stromoradi',at(898.35,986.71),at(918.35,948.31),2.95,'Sidewalk',.045,.24)
    drape(g,'Dvur',at(917.4,983.4),at(925.44,969.67),11.09,'Pavers',.025,.32)
    drape(g,'Predzahradka',at(921.95,988.62),at(958.35,1015.78),6.43,'Sidewalk',.039,.41)
    drape(g,'Dvur',at(914.12,989),at(933.32,1003.6),5.94,'Sidewalk',.032,.41)
    for i in range(9):
        p=at(922.3,991.11)+Vector((2.12,-1.58,0))*i
        drape(g,'Stani',p,p+Vector((2.34,3.124,0)),.076,'WhiteLine',.067,.21)
    for i in range(16):
        p=at(900.2,987.2)+Vector((1.208,2.235,0))*i
        if i in (12,13):continue
        drape(g,'Stani',p,p+Vector((3.86,-2.085,0)),.089,'WhiteLine',.067,.17)
    for i in range(7):
        p=at(914.9,956.55)+Vector((.72,.88,0))*i
        drape(g,'Prechod',p,p+Vector((4.83,-3.95,0)),.505,'WhiteLine',.052,.27)
    for i in range(5):
        p=at(909.1,957.6)+Vector((.75,.92,0))*i
        drape(g,'Prechod',p,p+Vector((4.5,-3.66,0)),.51,'WhiteLine',.035,.2)
    for i in range(8):
        p=on(923+i*.687,961.7+i*.82)
        g.pipe('Sloupky',p-Z*.05,p+Z*.804,.052,'Charcoal',9)
        g.pipe('Sloupky',p+Z*.65,p+Z*.7,.053,'Zinc',9)
    emit(g,'Plochy',['RU','ORT','OSM','WK2','P17','R25'])
    g=geo.Geometry()
    for x,s,scale in data['trees']:
        p=on(x,s)
        plant('Tree',p,(scale*.73,scale*.73,scale*.83))
        for i in range(18):
            a=i*tau/18
            v=Vector((cos(a),sin(a),0))
            b=p+v*.78
            b.z=ground(b)
            g.box('Stromoradi',b+Z*.079,(.26,.12,.17),'Bedding',Z.cross(v))
        for i in range(4):
            q=p+Vector((cos(i*pi/2)*.405,sin(i*pi/2)*.405,0))
            plant('Shrub',q,(.281,.281,.26))
    for x,s,r,w in [(932.6,969.5,2.71,1.42),(937.6,972.6,2.6,1.54),(946.9,982.8,1.6,.9),
                    (956.54,992.3,1.9,1.03),(944.52,985.64,1.2,.72),(962.94,996.93,1.89,.94)]:
        p=on(x,s)
        ring=[]
        for i in range(32):
            a=tau*i/32
            v=p+Vector((r*cos(a)*.8-w*sin(a)*.6,r*cos(a)*(-.6)-w*sin(a)*.8,0))
            v.z=ground(v)+.112
            ring.append(v)
        center=p+.115*Z
        for i,v in enumerate(ring):
            g.face('Zahony',[center,v,ring[i-1]],'Gravel')
            g.beam('Lemy',ring[i-1],v,.071,.128,'Granite')
        for j in range(int(r*w*4)):
            v=p.lerp(rng.choice(ring),rng.uniform(.23,.82))
            v.z=ground(v)+.09
            plant('Shrub',v,rng.uniform(.36,.7))
        for _ in range(17):
            v=p.lerp(rng.choice(ring),rng.uniform(.3,.96))
            v.z=ground(v)+.085
            plant('Sedge',v,rng.uniform(.69,1.25))
    for x,s in [(916.2,974.1),(918.3,979.1),(918.2,982.3),(920.3,977.2),(924.4,974.7)]:
        p=on(x,s)
        for j in range(8):
            q=p+Vector((rng.uniform(-1.04,1.04),rng.uniform(-1.2,1.2),0))
            q.z=ground(q)+.025
            plant('Shrub',q,(.62,.55,.42))
    for x,s in [(960.8,999.03),(967,993.65)]:
        p=on(x,s)
        plant('Tree',p,(.504,.504,.524))
    for x,s in [(925.95,970.51),(950.41,985.61),(958.95,997.86),(965.04,989.31)]:
        p=on(x,s)
        g.pipe('Lampy',p-Z*.09,p+Z*4.06,.062,'Zinc',10,.045)
        g.pipe('Lampy',p+Z*3.99,p+Z*4.36,.108,'Sash',16,.268)
        g.pipe('Lampy',p+Z*4.35,p+Z*4.427,.3,'Zinc',16,.207)
    emit(g,'Zahony',['ORT','WK1','WK2','P17','R25'])
    g=geo.Geometry()
    for x,s in [(930.95,967.69),(936.8,975.03),(958,991.19)]:
        p=on(x,s)
        f=Wall(g,p,p+Vector((.8,-.6,0)))
        for u in [-.76,.76]:
            f.box('Lavicky',u,0,.24,.167,.58,.52,'Lime')
            f.box('Lavicky',u,-.218,.71,.064,.06,.567,'Iron')
        for i in range(6):f.box('Lavicky',0,i*.085-.19,.52,1.94,.075,.061,'Oak')
        for i in range(3):f.box('Lavicky',0,-.196,.699+i*.112,1.94,.048,.095,'Oak')
    emit(g,'Lavicky',['WK1','P17','ORT'])

def main():
    TEMP.mkdir(exist_ok=True,parents=True)
    public()
    station()
    square()
    for k in SHOTS:camera(k)
    sc.camera=camera('Hodiny')
    sc['centre_review']='2026-12-15'
    sc['attribution']='© ČÚZK a Zeměměřický úřad CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0 · Palickap CC BY 4.0, viz Geo/Centre/README.md'
    bpy.context.view_layer.update()
    assert c.signature(sc)==base
    report=dict(blender=bpy.app.version_string,base=base,origin=data['origin_en_bpv_m'],
                hidden=hidden,counts=dict(counts),objects=len(sc.objects),instances=instances,stairs=checks,
                groups={k:len(v.objects)for k,v in groups.items()},features=records)
    c.dump(OUT/'build.json',report)
    c.u.save(TEMP/'Strancice_Centrum.blend')
    print('CENTRE',report['counts'],report['groups'],len(checks))
if __name__=='__main__':main()
