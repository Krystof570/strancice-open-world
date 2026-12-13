"""Build the Strančice civilian fleet with fitted panels and rigid articulated meshes."""
import argparse
from dataclasses import dataclass
import json
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u


@dataclass(frozen=True)
class Design:
    title:str
    length:float
    width:float
    height:float
    wheelbase:float
    track:float
    radius:float
    tire:float
    paint:str
    roof:tuple
    belt:tuple
    width_curve:tuple
    label:str


FLEET={
    "Jiskra_City":Design("Jiskra City",3.86,1.75,1.489,2.50,1.51,.302,.195,"forest",
        (.050,.174,.548,.725),(.763,.866,.91,.852,.735),(.76,1,.96,1,.75),"SOW 101"),
    "Morava_Touring":Design("Morava Touring",4.66,1.852,1.472,2.76,1.61,.327,.218,"ink",
        (.043,.130,.621,.751),(.832,.923,.945,.897,.785),(.81,1,.965,1,.79),"SOW 202"),
    "Vela_Executive":Design("Vela Executive",4.83,1.88,1.441,2.84,1.63,.321,.224,"champagne",
        (.190,.302,.612,.752),(.83,.94,.916,.895,.813),(.91,.995,.963,1,.855),"SOW 303"),
    "Boreal_Cross":Design("Boreal Cross",4.46,1.91,1.681,2.68,1.66,.35,.231,"silver",
        (.078,.170,.613,.759),(.99,1.071,1.078,1.034,.96),(.865,1,.977,1,.85),"SOW 404"),
    "Atlas_Cargo":Design("Atlas Cargo",4.91,1.98,1.979,3.10,1.72,.336,.224,"cream",
        (.035,.090,.670,.797),(1.105,1.137,1.144,1.10,.944),(.90,1,.996,1,.86),"SOW 505"),
    "Mlyn_Classic":Design("Mlýn Classic",3.99,1.66,1.413,2.44,1.43,.284,.168,"maroon",
        (.083,.188,.598,.712),(.796,.849,.855,.825,.759),(.88,.99,.96,1,.87),"SOW 606"),
}
COMPONENTS={"chassis","front_bumper","rear_bumper","hood","tailgate","door_fl","door_fr","door_rl","door_rr",
            "wheel_fl","wheel_fr","wheel_rl","wheel_rr"}
MORPH_PARTS=("front_bumper","rear_bumper","hood","roof","door_fl","door_fr","door_rl","door_rr",
             "fender_fl","fender_fr","fender_rl","fender_rr")


def chain(x,start,end):
    return min(1.,max(0.,(x-start)/(end-start)))


def smooth_profile(t,values):
    t=min(1.,max(0.,t))
    q=t*(len(values)-1)
    i=min(int(q),len(values)-2)
    a,b=values[i:i+2]
    fraction=q-i
    d=(b-values[max(0,i-1)])*.5
    e=(values[min(len(values)-1,i+2)]-a)*.5
    return (2*fraction**3-3*fraction**2+1)*a+(fraction**3-2*fraction**2+fraction)*d+(-2*fraction**3+3*fraction**2)*b+(fraction**3-fraction**2)*e


class Car:
    def __init__(self,id,design,lod):
        self.id,self.d,self.lod=id,design,lod
        self.back=-design.length*.501
        self.front=self.back+design.length
        self.rear_axle=-design.wheelbase*.5
        self.front_axle=design.wheelbase*.5
        self.a,self.b,self.c,self.dash=(self.back+t*design.length for t in design.roof)
        self.rear_door=self.rear_axle+.01
        self.center_door=self.c-(self.c-self.b)*.50
        self.front_door=self.dash+.075
        self.rocker=.213 if id=="Boreal_Cross" else .19
        self.div=(15,7,4)[lod]
        self.cross=(8,5,3)[lod]
        self.g=u.Geometry()
        self.pivots={"chassis":(0,0,0),"front_bumper":(self.front-.11,0,self.belt(self.front)-.30),
                     "rear_bumper":(self.back+.10,0,self.belt(self.back)-.30),
                     "hood":(self.dash,0,self.belt(self.dash)+.02),
                     "tailgate":(self.b,0,self.canopy_height(self.b))}
        for suffix, side in (("l",1),("r",-1)):
            for kind,x in (("f",self.front_door),("r",self.center_door)):
                self.pivots["door_"+kind+suffix]=(x,side*self.width(x)*.94,.72)
            for kind,x in (("f",self.front_axle),("r",self.rear_axle)):
                self.pivots["wheel_"+kind+suffix]=(x,side*self.d.track*.5,self.d.radius)

    def norm(self,x): return (x-self.back)/self.d.length
    def width(self,x): return self.d.width*.5*smooth_profile(self.norm(x),self.d.width_curve)
    def belt(self,x): return smooth_profile(self.norm(x),self.d.belt)
    def arch(self,x):
        r=self.d.radius+.078
        d=min(abs(x-self.rear_axle),abs(x-self.front_axle))/r
        return self.rocker+max(0,2*self.d.radius+.059-self.rocker)*sqrt(max(0,1-d*d))

    def sweep(self,x,v):
        # The skin, bonnet and bumpers share one rounded plan curve at their seams.
        nose=chain(x,self.front-.47,self.front)
        aft=1-chain(x,self.back,self.back+.46)
        amount=.145 if self.id=="Mlyn_Classic" else .195
        return x+amount*abs(v)**3.1*(aft*aft-nose*nose)

    def waist(self,x,side):
        return Vector((self.sweep(x,side),side*self.width(x)*.983,self.belt(x)))

    def side(self,x,q,side,offset=0):
        edge=self.arch(x); belt=self.belt(x)
        fullness=.885+.113*sin(min(1.,q)*pi*.72)
        arch_flare=.024*min(1,(edge-self.rocker)/.30)*(1-q)
        end=max(chain(x,self.front-.50,self.front),1-chain(x,self.back,self.back+.50))
        side_roll=.061*end*(1-q)**2
        return Vector((self.sweep(x,side),side*(self.width(x)*fullness+arch_flare+offset),
                       edge+(belt-edge)*q+side_roll))

    def canopy_height(self,x):
        crown=self.d.height-.034
        if x < self.b:
            t=chain(x,self.a,self.b)
            return self.belt(self.a)+(crown-self.belt(self.a))*t
        if x > self.c:
            t=chain(x,self.c,self.dash)
            return crown+(self.belt(self.dash)-crown)*t
        return crown+.007*sin(pi*chain(x,self.b,self.c))

    def roofedge(self,x):
        height=max(0,self.canopy_height(x)-self.belt(x))
        edge_width=self.width(x)*(.982-.24*min(1,height/(self.d.height-.91)))
        return edge_width,self.canopy_height(x)

    def crowning(self,x,v):
        w,z=self.roofedge(x)
        curve=min(1,max(.08,(z-self.belt(x))/.28))
        bulge=(1-v*v)*.038*sin(pi*chain(x,self.c,self.dash))
        return Vector((self.sweep(x,v)+bulge,w*v,z+(.051 if self.id!="Atlas_Cargo" else .062)*(1-v*v)*curve))

    def canopy_side(self,x,q,s,offset=0):
        w,z=self.roofedge(x)
        base=self.waist(x,s)
        height=z-base.z
        return Vector((self.sweep(x,s),base.y*(1-q)+s*(w*q+offset+.014*sin(pi*q)),base.z+height*q))

    def span(self,a,b,n=None):
        n=n or self.div
        return [a+(b-a)*i/n for i in range(n+1)]

    def side_bands(self):
        for s, suffix in ((1,"l"),(-1,"r")):
            sections=((self.back,self.rear_door,"fender_r"+suffix),(self.rear_door,self.center_door,"door_r"+suffix),
                      (self.center_door,self.front_door,"door_f"+suffix),(self.front_door,self.front,"fender_f"+suffix))
            for a,b,name in sections:
                door=name.startswith("door")
                gap=.0039 if self.lod==0 else .0020
                x_list=self.span(a+gap,b-gap,max(7,int((b-a)*self.div)))
                rings=[[self.side(x,k/self.cross,s) for k in range(self.cross+1)] for x in x_list]
                u.strip(self.g,name,rings,"PaintBlue",reverse=s>0)
                for ends in (rings[0],rings[-1]):
                    inner=[p-Vector((0,s*.035,0)) for p in ends]
                    u.strip(self.g,name,[ends,inner],"Trim",reverse=s>0,smooth=False)
                # Recessed lower sill remains attached to the shell when doors open.
                if door:
                    start=max(a,self.rear_axle+self.d.radius+.075)
                    end=min(b,self.front_axle-self.d.radius-.075)
                    if end>start:
                        y=s*self.d.width*.449
                        self.g.beam("chassis",(start,y,self.rocker+.034),(end,y,self.rocker+.034),.082,.064,"Trim")
                    if self.lod<2:
                        at=b-(b-a)*.74
                        p=self.side(at,.80,s,.013)
                        u.capsule(self.g,name,tuple(p+Vector((0,s*.014,0))),(.155,.032,.030),"Trim",12)
                        self.g.beam(name,tuple(p+Vector((-.058,s*.031,.005))),tuple(p+Vector((.058,s*.031,.005))),.016,.013,"Aluminum")
                    self.g.box(name,(.51*(a+b),s*self.width((a+b)*.5)*.913,.62),
                               (max(.20,b-a-.16),.070,.30),"Leather")
            for axle, role in ((self.front_axle,"f"),(self.rear_axle,"r")):
                r=self.d.radius+.078
                points=[self.side(x,0,s) for x in self.span(axle-r+.002,axle+r-.002,(32,18,11)[self.lod])]
                inner=[p-Vector((0,s*.18,-.008)) for p in points]
                u.strip(self.g,"wheelhouse_"+role+suffix,[points,inner],"Trim",reverse=s<0,smooth=True)
                if self.id in {"Boreal_Cross","Atlas_Cargo"} and self.lod<2:
                    upper=[p+Vector((0,s*.009,.046)) for p in points]
                    u.strip(self.g,"wheelhouse_"+role+suffix,[points,upper],"Trim",reverse=s>0)

    def cabin(self):
        # The A and rear headers define the moving hatch window and fixed windscreen.
        for begin,end,name,mat in ((self.a,self.b,"tailgate_glass","GlassDark"),(self.b,self.c,"roof","PaintBlue"),
                                   (self.c,self.dash,"front_glass","GlassDark")):
            xs=self.span(begin,end,self.div)
            vs=self.span(-1,1,self.cross*2)
            rings=[[self.crowning(x,v) for v in vs] for x in xs]
            u.strip(self.g,name,rings,mat,reverse=False)
            if mat=="GlassDark" and self.lod<2:
                for s in (-1,1):
                    edge=[self.crowning(x,s) for x in xs]
                    offset=[self.crowning(x,s*.95)+Vector((0,0,.001)) for x in xs]
                    u.strip(self.g,name,[edge,offset],"Trim",reverse=s>0,smooth=True)
                for x in (begin,end):
                    direction=1 if x==begin else -1
                    edge=[self.crowning(x,v)+Vector((0,0,.0018)) for v in vs]
                    offset=[self.crowning(x+.026*direction,v)+Vector((0,0,.0018)) for v in vs]
                    u.strip(self.g,name,[edge,offset],"Trim",reverse=direction<0)
        for s,suffix in ((1,"l"),(-1,"r")):
            for a,b,name in ((self.a,self.rear_door,"quarter_"+suffix),
                             (self.rear_door,self.center_door,"door_r"+suffix+"_glass"),
                             (self.center_door,self.dash,"door_f"+suffix+"_glass")):
                glass_start=max(a+.028,self.a+.062)
                glass_end=min(b-.026,self.dash-.058)
                if glass_end<=glass_start: continue
                rings=[[self.canopy_side(x,q,s,.002) for q in (.075,.92)] for x in self.span(glass_start,glass_end)]
                u.strip(self.g,name,rings,"GlassDark",reverse=s>0)
                for rail in (.068,.915):
                    strip1=[[self.canopy_side(x,q,s,.006) for q in (rail,rail+.025)]
                            for x in self.span(glass_start,glass_end)]
                    u.strip(self.g,name,strip1,"Trim",reverse=s>0)
                if self.id=="Atlas_Cargo" and "door_r" in name:
                    rings=[[self.canopy_side(x,q,s,.004) for q in (.10,.90)] for x in self.span(glass_start,glass_end)]
                    u.strip(self.g,name,rings,"PaintBlue",reverse=s>0)
            for x,width in ((self.a+.06,.106),(self.rear_door,.066),(self.center_door,.106),(self.dash-.07,.122)):
                r=[[self.canopy_side(v,q,s,.008) for q in (0,.25,.5,.75,1)]
                   for v in self.span(x-width/2,x+width/2,4)]
                u.strip(self.g,"roof",r,"Trim" if x==self.center_door else "PaintBlue",reverse=s>0)
            for q,m,k in ((.01,"Aluminum" if self.id in {"Morava_Touring","Vela_Executive"} else "Trim","chassis"),(.96,"PaintBlue","roof")):
                pts=[self.canopy_side(x,q,s,.009) for x in self.span(self.a,self.dash,18)]
                inner=[p+Vector((0,-s*.014,.024)) for p in pts]
                u.strip(self.g,k,[pts,inner],m,reverse=s>0)
            if self.lod<2:
                x=self.front_door-.09
                y=s*self.width(x)
                z=self.belt(x)+.094
                self.g.beam("door_f"+suffix,(x,y-.025*s,z-.062),(x+.015,y+.106*s,z),.055,.052,"Trim")
                u.capsule(self.g,"door_f"+suffix,(x+.035,y+.143*s,z),(.234,.185,.092),"PaintBlue",16)
                self.g.box("door_f"+suffix,(x-.064,y+.143*s,z),(.011,.125,.061),"Aluminum")
        if self.lod==0:
            for x,s in ((self.dash-.067,.48),(self.dash-.14,-.27)):
                a=self.crowning(x,s)
                b=self.crowning(x-.112,s-.55)
                a.z+=.013
                b.z+=.013
                self.g.beam("front_wiper",a,b,.018,.017,"Trim")
            if self.id in {"Morava_Touring","Boreal_Cross"}:
                for s in (-1,1):
                    a=self.crowning(self.b+.15,s*.68)+Vector((0,0,.036))
                    b=self.crowning(self.c-.17,s*.68)+Vector((0,0,.036))
                    self.g.beam("roof",a,b,.040,.034,"Aluminum")
                    for v in (a,b):
                        self.g.pipe("roof",v-Vector((0,0,.033)),v,.024,"Trim",10)

    def deck(self):
        for a,b,name in ((self.back,self.a,"tailgate"),(self.dash,self.front,"hood")):
            if b-a>.02:
                def deck_point(x,v):
                    w=self.width(x)*.986
                    raise_top=(.070 if name=="hood" else .029)*sin(pi*chain(x,a,b))+.008
                    return (self.sweep(x,v),w*v,self.belt(x)+raise_top*(1-v*v))
                rings=[[deck_point(x,v) for v in self.span(-1,1,self.cross*2)]
                       for x in self.span(a+.004,b-.004,self.div)]
                u.strip(self.g,name,rings,"PaintBlue")
                if name=="hood" and self.lod==0:
                    for side in (-1,1):
                        for x in (a+.12,b-.24):
                            loc=Vector(deck_point(x,side*.73))
                            self.g.box(name,loc+Vector((0,0,.004)),(.024,.014,.006),"Trim")
        for front,x in ((True,self.front),(False,self.back)):
            label="front_bumper" if front else "rear_bumper"
            s=1 if front else -1
            w=self.width(x)*.987
            top=self.belt(x)
            style=self.id
            def fascia(y,t,extra=0):
                side_lift=.061*abs(y)**2
                rocker=self.rocker+.023+side_lift
                extension=.065*(1-y*y)*sin(pi*t)**.77
                return (self.sweep(x,y)+s*(extension+extra),
                        w*y*(.894+.106*sin(pi*(.17+.66*t))),rocker+(top-rocker)*t)
            rings=[[fascia(y,t) for y in self.span(-1,1,16 if self.lod==0 else 8)] for t in self.span(0,1,9 if self.lod==0 else 4)]
            u.strip(self.g,label,rings,"Trim" if style=="Mlyn_Classic" else "PaintBlue",reverse=front)
            def patch(name, limits, material, lift):
                rings=[[fascia(y,t,lift) for y,t in row] for row in limits]
                u.strip(self.g,name,rings,material,reverse=front,smooth=True)

            def stripe(name, samples, mat, diameter):
                for a,b in zip(samples,samples[1:]):
                    self.g.pipe(name,a,b,diameter*.5,mat,7 if self.lod==0 else 5)

            for wall in (-1,1):
                target="lamp_f" if front else "lamp_r"
                def lamp_height(v):
                    q=chain(v,.28,.96)
                    bias=.018 if style in {"Mlyn_Classic","Atlas_Cargo"} else 0
                    return .726+.044*q-bias,.856+.036*q-.027*q**3+bias

                for low,high,depth,finish in ((.27,.962,.005,"Trim"),(.309,.923,.011,"Headlight" if front else "Taillight")):
                    rows=[]
                    for v in self.span(low,high,10 if self.lod<2 else 4):
                        bottom,top=lamp_height(v)
                        inset=.013 if finish!="Trim" else 0
                        rows.append([(wall*v,t) for t in (bottom+inset,top-inset)])
                    patch(target,list(reversed(rows)) if wall==1 else rows,finish,depth)
                if self.lod<2:
                    optics=[]
                    for v in self.span(.325,.925,12):
                        bottom,top=lamp_height(v)
                        optics.append(fascia(wall*v,top-.026,.020))
                    stripe(target,optics,"Headlight" if front else "Taillight",.014)
                indicator=[[(wall*v,t) for t in (.762,.793)] for v in self.span(.803,.922,4)]
                patch(target,list(reversed(indicator)) if wall==1 else indicator,"Amber",.017)
                self.g.box(label,fascia(wall*.872,.34,.014),(.027,.109,.024),"Headlight" if front else "Taillight")

            if front:
                high=.53 if style in {"Jiskra_City","Vela_Executive"} else .61
                edges=[(-.57,.240),(-.70,.325),(-.68,high),(-.55,high+.075)]
                grille=[[(v,t) for v in self.span(w,-w,22)] for w,t in edges]
                patch(label,grille,"Trim",.013)
                if self.lod<2:
                    for j in self.span(.293,high,5):
                        stripe(label,[fascia(v,j,.026) for v in self.span(-.62,.62,14)],
                               "Aluminum" if j>.52 else "ChassisDark",.012)
            else:
                rear=[[(v,t) for v in self.span(-.74,.74,12)] for t in (.235,.31)]
                patch(label,rear,"Trim",.011)
            plate=Vector(fascia(0,.51 if front else .59,.064))
            if self.lod<2:
                u.capsule(self.g,label,tuple(plate),(.033,.476,.112),"Plate",20)
                self.g.box(label,plate+Vector((s*.018,-s*.200,0)),(.008,.045,.089),"PlateBlue")
                u.label(self.g,label,self.d.label,plate+Vector((s*.020,s*.018,0)),(s,0,0),.336,"Letters")
                brand=Vector(fascia(0,.91,.047))
                if front:
                    self.g.pipe(label,brand,brand+Vector((.013,0,0)),.055,"Trim",18)
                    for p in (-1,1):
                        self.g.beam(label,brand+Vector((.016,p*.026,-.016)),
                                    brand+Vector((.016,p*.011,.016)),.008,.007,"Aluminum")
                else:
                    u.label(self.g,label,self.d.title.upper(),brand+Vector((-.012,0,0)),(-1,0,0),.37,"Aluminum")

    def chassis_and_interior(self):
        g=self.g
        floor=.35 if self.id!="Boreal_Cross" else .43
        xs=self.span(self.back+.25,self.front-.29,29)
        for z,role,finish in ((floor-.15,"chassis","ChassisDark"),(floor+.014,"interior","Fabric")):
            rings=[]
            for x in xs:
                arc=min(abs(x-self.rear_axle),abs(x-self.front_axle))<self.d.radius+.135
                width=self.width(x)*(.72 if arc else .78)
                rings.append([(self.sweep(x,v),width*v,z) for v in (-1,-.66,0,.66,1)])
            u.strip(g,role,rings,finish)
            for s in (-1,1):
                edge=[r[0 if s<0 else -1] for r in rings]
                bottom=[Vector(p)-Vector((0,0,.155 if role=="chassis" else .19)) for p in edge]
                u.strip(g,role,[edge,bottom],finish,reverse=s>0)
        g.box("interior",(self.front_door+.095,0,floor+.19),(.115,self.d.width*.807,.38),"Trim")
        g.box("chassis",(self.front_axle+.105,0,self.belt(self.front_axle)-.21),(.49,.69,.19),"ChassisDark")
        if self.lod==2:
            return
        dash_x=self.dash-.145
        for j in (-1,1):
            u.capsule(g,"interior",(dash_x,j*.294,self.belt(self.dash)-.083),(.450,self.d.width*.445,.188),"Leather",18)
        g.box("interior",(dash_x-.22,0,self.belt(self.dash)-.148),(.077,.34,.236),"Trim")
        g.box("interior",(dash_x-.268,0,self.belt(self.dash)-.079),(.015,.294,.122),"Display")
        if self.lod==0:
            u.label(g,"interior","18:24", (dash_x-.279,0,self.belt(self.dash)-.081),(-1,0,0),.114,"Readout")
            for x in (.06,-.21):
                u.capsule(g,"interior",(x,0,floor+.2),(.39,.21,.21),"Leather",14)
            g.pipe("interior",(.18,0,floor+.24),(.22,0,floor+.39),.023,"Aluminum",10)
            u.capsule(g,"interior",(.22,0,floor+.40),(.076,.070,.075),"Leather",12)
        for x,rear in ((self.center_door+.34,False),(self.rear_door+.39,True)):
            if rear and self.id=="Atlas_Cargo": continue
            for y in (-self.d.width*.235,self.d.width*.235):
                u.capsule(g,"interior",(x+.05,y,floor+.23),(.48,.445,.152),"Fabric",18 if self.lod==0 else 10)
                u.capsule(g,"interior",(x-.163,y,floor+.45),(.139,.437,.470),"FabricTrim",20 if self.lod==0 else 10)
                u.capsule(g,"interior",(x-.224,y,floor+.709),(.138,.288,.170),"Fabric",14)
                if self.lod==0:
                    g.beam("interior",(x-.22,y-.10,floor+.53),(x-.22,y-.10,floor+.67),.010,.014,"Aluminum")
                    g.beam("interior",(x-.22,y+.10,floor+.53),(x-.22,y+.10,floor+.67),.010,.014,"Aluminum")
        if self.lod==0:
            self.wheel_steering(dash_x-.266,.38,self.belt(self.dash)-.031)
            for y in (.22,.314,.410):
                g.box("interior",(dash_x+.03,y,floor+.105),(.115,.055,.025),"BrakeDisc")
            for y in (-.35,.35):
                g.box("interior",(self.rear_door-.20,y,floor+.100),(.35,.17,.155),"Leather")
            g.box("interior",(self.rear_door-.23,0,floor+.042),(.48,1.04,.12),"Fabric")

    def wheel_steering(self,x,y,z):
        n=27
        ring=[Vector((x+.05*sin(tau*i/n),y+.164*cos(tau*i/n),z+.168*sin(tau*i/n))) for i in range(n)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            self.g.pipe("interior",a,b,.019,"Leather",7)
        for v in (ring[2],ring[13],ring[20]):
            self.g.beam("interior",(x,y,z),v,.028,.029,"Aluminum")
        u.capsule(self.g,"interior",(x-.014,y,z),(.062,.127,.11),"Leather",12)

    def wheels(self):
        g=self.g
        radial=(44,24,14)[self.lod]
        r=self.d.radius
        half=self.d.tire*.5
        rim=r*.686 if self.id not in {"Atlas_Cargo","Mlyn_Classic"} else r*.642
        for n in sorted(self.pivots):
            if not n.startswith("wheel"): continue
            x,y,z=self.pivots[n]
            s=1 if y>0 else -1
            profile=[(-half*.72,r*.70),(-half*.99,r*.82),(-half,r*.90),(-half*.86,r*.961),
                     (-half*.62,r*.994),(0,r),(half*.62,r*.994),(half*.86,r*.961),(half,r*.90),
                     (half*.99,r*.82),(half*.72,r*.70)]
            rings=[[(x+rad*cos(tau*j/radial),y+offset,z+rad*sin(tau*j/radial)) for j in range(radial+1)]
                   for offset,rad in profile]
            u.strip(g,n,rings,"Tire",reverse=True)
            out_y=y+s*half*.91
            def disk(m,rad,a,b,vertices=24):
                g.pipe(n,(x,a,z),(x,b,z),rad,m,vertices)
            disk("BrakeDisc",rim*.84,y+s*(half-.080),y+s*(half-.056),radial)
            disk("ChassisDark",rim*.97,y+s*(half-.028),out_y-s*.006,radial)
            shell=[(out_y-.034*s,rim*.992),(out_y-.004*s,rim*1.038),(out_y+.006*s,rim*1.015),(out_y+.009*s,rim*.937)]
            rings=[[(x+rr*cos(tau*j/radial),yy,z+rr*sin(tau*j/radial)) for j in range(radial+1)] for yy,rr in shell]
            u.strip(g,n,rings,"Aluminum",reverse=s>0)
            disk("Aluminum",rim*.31,out_y-s*.029,out_y+s*.017,18)
            spokes=5 if self.id in {"Jiskra_City","Mlyn_Classic"} else 6
            for i in range(spokes):
                ang=tau*i/spokes+.05
                root=(x+rim*.27*cos(ang),out_y,z+rim*.27*sin(ang))
                end=(x+rim*.96*cos(ang+.13),out_y-s*.009,z+rim*.96*sin(ang+.13))
                g.beam(n,root,end,.038 if self.lod!=2 else .054,.026,"Aluminum")
                if self.lod==0:
                    another=(x+rim*.94*cos(ang-.16),out_y-s*.016,z+rim*.94*sin(ang-.16))
                    g.beam(n,root,another,.024,.021,"Aluminum")
                    a,b=x+rim*.205*cos(ang),z+rim*.205*sin(ang)
                    g.pipe(n,(a,out_y+s*.016,b),(a,out_y+s*.030,b),.013,"BrakeDisc",9)
            disk("Trim",rim*.103,out_y+s*.017,out_y+s*.032,16)
            if self.lod==0:
                for k in range(34):
                    a=k*tau/34
                    p=(x+(r-.004)*cos(a),y-half*.68,z+(r-.004)*sin(a))
                    q=(x+(r-.003)*cos(a+.035),y+half*.68,z+(r-.003)*sin(a+.035))
                    g.beam(n,p,q,.008,.006,"ChassisDark")

    def make(self):
        self.side_bands()
        self.cabin()
        self.deck()
        self.chassis_and_interior()
        self.wheels()
        return self.g.build()


def bone_for(obj):
    name=obj.name.split(".")[0]
    if name in COMPONENTS: return name
    if name.startswith("door_") and name.endswith("_glass"): return name[:-6]
    if name.startswith("tailgate_"): return "tailgate"
    return "chassis"


def configure_rig(parts,car,collection,damage_peaks):
    d=bpy.data.armatures.new("VehicleSkeleton")
    rig=bpy.data.objects.new("VehicleSkeleton",d)
    collection.objects.link(rig)
    rig.show_in_front=False
    u.original.select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    for name,p in car.pivots.items():
        bone=d.edit_bones.new(name)
        bone.head=p
        bone.tail=Vector(p)+Vector((0,0,.23 if name=="chassis" else .15))
        if name!="chassis": bone.parent=d.edit_bones["chassis"]
    bpy.ops.object.mode_set(mode="OBJECT")
    for part in parts:
        name=bone_for(part)
        pivot=Vector(car.pivots[name])
        for v in part.data.vertices: v.co-=pivot
        part.location=pivot
        part.parent=rig
        # Apply the rigid skin weights on each mechanically separate panel.
        group=part.vertex_groups.new(name=name)
        group.add(list(range(len(part.data.vertices))),1.,"REPLACE")
        mod=part.modifiers.new("Rigid vehicle rig","ARMATURE")
        mod.object=rig
        part["part_bone"]=name
        name=part.name.partition(".")[0]
        if name in MORPH_PARTS:
            apply_damage(part,name,car,damage_peaks)
    return rig


def apply_damage(obj,name,car,damage_peaks):
    obj.shape_key_add(name="Basis")
    dent=obj.shape_key_add(name="dmg_"+name)
    p=Vector(obj.location)
    base=obj.data.shape_keys.key_blocks[0]
    for v,new in zip(base.data,dent.data):
        x,y,z=v.co+p
        drift=max(0.15,.85+.15*cos(y*16+x*9))
        if "bumper" in name:
            sign=1 if name=="front_bumper" else -1
            amount=exp(-((y-.24)/.64)**2)*drift
            delta=Vector((-sign*.148*amount, .026*amount, .037*amount))
        elif name=="hood":
            amount=exp(-((x-(car.front-.40))/.47)**2-(y/.68)**2)*drift
            delta=Vector((-.021*amount,0,.123*amount))
        elif name=="roof":
            amount=exp(-((x+.22)/.53)**2-(y/.64)**2)*drift
            delta=Vector((0,.028*amount,-.104*amount))
        else:
            sign=1 if name.endswith("l") else -1
            xc=(car.rear_axle-.12 if "_r" in name else car.front_axle+.12) if name.startswith("fender") else (
                (car.center_door+car.front_door)*.5 if "_f" in name else (car.rear_door+car.center_door)*.5)
            amount=exp(-((x-xc)/.40)**2-((z-.58)/.40)**2)*drift
            delta=Vector((.012*amount,-sign*(.09 if name.startswith("door") else .073)*amount,.015*amount))
        new.co=v.co+delta
    peak=max((target.co-v.co).length for v,target in zip(base.data,dent.data))
    if car.lod==0:
        damage_peaks[name]=peak
    else:
        # A coarser grid may omit the deepest vertex. Match the reference peak
        # while limiting the gain on large, sparsely tessellated surfaces.
        gain=min(1.45,damage_peaks[name]/peak)
        for v,target in zip(base.data,dent.data):
            target.co=v.co+(target.co-v.co)*gain


def move(parts,collection):
    for obj in parts:
        for folder in list(obj.users_collection): folder.objects.unlink(obj)
        collection.objects.link(obj)


def tri(objects):
    total=0
    for o in objects:
        o.data.calc_loop_triangles()
        total+=len(o.data.loop_triangles)
    return total


def bounds(objects):
    bpy.context.view_layer.update()
    shape=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
    return [[round(f(p[i] for p in shape),5) for i in range(3)] for f in (min,max)]


def static_export(path,objects):
    sources=[]
    for o in objects:
        copy=bpy.data.objects.new(o.name+"_Static",o.data.copy())
        bpy.context.scene.collection.objects.link(copy)
        if copy.data.shape_keys is not None:
            copy.shape_key_clear()
        copy.matrix_world=o.matrix_world.copy()
        sources.append(copy)
    u.original.select(sources)
    bpy.ops.object.join()
    obj=bpy.context.object
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    obj.name=path.stem
    u.export(path,[obj])
    bpy.data.objects.remove(obj,do_unlink=True)


def collision(car,out):
    d=car.d
    g=u.Geometry()
    g.box("UCX_Chassis_00",(0,0,.52),(d.length*.89,d.width*.904,.60),"ChassisDark")
    g.box("UCX_Chassis_01",((car.b+car.c)*.5,0,(car.belt(0)+d.height)*.5),
          (car.c-car.b+.18,d.width*.713,d.height-car.belt(0)),"ChassisDark")
    objects=g.build()
    u.export(out/"Collision_Guide.fbx",objects)
    return objects


def build(id,settings,do_render):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=u.start(settings.paint)
    out=u.OUT/"Vehicles"/id
    out.mkdir(parents=True,exist_ok=True)
    modes=[]
    damage_peaks={}
    high=None
    for lod in range(3):
        part_collection=bpy.data.collections.new(f"LOD{lod}")
        sc.collection.children.link(part_collection)
        model=Car(id,settings,lod)
        parts=model.make()
        move(parts,part_collection)
        rig=configure_rig(parts,model,part_collection,damage_peaks)
        path=out/f"SK_{id}_LOD{lod}.fbx"
        dims=bounds(parts)
        u.export(path,[rig,*parts],skeletal=True,morphs=True)
        modes.append(dict(lod=lod,fbx=path.name,triangles=tri(parts),mesh_objects=len(parts),bounds_m=dims,
                          morph_targets=["dmg_"+x for x in MORPH_PARTS]))
        if lod==0:
            high=(model,parts,rig)
            collision_parts=collision(model,out)
            temp=bpy.data.collections.new("Collision · reference")
            sc.collection.children.link(temp)
            move(collision_parts,temp)
            temp.hide_render=True
            temp.hide_viewport=True
        if lod==2:
            static_export(out/f"SM_{id}_Traffic.fbx",parts)
        part_collection.hide_render=lod!=0
        part_collection.hide_viewport=lod!=0
    model,parts,rig=high
    assert modes[0]["triangles"]>modes[1]["triangles"]>modes[2]["triangles"],modes
    u.stage(settings.length)
    u.original.select([rig])
    u.save(out/f"{id}.blend")
    record=dict(name=settings.title,metres=dict(length=settings.length,width_body=settings.width,height=settings.height,
                    wheelbase=settings.wheelbase,track=settings.track,tire_radius=settings.radius,tire_width=settings.tire),
                origin="ground plane, wheelbase midpoint",orientation="Blender +X forward,+Y left,+Z up. UE +X forward,+Y right,+Z up",
                bones={n:{"blender_m":p,"ue_cm":[round(p[0]*100,2),round(-p[1]*100,2),round(p[2]*100,2)]}
                   for n,p in model.pivots.items()},
                independently_editable=[o.name for o in parts],default_paint=settings.paint,paint_srgb=u.TINTS,
                paint_slot="PaintBlue",damage_source_commit="9762a549c536f128c72c803f1f8e0532b69e747e",
                morph_targets=["dmg_"+x for x in MORPH_PARTS],damage_slots=["GlassDark","Headlight","Taillight","Amber","PaintBlue"],
                collision_guide="Collision_Guide.fbx",traffic_static=f"SM_{id}_Traffic.fbx",lods=modes,
                player_driver_eye_blender_m=[round(model.center_door+.40,3),.375,round(settings.height-.23,3)],
                ue_status="not tested")
    (out/"asset.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("BUILT",id,[a["triangles"] for a in modes],flush=True)
    if do_render:
        previews=u.OUT/"Previews"
        previews.mkdir(exist_ok=True)
        for view in ("Front","Rear"):
            u.render(view,previews/f"{id}_{view}.jpg")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cars",nargs="+",choices=FLEET,default=list(FLEET))
    parser.add_argument("--render",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for id in args.cars: build(id,FLEET[id],args.render)


if __name__=="__main__":
    main()
