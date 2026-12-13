"""Model a fictional Czech regional bus and an extendable Vltava regional EMU."""
import argparse
from dataclasses import dataclass
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from vehicles import TRAIN_PIVOTS


@dataclass(frozen=True)
class Transit:
    length:float
    width:float
    height:float
    floor:float
    belt:float
    display:str
    rail:bool
    axles:tuple
    openings:tuple
    cab:bool


MODELS={
    "Bus_Pomezi":Transit(12.04,2.54,3.24,.395,1.39,"SOW  502  STRANCICE",False,
        (-3.29,2.83),((-1,-.58,1.25),(-1,4.52,1.15)),True),
    "Vltava_Head":Transit(24.67,2.90,3.763,.55,1.49,"SOW  VLTAVA",True,
        (-8.15,8.15),((-1,-5.40,1.35),(1,-5.40,1.35),(-1,6.54,1.35),(1,6.54,1.35)),True),
    "Vltava_Middle":Transit(19.85,2.90,3.763,.55,1.49,"SOW  VLTAVA",True,
        (-6.77,6.77),((-1,-4.18,1.35),(1,-4.18,1.35),(-1,4.18,1.35),(1,4.18,1.35)),False),
}
OUT=u.OUT/"Transit"


def finishes():
    u.FINISH.update({
        "IvoryShell":("#d7dbd5",.295,.29,"Clearcoat",.35),
        "TransitAccent":("#1f6b6d",.294,.51,"Clearcoat",.26),
        "TransitContrast":("#2f4d57",.47,.12,"Polymer",0),
        "SeatCover":("#39485b",.73,.0,"Textile",0),
        "SeatInsert":("#53677b",.68,.0,"Textile",0),
        "SeatShell":("#45423d",.60,.05,"Polymer",0),
        "Aisle":("#585651",.72,0,"Tire",0),
        "DoorYellow":("#cead57",.37,.35,None,0),
        "Matrix":("#e3a94a",.42,0,None,0),
        "LED_Interior":("#f4efe5",.3,0,None,0),
        "TrainUnderframe":("#333a3f",.52,.42,None,0),
        "RailPolish":("#7d868a",.25,.84,None,0),
    })
    for name,color,strength in (("Matrix",(1,.44,.10,1),1.25),("LED_Interior",(1,.93,.80,1),1.20)):
        shade=u.material(name).node_tree.nodes.get("Principled BSDF")
        shade.inputs["Emission Color"].default_value=color
        shade.inputs["Emission Strength"].default_value=strength


def sample(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def bar(g,name,a,b,width,depth,mat):
    g.beam(name,a,b,width,depth,mat)


def window(g,name,x0,x1,y,z0,z1,side,lod):
    yh=y*side
    outline=[(x0,yh,z0+.05),(x0+.055,yh,z0),(x1-.06,yh,z0),(x1,yh,z0+.052),
             (x1,yh,z1-.057),(x1-.06,yh,z1),(x0+.05,yh,z1),(x0,yh,z1-.05)]
    center=sum(map(Vector,outline),Vector())/len(outline)
    pane=[center.lerp(Vector(v),.946)+Vector((0,.008*side,0)) for v in outline]
    u.strip(g,name,[outline+[outline[0]],pane+[pane[0]]],"Trim",reverse=side<0)
    u.face_panel(g,name,pane,"GlassDark",(0,side,0),.003,.003)
    if not lod:
        g.beam(name,(x0+.08,(y+.012)*side,z1-.20),(x1-.08,(y+.012)*side,z1-.20),.018,.014,"TransitContrast")


def seat(g,name,x,y,z,forward,lod,driver=False):
    a=1 if forward else -1
    width=.46 if not driver else .48
    u.capsule(g,name,(x+a*.022,y,z+.426),(.475,width,.124),"SeatCover",10 if lod else 20)
    u.capsule(g,name,(x-a*.174,y,z+.659),(.119,width*.92,.477),"SeatShell",10 if lod else 20)
    u.capsule(g,name,(x-a*.123,y,z+.669),(.055,width*.78,.414),"SeatInsert",10 if lod else 20)
    if not lod:
        u.capsule(g,name,(x-a*.179,y,z+.894),(.105,width*.75,.149),"SeatCover",12)
        g.beam(name,(x,y-.144,z+.05),(x,y-.144,z+.40),.033,.035,"TrainUnderframe")
        g.beam(name,(x,y+.144,z+.05),(x,y+.144,z+.40),.033,.035,"TrainUnderframe")
        g.beam(name,(x-a*.171,y-.145,z+.778),(x-a*.171,y+.145,z+.778),.031,.034,"DoorYellow")


class Vehicle:
    def __init__(self,id,d,lod):
        self.id,self.d,self.lod=id,d,lod
        self.front=d.length*.5+(0.135 if id=="Vltava_Head" else 0)
        self.rear=self.front-d.length
        self.w=d.width*.5
        self.g=u.Geometry()
        self.pivots={}
        self.parts={}

    @property
    def roof(self): return self.d.height-.23

    def floor_point(self,x,y,z): return (x,y,z)

    def xy_skin(self,x,q,s):
        # Tumblehome towards roof and a rounded front/end corner.
        w=self.w-.153*q**2
        n=max(0,(x-(self.front-.8))/.8)
        b=max(0,((self.rear+.78)-x)/.78)
        w-=.215*(n*n+b*b)
        return (x,s*w,self.d.belt+(self.roof-self.d.belt)*q)

    def intervals(self,s):
        door=[(x-width/2,x+width/2) for side,x,width in self.d.openings if side==s]
        bounds=sorted([self.rear,self.front,*(v for a in door for v in a)])
        for a,b in zip(bounds,bounds[1:]):
            if any(l<.5*(a+b)<r for l,r in door): continue
            yield a,b

    def arch(self,x):
        if self.d.rail: return .704
        d=min(abs(x-a) for a in self.d.axles)/.610
        return .32+.72*max(0,1-d*d)**.5

    def shell(self):
        g=self.g
        for s in (-1,1):
            for a,b in self.intervals(s):
                xs=sample(a,b,max(10,int((b-a)*6/(self.lod+1))))
                base=[]
                for x in xs:
                    y=self.xy_skin(x,0,s)[1]
                    low=self.arch(x)
                    base.append([(x,y*.957,low),(x,y*.992,low+.066),
                                 (x,y,self.d.belt-.22),(x,y,self.d.belt-.046),(x,y,self.d.belt)])
                u.strip(g,"Body",base,"TransitAccent",reverse=s>0)
                # Round the lower sill and support wheel arch edges.
                edge=[r[0] for r in base]
                inside=[(x,y-s*.13,z-.042) for x,y,z in edge]
                u.strip(g,"Body",[edge,inside],"Trim",reverse=s<0)
                wide=b-a
                wcount=max(1,round(wide/(1.59 if self.d.rail else 1.49)))
                win=sample(a,b,wcount)
                for p,q in zip(win,win[1:]):
                    mid=self.xy_skin(.5*(p+q),.50,s)
                    height_hi=self.d.belt+.79*(self.roof-self.d.belt)
                    width=q-p
                    if width>.25:
                        edge=min(.045,width*.12)
                        window(g,"Windows",p+edge,q-edge,abs(mid[1]),self.d.belt+.014,height_hi,s,self.lod)
                        for e in (p,q):
                            rows=[[self.xy_skin(x,z,s) for x in (max(a,e-edge),min(b,e+edge))]
                                  for z in sample(0,.80,7)]
                            u.strip(g,"Body",rows,"IvoryShell",reverse=s>0)
                    else:
                        rows=[[self.xy_skin(x,z,s) for x in (p,q)] for z in sample(0,.80,7)]
                        u.strip(g,"Body",rows,"IvoryShell",reverse=s>0)
                if not self.lod:
                    bar(g,"Body",(a+.02,s*(self.w-.021),self.d.belt-.15),
                        (b-.02,s*(self.w-.021),self.d.belt-.15),.026,.018,"IvoryShell")
        xs=sample(self.rear,self.front,max(18,int(self.d.length*3)))
        for s in (-1,1):
            u.strip(g,"Body",[[self.xy_skin(x,q,s) for q in (.79,.87,1)] for x in xs],"IvoryShell",reverse=s>0)
        u.strip(g,"Body",[[((x), self.xy_skin(x,1,1)[1]*v,
                               self.roof+.203*(1-v*v)**.65) for v in sample(-1,1,20 if not self.lod else 10)]
                              for x in xs],"IvoryShell")
        g.box("Underframe",((self.front+self.rear)*.5,0,.62 if self.d.rail else .266),
              (self.d.length*.92,self.d.width*.77,.23 if self.d.rail else .24),"TrainUnderframe")
        g.box("CabinFloor",((self.front+self.rear)*.5,0,self.d.floor-.060),
              (self.d.length*.956,self.d.width*.883,.105),"Aisle")
        if not self.lod:
            for x in sample(self.rear+3.,self.front-3.,3):
                u.capsule(g,"RoofEquipment",(x,0,self.d.height-.028),(1.54,1.22,.070),"TransitContrast",24)
                for t in range(13):
                    g.beam("RoofEquipment",(x-.66+t*.10,-.44,self.d.height+.014),(x-.66+t*.10,.43,self.d.height+.014),
                           .019,.016,"Trim")

    def end(self,front):
        g=self.g
        direction=1 if front else -1
        x=self.front if front else self.rear
        cap="CabFront" if front else "EndRear"
        bottom=.59 if self.d.rail else .32
        def p(v,z,delta=0):
            section=min(1.,max(0.,(z-self.d.belt)/(self.roof-self.d.belt)))
            nose=(.163 if front and self.d.cab else .067)*(1-v*v)
            inset=.124*section**1.4*(1-v*v) if self.d.cab and front else 0
            return (x+direction*(nose-inset+delta),abs(self.xy_skin(x,section,1)[1])*v,z)
        rows=[[(p(v,t)) for v in sample(-1,1,18 if not self.lod else 8)] for t in sample(bottom,self.d.belt,12)]
        u.strip(g,cap,rows,"TransitAccent",reverse=front)
        upper=self.roof-.065
        if front and self.d.cab:
            u.strip(g,"CabGlazing",[[p(v,z,.009) for v in sample(-.89,.89,18)] for z in sample(self.d.belt+.024,upper-.205,12)],
                    "GlassDark",reverse=True)
            for left,right in ((-1,-.88),(-.012,.012),(.88,1)):
                r=[[p(v,z,.013) for v in (left,right)] for z in sample(self.d.belt,upper,13)]
                u.strip(g,cap,r,"TransitContrast",reverse=True)
            panel=[p(v,z,.023) for v,z in ((-.779,upper-.225),(.779,upper-.225),(.751,upper+.01),(-.751,upper+.01))]
            u.face_panel(g,cap,panel,"Display",(1,0,0),.023)
            if not self.lod: u.label(g,cap,self.d.display,p(0,upper-.103,.066),(1,0,0),1.43,"Matrix")
            if not self.lod:
                for s in (-1,1):
                    bar(g,"CabGlazing",p(s*.46,self.d.belt+.12,.026),p(s*.13,self.d.belt+.71,.026),.019,.021,"Trim")
        elif not self.d.cab or not front:
            u.strip(g,cap,[[p(v,z) for v in sample(-1,1,13)] for z in sample(self.d.belt,self.roof-.085,9)],
                    "IvoryShell",reverse=front)
            if self.d.rail:
                face=[p(v,z,.016) for v,z in ((-.37,.57),(.37,.57),(.37,2.78),(-.37,2.78))]
                u.face_panel(g,cap,face,"Trim",(direction,0,0),.067,.02)
                u.face_panel(g,cap,[p(v,z,.094) for v,z in ((-.286,.58),(.286,.58),(.286,2.64),(-.286,2.64))],
                             "TransitContrast",(direction,0,0),.027,.013)
        u.strip(g,cap,[[p(v,z) for v in sample(-1,1,18)] for z in (upper-.02,self.roof)],
                "IvoryShell",reverse=front)
        edges=sample(-1,1,20)
        u.strip(g,cap,[[p(v,self.roof) for v in edges],
            [(x,self.xy_skin(x,1,1)[1]*v,self.roof+.203*(1-v*v)**.65) for v in edges]],
            "IvoryShell",reverse=front)
        for side in (-1,1):
            pts=[p(side*v,z,.022) for v,z in ((.49,bottom+.32),(.89,bottom+.35),(.92,bottom+.51),(.50,bottom+.51))]
            u.face_panel(g,cap,pts,"Trim",(direction,0,0),.014)
            for i in range(3 if not self.lod else 1):
                a=p(side*(.55+i*.109),bottom+.419,.040)
                g.pipe(cap,a,Vector(a)+Vector((direction*.018,0,0)),.053,"Headlight" if front else "Taillight",16)
            a,b=p(side*.77,bottom+.58,.019),p(side*.93,bottom+.57,.019)
            bar(g,cap,a,b,.027,.028,"Amber")
        if self.d.rail:
            x0=x+direction*.06
            u.capsule(g,"Coupler",(x0,0,.64),(.270,.33,.23),"TrainUnderframe",16)
            g.beam("Coupler",(x0,0,.65),(x0+direction*.135,0,.65),.15,.122,"RailPolish")
            for s in (-1,1):
                g.pipe("Coupler",(x0,s*.14,.55),(x0+direction*.12,s*.145,.44),.029,"Trim",10)
        elif not self.lod:
            plate=p(0,bottom+.18,.027)
            u.capsule(g,cap,plate,(.052,.46,.104),"Plate",20)
            u.label(g,cap,"SOW 502",Vector(plate)+Vector((direction*.029,0,0)),(direction,0,0),.32,"Letters")

    def doors(self):
        g=self.g
        for i,(side,x,width) in enumerate(self.d.openings):
            kind="L" if side==1 else "R"
            for j,sgn in enumerate((-1,1)):
                part=f"Door_{kind}{i+1}_{j+1}"
                y=(self.w-.025)*side
                mid=x+sgn*width*.254
                floor=self.d.floor+.012
                self.pivots[part]=(x+sgn*width*.494,y,floor)
                self.parts[part]={"target":"sliding" if self.d.rail else "hinged",
                                  "travel_local_x_m":round(sgn*width*.49,3) if self.d.rail else 0,
                                  "panel_side":"left" if side==1 else "right","axis":"local Z for bus hinge"}
                g.box(part,(mid,y,floor+.26),(width*.486,.069,.51),"TransitAccent")
                g.box(part,(mid,y,floor+1.02),(width*.488,.067,.067),"DoorYellow")
                window(g,part,mid-width*.24,mid+width*.24,abs(y),floor+.50,floor+2.03,side,self.lod)
                g.box(part,(mid,y,floor+2.08),(width*.49,.067,.112),"TransitAccent")
                if not self.lod:
                    g.beam(part,(mid,y-side*.063,floor+.38),(mid,y-side*.063,floor+1.51),.031,.033,"DoorYellow")
                    g.pipe(part,(mid,y+side*.037,floor+.92),(mid,y+side*.057,floor+.92),.033,"DoorYellow",12)
            g.box("CabinFloor",(x,side*(self.w-.101),self.d.floor-.076),(width*.99,.28,.13),"Trim")
            top=floor+2.136
            band=[[(w,self.xy_skin(w,min(1,max(0,(z-self.d.belt)/(self.roof-self.d.belt))),side)[1],z)
                   for w in sample(x-width/2,x+width/2,10)]
                  for z in (top,self.d.belt+.80*(self.roof-self.d.belt))]
            u.strip(g,"Body",band,"IvoryShell",reverse=side<0)

    def accommodation(self):
        g=self.g
        cab_gap=2.06 if self.d.cab else .78
        left_end=self.rear+.86
        right_end=self.front-cab_gap
        xs=sample(left_end+.22,right_end-.18,max(4,int((right_end-left_end)/(.86 if self.d.rail else .775))))
        if self.lod==2:
            xs=xs[::3]
        seats=0
        for x in xs:
            for s in (-1,1):
                if any(side==s and abs(x-door)<width*.5+.27 for side,door,width in self.d.openings):
                    continue
                for y in (.465,.929):
                    if y>self.w-.20: continue
                    seat(g,"PassengerSeats",x,y*s,self.d.floor,True if not self.d.rail else x<0,self.lod)
                    seats+=1
        for s in (-1,1):
            inner_left,inner_right=self.rear+.40,self.front-.40
            clearances=[(x-width*.52,x+width*.52) for side,x,width in self.d.openings if side==s]
            if not self.d.rail:
                clearances += [(x-.70,x+.70) for x in self.d.axles]
            edges=sorted({inner_left,inner_right,*(v for gap in clearances for v in gap)})
            for a,b in zip(edges,edges[1:]):
                mid=(a+b)*.5
                if any(lo<mid<hi for lo,hi in clearances):
                    continue
                g.box("InteriorTrim",(mid,s*(self.w-.077),self.d.floor+.31),(b-a,.082,.44),"IvoryShell")
            for side,x,width in self.d.openings:
                if side!=s or self.lod: continue
                for hinge in (-1,1):
                    g.pipe("Handrails",(x+hinge*(width*.52+.10),s*(self.w-.20),self.d.floor+.03),
                           (x+hinge*(width*.52+.10),s*(self.w-.20),self.roof-.18),.022,"DoorYellow",11)
            for x in sample(left_end+.15,right_end-.05,4):
                if self.lod: break
                g.box("InteriorTrim",(x,s*.54,self.roof-.148),(1.43,.57,.047),"IvoryShell")
                g.box("InteriorTrim",(x,s*.43,self.roof-.179),(1.26,.092,.026),"LED_Interior")
        if self.d.cab:
            x=self.front-1.11
            y=.43 if not self.d.rail else 0
            z=self.d.floor+.20
            seat(g,"Cockpit",x,y,z,True,self.lod,driver=True)
            u.capsule(g,"Cockpit",(x+.65,y,self.d.belt+.071),(.630,.94,.228),"Leather",18)
            g.box("Cockpit",(x+.37,y,self.d.belt+.142),(.075,.52,.174),"Trim")
            g.box("Cockpit",(x+.326,y,self.d.belt+.142),(.027,.472,.115),"Display")
            if not self.lod:
                u.label(g,"Cockpit","12:42", (x+.310,y,self.d.belt+.152),(-1,0,0),.16,"Readout")
                if self.d.rail:
                    for side in (-1,1):
                        for i in range(5):
                            g.pipe("Cockpit",(x+.56+i*.05,y+.22*side,self.d.belt+.168),
                                   (x+.56+i*.05,y+.22*side,self.d.belt+.19),.017,"Amber" if i==4 else "Display",12)
                    g.pipe("Cockpit",(x+.41,y-.28,self.d.belt+.109),(x+.36,y-.294,self.d.belt+.331),.018,"RailPolish",16)
                else:
                    n=28
                    wheel=[Vector((x+.261+.063*sin(tau*i/n),y+.216*cos(tau*i/n),
                                    self.d.belt+.123+.216*sin(tau*i/n))) for i in range(n)]
                    for a,b in zip(wheel,wheel[1:]+wheel[:1]): g.pipe("Cockpit",a,b,.027,"Leather",8)
                    for a in wheel[::9]:
                        g.beam("Cockpit",(x+.261,y,self.d.belt+.123),a,.050,.037,"Trim")
            g.box("CabPartition",(x-.56,0,self.d.belt+.45),(.089,self.w*1.72,.34),"TransitContrast")
        elif not self.lod:
            for sky in (self.rear+.51,self.front-.47):
                g.box("InteriorTrim",(sky,0,2.40),(.069,.69,.198),"Display")
                u.label(g,"InteriorTrim","VLTAVA",(sky+(.04 if sky<0 else -.04),0,2.40),
                        (1 if sky<0 else -1,0,0),.46,"Matrix")
        self.seat_count=seats

    def running(self):
        g=self.g
        for i,x in enumerate(self.d.axles):
            if self.d.rail:
                ident="Bogie_A" if x>0 else "Bogie_B"
                self.pivots[ident]=(x,0,.53)
                for y in (-.793,.793):
                    g.box(ident,(x,y,.61),(3.36,.27,.25),"TrainUnderframe")
                    for shift in (-1.27,1.27):
                        g.box(ident,(x+shift,y,.452),(.405,.357,.248),"Trim")
                        for k in range(6 if not self.lod else 3):
                            z=.518+k*.027
                            g.pipe(ident,(x+shift,y,z),(x+shift,y,z+.018),.129,"RailPolish",18)
                        g.beam(ident,(x+shift-.21,y,.41),(x+shift+.223,y,.736),.057,.069,"BrakeDisc")
                g.box(ident,(x,0,.654),(1.35,1.78,.27),"TrainUnderframe")
                for k,shift in enumerate((1.27,-1.27)):
                    px=x+shift
                    name=f"Wheelset_{ident[-1]}{k+1}"
                    self.pivots[name]=(px,0,.46)
                    g.pipe(name,(px,-.938,.46),(px,.938,.46),.08,"TrainUnderframe",16)
                    for s in (-1,1):
                        for a,b,r,m in ((.721,.840,.46,"RailPolish"),(.693,.721,.484,"TrainUnderframe"),
                                        (.837,.897,.162,"RailPolish")):
                            g.pipe(name,(px,s*a,.46),(px,s*b,.46),r,m,42 if not self.lod else 20)
            else:
                for s in (-1,1):
                    name="Wheel_"+("FR" if s<0 else "FL") if x>0 else "Wheel_"+("RR" if s<0 else "RL")
                    y=s*1.02
                    self.pivots[name]=(x,y,.494)
                    o=y+s*.058
                    g.pipe(name,(x,y-s*.123,.494),(x,y+s*.124,.494),.492,"Tire",42 if not self.lod else 20)
                    g.pipe(name,(x,o,.494),(x,o+s*.081,.494),.306,"Aluminum",36 if not self.lod else 20)
                    g.pipe(name,(x,o+s*.031,.494),(x,o+s*.091,.494),.151,"TrainUnderframe",24)
                    if not self.lod:
                        for k in range(10):
                            a=tau*k/10
                            px,z=x+.202*cos(a),.494+.202*sin(a)
                            g.pipe(name,(px,o+s*.080,z),(px,o+s*.094,z),.023,"BrakeDisc",10)

    def build(self):
        self.shell()
        self.end(True)
        self.end(False)
        self.doors()
        self.accommodation()
        self.running()
        objects=self.g.build()
        for o in objects:
            n=o.name.partition(".")[0]
            if n in self.pivots:
                p=Vector(self.pivots[n])
                for v in o.data.vertices: v.co-=p
                o.location=p
        return objects


def collect(parts,name):
    col=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for o in parts:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col


def stats(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)


def views(m):
    l=m.d.length
    if m.d.rail:
        return [("Exterior",(l*.78,11,5.1),(1,0,1.8),52),
                ("Interior",(m.front-2.85,0,1.63),(m.rear+3.1,0,1.64),22),
                ("Cab",(m.front-2.35,.20,1.78),(m.front,.035,1.65),25)]
    return [("Exterior",(12.6,-10.65,4.30),(.15,0,1.51),42),
            ("Interior",(3.65,0,1.57),(-5,0,1.49),22),
            ("Cab",(3.96,-.40,1.45),(5.76,.49,1.16),25)]


def build(id,d):
    scene=u.start()
    finish=finishes()
    out=OUT/id
    out.mkdir(exist_ok=True,parents=True)
    records=[]
    for lod in (0,1,2):
        model=Vehicle(id,d,lod)
        objects=model.build()
        coll=collect(objects,f"LOD{lod}")
        name=f"SM_{id}_LOD{lod}.fbx"
        u.export(out/name,objects)
        records.append(dict(level=lod,fbx=name,triangles=stats(objects),parts=len(objects), seats=model.seat_count))
        for obj in objects:
            obj.name+=f".LOD{lod}"
        coll.hide_viewport=lod!=0
        coll.hide_render=lod!=0
        if lod==0: first=model
    assert records[0]["triangles"]>records[1]["triangles"]>=records[2]["triangles"],records
    u.stage(d.length,views(first))
    u.save(out/f"{id}.blend")
    report=dict(id=id,size_m=[d.length,d.width,d.height],
                placement_axes="Blender +X forward,+Y left,+Z up. UE +X forward,+Y right,+Z up",
                seat_count=first.seat_count,pivot_ue_cm={name:[round(p[0]*100,3),round(-p[1]*100,3),round(p[2]*100,3)]
                for name,p in first.pivots.items()},door_operations=first.parts,lod=records,
                origin="top of rail" if d.rail else "ground under wheelbase midpoint",
                track_gauge_mm=1435 if d.rail else None,
                height_source="asset relative to top of rail. Strancice platforms need elevation verification" if d.rail else "fictional regional bus",
                headcar_reference=TRAIN_PIVOTS if id=="Vltava_Head" else None,
                blender_version=bpy.app.version_string)
    (out/"asset.json").write_text(json.dumps(report,indent=2)+"\n")
    print("BUILT",id,first.seat_count,[r["triangles"] for r in records],flush=True)


def append_collection(file):
    prior=set(bpy.data.images)
    with bpy.data.libraries.load(str(file),link=False) as (source,dest):dest.collections=["LOD0"]
    for image in set(bpy.data.images)-prior:
        if image.source=="FILE" and image.filepath.startswith("//"):
            image.filepath=str((file.parent/image.filepath[2:]).resolve())
    return dest.collections[0]


def assembly():
    sc=u.start()
    finishes()
    p=OUT/"Vltava_Unit"
    p.mkdir(exist_ok=True)
    base=append_collection(OUT/"Vltava_Head/Vltava_Head.blend")
    centre=append_collection(OUT/"Vltava_Middle/Vltava_Middle.blend")
    base.name="Vltava · driving coach"
    centre.name="Vltava · passenger coach"
    gap=.39
    centre_x=-12.20-gap-9.925
    tail_x=centre_x-9.925-gap-12.20
    placements=[("Head_A",base,0.,0.),("Coach_B",centre,centre_x,0.),("Head_C",base,tail_x,pi)]
    for name,collection,x,angle in placements:
        ob=bpy.data.objects.new(name,None)
        sc.collection.objects.link(ob)
        ob.empty_display_size=.6
        ob.instance_type="COLLECTION"
        ob.instance_collection=collection
        ob.location.x=x
        ob.rotation_euler.z=angle
    rail=u.Geometry()
    rail.box("Rail deck bench",(-22,0,-.27),(87,3.66,.25),"Aisle")
    for s in (-1,1):
        rail.box("Running rail",(-22,s*.7535,-.047),(87,.072,.094),"RailPolish")
    for idx in range(130):
        rail.box("Rail sleepers",(-59+idx*.61,0,-.128),(.207,2.49,.101),"Trim")
    collect(rail.build(),"Track · 1 435 mm reference")
    u.stage(23,[("Unit",(15.0,45.0,17.4),(-21.0,0,1.25),33)])
    u.save(p/"Vltava_Unit.blend")
    info={"configuration":[{"car":ob,"module":c.name,"position_ue_cm":[round(x*100,3),0,0],"yaw_ue_deg":round(angle*180/pi,1)}
                            for ob,c,x,angle in placements],
          "nominal_track_gauge_mm":1435,"example_coupler_clearance_m":gap,"body_length_m":round(2*24.67+19.85+2*gap,2),
          "anchor_contract":"same orientation and rail-top datum as V0.4.2 EMU_Vltava_Headcar. Use the existing Strancice rail axis and verified future track elevations.",
          "station_placement_status":"illustrative; verify platform height and swept curve clearance in UE"}
    (p/"assembly.json").write_text(json.dumps(info,indent=2)+"\n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models",nargs="*",choices=MODELS,default=list(MODELS))
    parser.add_argument("--assembly",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for id in args.models:build(id,MODELS[id])
    if args.assembly:assembly()


if __name__=="__main__":
    main()
