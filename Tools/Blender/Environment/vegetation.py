"""Instancable botanical models with species-distinct silhouettes and LODs."""
from math import cos, exp, pi, sin, tau
from random import Random

from mathutils import Vector

from common import Geometry
from set_dressing import grass as base_grass, trunk

TREES={
    # height, crown span, first crown branch as fraction, bark, distribution
    "Lipa_Crown":(13.,8.40,.27,"TreeBark","linden"),
    "Dub_Spread":(14.5,12.1,.24,"TreeBark","oak"),
    "Briza_Slender":(14.6,6.2,.36,"LightBark","birch"),
    "Javor_Domed":(12.7,9.3,.28,"TreeBark","maple"),
    "Smrk_Conical":(16.6,7.3,.14,"PineBark","spruce"),
    "Borovice_Umbrella":(14.9,8.5,.51,"PineBark","pine"),
    "Okrasny_Kompaktni":(5.3,4.35,.27,"LightBark","ornamental"),
}
UNDERGROWTH=("Dense_Shrub","Trimmed_Hedge","Roadside_Grass","Meadow_Forbs","Forest_Ferns",
             "Leaf_Litter","Granite_Rock")


def leaf_shape(kind):
    if kind=="oak":
        return [(0.,0),(-.28,.19),(-.26,.32),(-.64,.42),(-.43,.57),(-.57,.72),(-.26,.81),
                (0.,1.),(.28,.82),(.52,.70),(.35,.55),(.60,.42),(.23,.30),(.26,.17)]
    if kind=="maple":
        return [(0.,0),(-.35,.24),(-.67,.56),(-.24,.49),(-.43,.74),(-.20,.69),
                (0.,1.),(.21,.70),(.49,.76),(.29,.50),(.69,.58),(.38,.25)]
    if kind in {"linden","ornamental"}:
        return [(0.,.04),(-.27,.0),(-.57,.14),(-.67,.41),(-.54,.66),(-.28,.87),(0.,1.),
                (.29,.87),(.58,.65),(.67,.38),(.54,.17),(.29,.0)]
    return [(0.,0.),(-.28,.18),(-.62,.42),(-.36,.74),(0.,1.),
            (.42,.69),(.64,.40),(.29,.18)]


def leaf(g,name,pos,direction,side,length,width,kind,palette):
    shape=leaf_shape(kind)
    pts=[Vector(pos)+direction*(length*y)+side*(width*x)+Vector((0,0,.038*sin(pi*y))) for x,y in shape]
    g.face(name,pts,palette,[(x+.5,y) for x,y in shape],True)


def needle_spray(g,pos,aim,axis,span,kind):
    for j in range(5):
        d=(j-2)*.34
        root=pos+aim*(j*span*.115)
        tail=root+aim*span*.55+axis*d*span
        top=root+aim*span*.20+Vector((0,0,span*.115))
        wing=axis*(span*.095)
        points=[root-wing*.26,tail+wing,tail-wing,top]
        # Three visible planes give the needle sprays silhouette near a camera.
        g.face("Needle sprays",points,"NeedleGreen",smooth=True)


def tree(name,level):
    height,span,minc,bark,kind=TREES[name]
    r=Random(sum(ord(x) for x in name))
    g=Geometry()
    bark_radius=height*(.020 if kind=="birch" else .027)
    basis=[(Vector((0,0,0)),bark_radius),(Vector((.12,-.09,.29*height)),bark_radius*.74),
           (Vector((-.20,.15,.57*height)),bark_radius*.44),(Vector((-.17,.04,.81*height)),bark_radius*.25),
           (Vector((.18,.05,.97*height)),bark_radius*.065)]
    trunk(g,"Non-uniform trunk",basis,bark)
    for i in range(7):
        a=tau*i/7
        g.pipe("Root buttresses",(.02,0,.267),(.58*cos(a),.58*sin(a),.019),bark_radius*.38,bark,8,.029)
    count=20 if level==0 else 13
    for i in range(count):
        raw=(i+.78)/(count+1)
        z=height*(minc+(1-minc)*raw*.88)
        a=i*2.39996323+r.uniform(-.31,.31)
        f=Vector((cos(a),sin(a),0))
        side=Vector((-f.y,f.x,0))
        start=Vector((-.092,.058,z))
        if kind=="spruce":
            radius=span*.47*max(.24,1-raw*.78)
        elif kind=="pine":
            radius=span*.49*(.68+raw*.38)
        elif kind=="birch":
            radius=span*.50*sin(pi*(.17+.65*raw))
        else:
            radius=span*.47*sin(pi*(.12+.78*raw))*r.uniform(.82,1.08)
        pitch=-.39 if kind=="spruce" else height*(.085 if kind=="oak" else .124)
        elbow=start+f*radius*.38+Vector((0,0,pitch*.44))
        tip=start+f*radius+side*r.uniform(-.30,.30)+Vector((0,0,pitch))
        trunk(g,"Tapered woody branches",[(start,.112*(1-raw*.78)),(elbow,.046*(1-raw*.55)),(tip,.009)],bark)
        for t in range(5 if level==0 else 3):
            sd=(-1)**t
            q0=elbow.lerp(tip,(t+.63)/5.5)
            q1=q0+f*radius*.24+side*sd*radius*r.uniform(.25,.55)+Vector((0,0,.55 if kind!="spruce" else .04))
            g.pipe("Twigs",q0,q1,.016 if level==0 else .024,bark,6,.007)
            if kind in {"spruce","pine"}:
                sprays=22 if level==0 else 12
                for j in range(sprays):
                    p=q0.lerp(q1,j/sprays)+f*r.uniform(-.27,.20)+Vector((0,0,r.uniform(-.16,.19)))
                    needle_spray(g,p,(q1-q0).normalized(),side,r.uniform(.29,.64)*(1.3 if level else 1.),kind)
                continue
            for j in range(45 if level==0 else 24):
                p=q0.lerp(q1,r.random())+f*r.gauss(.22,.37)+side*r.gauss(0,.41)+Vector((0,0,r.gauss(.24,.50)))
                fd=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.70,.57))).normalized()
                cl=fd.cross(Vector((0,0,1))).normalized()
                size=r.uniform(.158,.258)*(1.26 if level else 1.)
                color=r.choices(("LeafDeep","LeafLime","LeafGold"),(0.61,.376,.014))[0]
                leaf(g,"Shared leaf geometry",p,fd,cl,size*1.65,size,kind,color)
    return g


def plants(name):
    if name=="Roadside_Grass":
        return base_grass()
    g=Geometry();r=Random(sum(ord(x) for x in name))
    if name in {"Dense_Shrub","Trimmed_Hedge"}:
        long=1.45 if name=="Trimmed_Hedge" else .82
        for i in range(27):
            x=r.uniform(-long/2,long/2);y=r.uniform(-.33,.33)
            p=Vector((x,y,.06)); q=Vector((x,y,r.uniform(.46,.93)))
            q.x+=r.uniform(-.18,.18)
            g.pipe("Shrub stem",p,q,.018,"TreeBark",7,.005)
            for k in range(15):
                dc=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.55,.61))).normalized()
                q0=p.lerp(q,r.uniform(.22,1.02))+dc*r.uniform(.07,.17)
                leaf(g,"Shrub leaves",q0,dc,dc.cross(Vector((0,0,1))).normalized(),.17,.102,"linden","LeafDeep")
    elif name=="Meadow_Forbs":
        for i in range(24):
            p=Vector((r.uniform(-.32,.32),r.uniform(-.30,.30),0))
            v=Vector((r.uniform(-.11,.11),r.uniform(-.11,.11),r.uniform(.20,.49)))
            q=p+v
            g.pipe("Fine meadow stalk",p,q,.013,"GrassStem",6,.005)
            for j in (0,1,2):
                dp=Vector((cos(i+j*2.1),sin(i+j*2.1),.15))
                leaf(g,"Meadow leaves",p.lerp(q,(j+.65)/4),dp,Vector((-dp.y,dp.x,0)),.19,.042,"birch","LeafLime")
            if i%2==0:
                g.pipe("Wildflower head",q-Vector((0,0,.012)),q+Vector((0,0,.014)),.041,
                       "Linen" if i%4==0 else "TactileYellow",7)
    elif name=="Forest_Ferns":
        for i in range(9):
            a=i*tau/9
            p=Vector((0,0,0));f=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
            pts=[p+f*j*.081+Vector((0,0,.54*sin(j*pi/25))) for j in range(11)]
            for j,(p1,p2) in enumerate(zip(pts,pts[1:])):
                g.pipe("Fern petiole",p1,p2,.007,"GrassStem",5,.005)
                for s in (-1,1):
                    leaf(g,"Fern leaflets",p2,(side*s+f*.42).normalized(),f,
                         .139*sin(j*pi/11)+.046,.044,"birch","LeafDeep")
    elif name=="Leaf_Litter":
        for i in range(37):
            a=r.uniform(0,tau)
            f=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
            p=(r.uniform(-.48,.48),r.uniform(-.48,.48),r.uniform(.006,.026))
            leaf(g,"Dry fallen leaf",p,f,side,r.uniform(.087,.156),r.uniform(.052,.109),"oak","LeafGold")
    elif name=="Granite_Rock":
        angles=[i*tau/9 for i in range(9)]
        radius=[r.uniform(.36,.60) for _ in angles]
        a=[(rr*cos(t),rr*.74*sin(t),.012) for rr,t in zip(radius,angles)]
        b=[(rr*cos(t)*.84,rr*.65*sin(t),r.uniform(.13,.25)) for rr,t in zip(radius,angles)]
        g.prism("Weathered rock body",a,b,"Quoin")
        crown=(r.uniform(-.11,.11),r.uniform(-.07,.08),.314)
        for i,(p,q) in enumerate(zip(b,b[1:]+b[:1])):
            g.face("Fractured rock top",[p,q,crown],("QuoinLight","WornConcrete","Quoin")[i%3])
    return g
