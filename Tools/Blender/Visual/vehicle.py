"""Original compact estate render mesh using Codex's existing Chaos skeleton contract."""
from math import cos, sin, sqrt, tau

import bpy
from mathutils import Vector

from mesh import Geometry, select

WHEEL_CENTERS = {
    "wheel_fl": (1.29,.79,.34),
    "wheel_fr": (1.29,-.79,.34),
    "wheel_rl": (-1.29,.79,.34),
    "wheel_rr": (-1.29,-.79,.34),
}
RADIUS=.324
WIDTH=.212


def strip(g,name,rings,mat, smooth=False,end_caps=False):
    if end_caps:
        g.face(name,rings[0][::-1],mat,smooth=smooth)
        g.face(name,rings[-1],mat,smooth=smooth)
    n=len(rings[0])
    for a,b in zip(rings,rings[1:]):
        for i in range(n-1):
            g.face(name,[a[i],a[i+1],b[i+1],b[i]],mat,smooth=smooth)


BODY=[
    (-2.17,.71,.64,.58,.205),(-2.10,.83,.76,.71,.185),(-1.95,.884,.82,.77,.186),
    (-1.82,.898,.84,.80,.186),(-1.70,.895,.846,.807,.197),(-1.29,.887,.869,.835,.20),
    (-.86,.850,.887,.849,.22),(-.66,.85,.882,.850,.21),(-.21,.854,.89,.853,.205),
    (.37,.86,.873,.837,.20),(.84,.865,.840,.805,.19),(1.29,.883,.800,.762,.186),
    (1.74,.866,.773,.731,.183),(1.99,.840,.724,.678,.183),
    (2.12,.808,.666,.622,.187),(2.18,.715,.610,.56,.235),
]


def interpolate(x,samples):
    for (a,*lower),(b,*upper) in zip(samples,samples[1:]):
        if a<=x<=b:
            r=(x-a)/(b-a)
            return tuple(lo+r*(hi-lo) for lo,hi in zip(lower,upper))
    return samples[-1][1:]


def body(g):
    xs=sorted({*(p[0] for p in BODY),
               *(round(-2.16+i*.042,4) for i in range(104)),
               *(round(c+.377*cos(tau*i/96),5) for c in (-1.29,1.29) for i in range(49))})
    for sign in (-1,1):
        surfaces=[]
        for x in xs:
            half,h,side,z=interpolate(x,BODY)
            d=min(abs(x-c) for c in (-1.29,1.29))
            arch=.34+sqrt(max(0.,.377**2-d*d)) if d<.377 else z
            lower=max(z,arch)
            bulge=max(0.,1.0-d/.52) *.026
            ring=[(x,sign*(half-.084),z) if d>=.377 else (x,sign*(half-.084),lower-.026),
                  (x,sign*(half-.022+bulge),lower),
                  (x,sign*(half+.006+bulge),min(side-.025,lower+.066)),
                  (x,sign*(half+bulge),side-.023),
                  (x,sign*(half-.032),side+.016),
                  (x,sign*(half-.095),h+.010),
                  (x,sign*(half-.22),h+.018),
                  (x,0,h+.029)]
            surfaces.append(ring if sign>0 else ring[::-1])
        strip(g,"Stamped exterior",surfaces,"PaintBlue",True)
    # Close the stamped shell at each end with a curved fascia. Interior trim
    # and optics sit ahead of this surface, rather than a flat open black end.
    for end in (-1,1):
        nose=2.199 if end>0 else 2.169
        bands=[(.229,.69,.095),(.278,.727,.032),(.370,.758,.008),
               (.478,.761,0),(.552,.751,.005),(.607,.711,.024),(.644,.617,.041)]
        levels=[[(end*(nose-back-.126*abs(i/14)**2.5),i*width/14,z)
                 for i in range(-14,15)] for z,width,back in bands]
        for j,(low,high) in enumerate(zip(levels,levels[1:])):
            for i in range(len(low)-1):
                face=[low[i],low[i+1],high[i+1],high[i]]
                g.face("Sculpted bumper fascia",face if end>0 else face[::-1],
                       "PaintBlue" if j else "DarkTrim",smooth=True)
        for side in (-1,1):
            top=[(end*(nose+.013-.045*q),side*(.31+.46*q),.592+.09*q)
                 for q in (0.,.32,.66,1.)]
            bottom=[(x+end*.005,y,z-.063+.02*k/3) for k,(x,y,z) in enumerate(top)]
            for i in range(3):
                g.panel("Exposed headlamp optics" if end>0 else "Exposed tail lamp optics",
                        [bottom[i],bottom[i+1],top[i+1],top[i]],.024,"Headlight" if end>0 else "Taillight")
                g.beam("Refractor strip",bottom[i],bottom[i+1],.015,.014,"Linen" if end>0 else "Taillight")
    # Bumpers and underpan have shaped cross-sections, not intersecting wheel meshes.
    for sign in (-1,1):
        x=2.175 if sign==1 else -2.161
        g.box("Lower central splitter",(x-sign*.072,0,.246),(.118,1.10,.033),"DarkTrim")
        g.box("Number plate recess",(x+sign*.012,0,.418),(.067,.414,.139),"DarkTrim")
        g.box("Original registration insert",(x+sign*.049,0,.418),(.011,.397,.095),"Linen")
    g.box("Underbody",(-.04,0,.289),(3.36,1.32,.19),"DarkTrim")
    for x in (-1.99,1.80):
        g.box("Lower crossmember",(x,0,.246),(.24,1.31,.10),"DarkTrim")
    for y in (-.861,.861):
        g.beam("Rocker trims",(-.93,y,.269),(.916,y,.263),.069,.107,"DarkTrim")
    for sign in (-1,1):
        # The panel gaps are fine fitted strips, recessed visually by the dark seal.
        y=sign*.861
        for x in (-.87,.22,1.03):
            g.beam("Door and fender seams",(x,y,.39),(x-.03,sign*.818,.803),.008,.008,"DarkTrim")
        for x in (-.50,.62):
            g.box("Flush door handles",(x,sign*.864,.765),(.16,.047,.045),"PaintBlue")
            g.box("Handle recess",(x,sign*.889,.758),(.13,.01,.014),"DarkTrim")
        if sign==1:
            g.box("Fuel hatch rim",(-1.58,.900,.76),(.215,.019,.157),"DarkTrim")
            g.box("Flush fuel hatch",(-1.58,.912,.76),(.196,.017,.138),"PaintBlue")

    cross=[
        (-1.97,.709,.863,.816,.86),(-1.76,.744,.912,.762,1.08),
        (-1.53,.751,.91,.660,1.319),(-1.33,.75,.91,.660,1.393),
        (-.88,.75,.91,.658,1.435),(-.28,.75,.909,.656,1.456),
        (.31,.746,.898,.654,1.441),(.57,.74,.886,.645,1.413),
        (.78,.739,.871,.650,1.335),(1.18,.743,.850,.69,1.079),
        (1.44,.751,.823,.725,.876),
    ]
    for sign in (-1,1):
        rings=[]
        for x,y,z,Y,Z in cross:
            section=[(x,0,Z+.028),(x,sign*Y*.59,Z+.024),
                     (x,sign*(Y-.035),Z+.012),(x,sign*Y,Z)]
            rings.append(section[::-1] if sign>0 else section)
        # Only the central sections are a painted roof. Front/rear slopes form glass.
        strip(g,"Roof outer skin",rings[2:9],"PaintBlue",True)
        strip(g,"Wrap front windscreen",rings[8:],"GlassDark",True)
        strip(g,"Rear tailgate glazing",rings[:3],"GlassDark",True)
        for j in range(len(cross)-1):
            a,b=cross[j],cross[j+1]
            x,y,z,Y,Z=a
            x2,y2,z2,Y2,Z2=b
            q=[(x,sign*y,z),(x2,sign*y2,z2),(x2,sign*Y2,Z2),(x,sign*Y,Z)]
            g.face("Cabin side glazing",q[::-1] if sign>0 else q,"GlassDark",smooth=True)
            g.beam("Window chrome belt",q[0],q[1],.028,.034,"Alloy")
            g.beam("Roof side drip trim",q[3],q[2],.013,.027,"DarkTrim")
        for i in (0,2,4,6,8,10):
            x,y,z,Y,Z=cross[i]
            w=.122 if i in (2,8) else .075
            g.beam("A B C and D structural pillars",(x,sign*y,z),(x,sign*Y,Z+.006),w,.115,"PaintBlue")
        g.beam("Black central window pillar",(-.26,sign*.757,.90),(-.28,sign*.663,1.444),.116,.065,"DarkTrim")
        g.beam("Mirror stalk",(.75,sign*.77,.924),(.78,sign*.911,.965),.052,.05,"DarkTrim")
        g.box("Mirror painted shell",(.80,sign*.952,1.003),(.216,.187,.091),"PaintBlue")
        g.box("Mirror glass",(.678,sign*.956,1.003),(.015,.149,.061),"Alloy")
        g.beam("Roof carrier",( -1.40,sign*.517,1.439),(.41,sign*.529,1.481),.055,.052,"MetalGrey")
    # Two-part front lamp lenses and a recessed lower intake.
    for side in (-1,1):
        a,b,c,d=[(x,side*y,z) for x,y,z in
                 [(2.155,.298,.578),(2.102,.700,.601),(2.014,.811,.684),(2.111,.298,.654)]]
        a,b,c,d=map(Vector,(a,b,c,d))
        g.panel("Front headlamp lenses",[a,b,c,d],.037,"Headlight")
        g.beam("Daytime running light",a.lerp(d,.30),b.lerp(c,.47),.023,.028,"Linen")
        g.beam("Amber side flash",b.lerp(c,.70),c,.036,.025,"Amber")
        a,b,c,d=[(x,side*y,z) for x,y,z in
                 [(-2.141,.435,.566),(-2.123,.773,.573),(-2.052,.816,.699),(-2.13,.442,.72)]]
        a,b,c,d=map(Vector,(a,b,c,d))
        g.panel("Rear light main lens",[a,b,c,d],.036,"Taillight")
        g.beam("Rear reverse strip",a.lerp(d,.40),b.lerp(c,.41),.018,.028,"Alloy")
        for dx in (0,.055,.11):
            g.box("Vertical rear LED optics",(-2.154+dx*.13,side*(.526+dx),.628),
                  (.012,.026,.072),"Taillight")
        g.box("Front lower fog light",(2.118,side*.655,.364),(.052,.15,.051),"Headlight")
        g.box("Rear bumper reflector",(-2.148,side*.648,.305),(.03,.175,.038),"Taillight")
    g.box("Black upper grille",(2.184,0,.615),(.080,.528,.092),"DarkTrim")
    for j in range(4):
        g.box("Upper grille slats",(2.227,0,.584+j*.019),(.018,.511,.007),"Alloy")
    g.box("Lower radiator intake",(2.177,0,.343),(.074,.828,.104),"DarkTrim")
    for j in range(11):
        g.box("Lower grille ribs",(2.219,(j-5)*.072,.343),(.017,.021,.097),"RailBlack")
    g.box("Hatch grip",(-2.15,0,.763),(.051,.36,.065),"DarkTrim")
    g.beam("Rear glass wiper",(-1.795,.145,1.066),(-1.738,-.258,1.121),.019,.024,"RailBlack")
    g.beam("Front wiper left",(1.161,.49,1.09),(1.276,-.125,1.006),.020,.025,"RailBlack")
    g.beam("Front wiper right",(1.160,.24,1.08),(1.252,-.545,1.012),.020,.025,"RailBlack")
    return g


def lathe(g,name,center,profiles,mat,n=48):
    x,y,z=center
    rings=[[(x+r*cos(tau*i/n),y+depth,z-r*sin(tau*i/n)) for i in range(n+1)] for r,depth in profiles]
    strip(g,name,rings,mat,True)


def wheel(center):
    g=Geometry()
    x,y,z=center
    s=1 if y>0 else -1
    half=WIDTH*.5
    tyre=[(.217,-half+.020),(.258,-half),(.304,-half+.008),(.322,-half+.025),
          (RADIUS,-half+.047),(RADIUS,half-.047),(.322,half-.025),(.304,half-.008),
          (.258,half),(.217,half-.020),(.205,half-.027),(.205,-half+.027),(.217,-half+.020)]
    lathe(g,"Radial tyre",center,tyre,"Rubber",56)
    out=s*(half-.024)
    face=(x,y+out,z)
    lathe(g,"Alloy rim barrel",center,[(.207,-half+.025),(.215,-half+.022),(.218,half-.022),
                                       (.210,half-.016),(.190,half-.019),(.187,-half+.027),(.207,-half+.025)],"Alloy")
    g.pipe("Vented rotor",(x,y+out-s*.054,z),(x,y+out-s*.037,z),.154,"BrakeMetal",36)
    g.pipe("Dark center hub",(x,y+out-s*.039,z),(x,y+out+s*.008,z),.062,"Alloy",18)
    g.pipe("Hub cap",(x,y+out+s*.006,z),(x,y+out+s*.014,z),.035,"DarkTrim",16)
    for i in range(5):
        a=tau*i/5
        for offset in (-.16,.16):
            p=(x+.051*cos(a),face[1],z+.051*sin(a))
            q=(x+.194*cos(a+offset),face[1]-s*.016,z+.194*sin(a+offset))
            g.beam("Split alloy spokes",p,q,.032,.035,"Alloy")
        ax,az=x+.041*cos(a+.60),z+.041*sin(a+.60)
        g.pipe("Wheel bolts",(ax,face[1],az),(ax,face[1]+s*.017,az),.008,"BrakeMetal",8)
    for i in range(52):
        a=tau*i/52
        for k in (-1,1):
            b=a+k*.015
            rr=RADIUS-.0105
            px,pz=x+rr*cos(b),z+rr*sin(b)
            g.beam("Shoulder tread blocks",(px,y+k*.035,pz),(px,y+k*.083,pz),
                   .017,.006,"DarkTrim")
    return g


def add_rig():
    pieces=[]
    for bone,shape in (("chassis",body(Geometry())),*((n,wheel(c)) for n,c in WHEEL_CENTERS.items())):
        for obj in shape.build():
            group=obj.vertex_groups.new(name=bone)
            group.add(range(len(obj.data.vertices)),1,"REPLACE")
            pieces.append(obj)
    armature=bpy.data.armatures.new("Strancice visual skeleton")
    rig=bpy.data.objects.new("Armature",armature)
    bpy.context.collection.objects.link(rig)
    select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    chassis=armature.edit_bones.new("chassis")
    chassis.head=(0,0,0)
    chassis.tail=(0,.35,0)
    for n,c in WHEEL_CENTERS.items():
        bone=armature.edit_bones.new(n)
        bone.head=c
        bone.tail=Vector(c)+Vector((0,.20,0))
        bone.parent=chassis
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh_data=bpy.data.meshes.new("Lipa 1.6 exterior")
    mesh=bpy.data.objects.new("Lipa_16",mesh_data)
    bpy.context.collection.objects.link(mesh)
    select([mesh,*pieces])
    bpy.ops.object.join()
    mesh.parent=rig
    mesh.modifiers.new("Rigid exterior wheel groups","ARMATURE").object=rig
    return rig,mesh
