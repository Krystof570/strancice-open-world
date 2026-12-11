"""Reusable Czech street modules, public furniture and vegetation geometry."""
from math import cos, pi, sin, tau
from random import Random

from mathutils import Vector

from architecture import Opening, Wall
from mesh import Geometry


def furnishing(name):
    g=Geometry()
    box,pipe,beam=g.box,g.pipe,g.beam
    if name=="Bench_Courtyard":
        for x in (-.68,.68):
            beam("Cast support",(x,-.19,.04),(x,-.19,.45),.073,.115,"RailBlack")
            beam("Cast support",(x,.22,.04),(x,.14,.93),.075,.102,"RailBlack")
            beam("Cast support",(x,-.22,.42),(x,.24,.42),.07,.08,"RailBlack")
        for y in (-.18,-.075,.03,.135,.24):
            box("Timber seat slats",(0,y,.47),(1.78,.086,.051),"WoodBrown")
        for j in range(3):
            box("Backrest slats",(0,.19+j*.025,.64+j*.118),(1.78,.089,.092),"WoodBrown")
        for x in (-.69,.69):
            for y in (-.18,-.075,.03,.135,.24):
                pipe("Seat bolts",(x,y,.491),(x,y,.502),.013,"Alloy",8)
    elif name=="Square_ConcretePlanter":
        outer=[(-.80,-.43),(.80,-.43),(.80,.43),(-.80,.43)]
        inner=[(-.72,-.35),(.72,-.35),(.72,.35),(-.72,.35)]
        for i in range(4):
            a,b,c,d=outer[i],outer[(i+1)%4],inner[(i+1)%4],inner[i]
            p=[(*a,.05),(*b,.05),(*b,.58),(*a,.58)]
            g.face("Concrete planter wall",p,"Concrete")
            g.face("Concrete top edge",[(*a,.58),(*b,.58),(*c,.58),(*d,.58)],"LimeWhite")
            g.face("Concrete interior",[(*d,.58),(*c,.58),(*c,.43),(*d,.43)],"Concrete")
        g.face("Soil",[(*x,.444) for x in inner],"DarkStone")
    elif name=="Sokolska_ConeLamp":
        pipe("Pole",(0,0,.03),(0,0,4.35),.051,"MetalGrey",16,.034)
        pipe("Pole sleeve",(0,0,.03),(0,0,.44),.065,"RailBlack",16,.062)
        pipe("Pole cap",(0,0,4.35),(0,0,4.48),.048,"MetalGrey",16,.065)
        pipe("Frosted cone",(0,0,4.38),(0,0,4.64),.069,"Linen",22,.211)
        pipe("Lamp head",(0,0,4.64),(0,0,4.68),.213,"RailBlack",22,.196)
        for t in (0,tau/3,2*tau/3):
            pipe("Lamp cage",(.065*cos(t),.065*sin(t),4.4),(.205*cos(t),.205*sin(t),4.66),
                 .012,"MetalGrey",7)
    elif name=="Square_Bollard":
        pipe("Powder-coated post",(0,0,.01),(0,0,.773),.055,"RailBlack",14)
        pipe("Reflective cap",(0,0,.73),(0,0,.778),.056,"Alloy",14)
        pipe("Cap bevel",(0,0,.778),(0,0,.789),.055,"RailBlack",14,.046)
        pipe("Flat base plate",(0,0,.014),(0,0,.035),.083,"RailBlack",12)
    elif name=="Municipal_BikeStand":
        path=[(-.24,0,.025),(-.24,0,.58),(-.22,0,.67),(-.15,0,.73),(.15,0,.73),
              (.22,0,.67),(.24,0,.58),(.24,0,.025)]
        for a,b in zip(path,path[1:]):
            pipe("Bike rack tube",a,b,.029,"MetalGrey",12)
        for x in (-.24,.24):
            pipe("Anchoring flanges",(x,0,.004),(x,0,.027),.065,"RailBlack",12)
    elif name=="Municipal_SlattedBin":
        pipe("Bin body",(0,0,.16),(0,0,.89),.183,"RailBlack",20,.194)
        for i in range(20):
            a=tau*i/20
            box("Oil finished slats",(.19*cos(a),.19*sin(a),.53),(.068,.021,.64),
                "WoodBrown",(-sin(a),cos(a),0))
        pipe("Steel opening",(0,0,.903),(0,0,.936),.215,"MetalGrey",28)
        pipe("Black insert",(0,0,.936),(0,0,.939),.147,"Black",24)
    return g


def module(name):
    g=Geometry()
    if name in {"Czech_DoubleCasement","Station_SegmentalWindow","Sokol_TallWindow","Public_PanelDoor",
                "Timber_Curtainwall"}:
        w=Wall(g,(-2,0),(2,0),True)
        values={
            "Czech_DoubleCasement":(1.22,1.56,"window","WhiteFrame","Concrete","street"),
            "Station_SegmentalWindow":(1.12,2.32,"tall","WoodBrown","Quoin","station"),
            "Sokol_TallWindow":(1.02,3.24,"tall","WoodBrown","Concrete","sokol"),
            "Public_PanelDoor":(1.77,3.0,"door","WoodBrown","Quoin","station"),
            "Timber_Curtainwall":(2.42,3.15,"curtain","WoodRed","DarkStone","curtain"),
        }
        width,height,kind,mat,head,style=values[name]
        w.trim_opening(Opening(2,0,width,height,kind),mat,head,"GlassBlue",style)
    if name=="Zinc_RainwaterPipe":
        coordinates=[(0,-.24,3.5),(0,-.16,3.36),(0,-.10,3.27),(0,-.10,.21),(0,-.25,.04)]
        for a,b in zip(coordinates,coordinates[1:]):
            g.pipe("Zinc pipe",a,b,.052,"MetalGrey",14)
        for z in (.49,1.62,2.93):
            g.pipe("Mounting brackets",(0,0,z),(0,-.136,z),.019,"RailBlack",10)
    if name=="Chimney_ClayFlue":
        g.box("Chimney shaft",(0,0,.52),(.67,.55,1.04),"LimeWhite")
        g.box("Water table",(0,0,1.07),(.81,.69,.096),"Concrete")
        g.pipe("Flue",(0,0,1.115),(0,0,1.37),.132,"RoofRed",18)
        g.pipe("Flue hole",(0,0,1.369),(0,0,1.374),.085,"Black",16)
    if name=="Sandstone_WindowSill":
        g.box("Sandstone top",(0,-.10,.055),(1.44,.32,.11),"QuoinLight")
        g.box("Drip lip",(0,-.25,.026),(1.48,.055,.077),"Quoin")
    return g


def trunk(g, name, path, color):
    sections=[]
    for i,(p,radius) in enumerate(path):
        start=path[max(i-1,0)][0]
        end=path[min(i+1,len(path)-1)][0]
        direction=(end-start).normalized()
        u=direction.cross(Vector((0,1,0))).normalized()
        v=direction.cross(u).normalized()
        sections.append([p+radius*(u*cos(tau*j/10)+v*sin(tau*j/10))*(1+.055*sin(3*tau*j/10))
                         for j in range(10)])
    g.face(name,sections[0][::-1],color)
    g.face(name,sections[-1],color)
    for lower,upper in zip(sections,sections[1:]):
        for i in range(10):
            j=(i+1)%10
            g.face(name,[lower[i],lower[j],upper[j],upper[i]],color,smooth=True)


def leaf(g, rng, pos, width, length, section):
    direction=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.45,1.)))
    if direction.length < .1:
        direction=Vector((0,0,1))
    direction.normalize()
    u=direction.orthogonal().normalized()
    v=direction.cross(u).normalized()
    bend=length*rng.uniform(.14,.46)
    center=Vector(pos)
    points=[center-u*width*.5,center+u*width*.5,center+(direction*.47+v*.11)*length+u*width*.5,
            center+(direction*.47+v*.11)*length-u*width*.5]
    tip=[center+direction*length+v*bend - u*width*.34,center+direction*length+v*bend + u*width*.34]
    x,y=section%4,section//4
    left,right=(x+.017)/4,(x+.983)/4
    bottom,top=(3-y+.017)/4,(3-y+.983)/4
    middle=(bottom+top)/2
    g.face("Two-sided alpha foliage",points,"Leaves",[(left,bottom),(right,bottom),(right,middle),(left,middle)],True)
    g.face("Two-sided alpha foliage",[points[3],points[2],tip[1],tip[0]],"Leaves",
           [(left,middle),(right,middle),(right,top),(left,top)],True)


def tree(name, seed, height, span, lod):
    r=Random(seed)
    g=Geometry()
    bark="BarkGrey" if name.endswith("Tall") else "BarkWarm"
    zfloor=0.0
    core=[(Vector((0,0,zfloor)),height*.024),(Vector((.12,-.10,height*.23)),height*.019),
          (Vector((-.20,.15,height*.48)),height*.013),(Vector((-.31,.28,height*.69)),height*.006),
          (Vector((-.31,.33,height*.92)),height*.0014)]
    trunk(g,"Trunk",core,bark)
    for i in range(6):
        a=tau*i/6
        g.pipe("Root buttresses",(.02,.01,.25),(.47*cos(a),.47*sin(a),.018),height*.009,bark,8,.029)
    boughs=17 if lod==0 else 10
    for i in range(boughs):
        a=i*2.39996323+r.uniform(-.20,.20)
        t=(i+1)/(boughs+1)
        radius=span*.49*sin(pi*(.17+.77*t)) * r.uniform(.72,1.0)
        base=Vector((-.30*t,.22*t,height*(.30+.54*t)))
        angle=Vector((cos(a),sin(a),0))
        cross=Vector((-sin(a),cos(a),0))
        p1=base+angle*radius*.31+Vector((0,0,height*.07))
        p2=base+angle*radius*.75+cross*r.uniform(-.33,.33)+Vector((0,0,height*.125))
        p3=base+angle*radius*.98+Vector((0,0,height*.14))
        trunk(g,"Secondary branches",[(base,.089*(1-.65*t)),(p1,.061*(1-.56*t)),(p2,.031),(p3,.008)],bark)
        for j in range(7 if lod==0 else 4):
            side=1 if j%2 else -1
            q0=p1.lerp(p3,(j+1)/8)
            q1=q0+angle*r.uniform(.13,.56)+cross*side*span*r.uniform(.062,.202)+Vector((0,0,r.uniform(.36,1.30)))
            g.pipe("Twigs",q0,q1,.023 if lod==0 else .024,bark,7,.003)
            for k in range(50 if lod==0 else 52):
                f=r.random()
                p=q0.lerp(q1,f)+Vector((r.gauss(0,.35),r.gauss(0,.35),r.gauss(.21,.46)))
                width=r.uniform(.15,.25) if lod==0 else r.uniform(.19,.31)
                leaf(g,r,p,width,width*r.uniform(1.52,2.15),r.randrange(16))
    return g


def grass():
    g=Geometry()
    r=Random(3532)
    for i in range(64):
        w=r.uniform(.018,.049)
        h=r.uniform(.17,.48)
        a=r.uniform(0,tau)
        c=Vector((r.gauss(0,.115),r.gauss(0,.115),.0))
        u=Vector((cos(a),sin(a),0))
        lean=u*r.uniform(.14,.28)
        pts=[c-u*w,c+u*w,c+u*w*.8+lean*.30+Vector((0,0,h*.51)),
             c-u*w*.8+lean*.30+Vector((0,0,h*.51))]
        g.face("Grass blades",pts,"GrassStem")
        g.face("Grass blades",[pts[3],pts[2],c+lean+Vector((0,0,h))],"GrassStem")
        g.face("Grass reverse",pts[::-1],"GrassStem")
        g.face("Grass reverse",[c+lean+Vector((0,0,h)),pts[2],pts[3]],"GrassStem")
    return g
