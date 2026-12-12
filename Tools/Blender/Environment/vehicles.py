"""Static rail demonstrator and separate render-only cockpit for the existing car."""
from math import cos, pi, sin, tau

import numpy as np
from mathutils import Vector

from common import Geometry

DRIVER_EYE_B_M=(.055,.365,1.204)
CABIN_PIVOTS={
    "SteeringWheel":(.535,.365,.997),"DoorPanel_FL":(.74,.805,.63),"DoorPanel_FR":(.74,-.805,.63),
    "DoorPanel_RL":(-.12,.808,.65),"DoorPanel_RR":(-.12,-.808,.65),
}
TRAIN_PIVOTS={
    "Headcar":(0,0,0),"Bogie_A":(8.15,0,.53),"Bogie_B":(-8.15,0,.53),
    "Door_L1":(6.54,1.36,1.23),"Door_R1":(6.54,-1.36,1.23),
    "Door_L2":(-5.4,1.36,1.23),"Door_R2":(-5.4,-1.36,1.23),
    "Wheelset_A1":(9.42,0,.46),"Wheelset_A2":(6.88,0,.46),
    "Wheelset_B1":(-6.88,0,.46),"Wheelset_B2":(-9.42,0,.46),
}


def ellipse_ring(x, y, z, ax, ay, vertical=False, count=20):
    if vertical:
        return [(x+ax*cos(tau*i/count),y,z+ay*sin(tau*i/count)) for i in range(count)]
    return [(x+ax*cos(tau*i/count),y+ay*sin(tau*i/count),z) for i in range(count)]


def seat(g, x,y,rear=False):
    depth=.41 if rear else .46
    c=z=.51
    for m in (-1,1):
        g.beam("Seat rails",(x-.23,y+m*.132,.340),(x+.24,y+m*.132,.347),.035,.035,"Galvanized")
    stages=[(.06,.172,.158),(.102,.200,.171),(.144,.224,.182),(.171,.216,.175)]
    layers=[ellipse_ring(x,y,c+h,a+depth-.41,b,count=22) for h,a,b in stages]
    for a,b in zip(layers,layers[1:]):
        g.prism("Foam seat cushion",a,b,"Upholstery",smooth=True)
    for s in (-1,1):
        g.pipe("Seat cushion welt seam",(x+.113,y+s*.183,c+.148),(x-.159,y+s*.186,c+.151),.007,"CabinStitch",7)
    chair=[]
    for h,wr,d in ((.64,.177,.087),(.72,.193,.085),(.87,.194,.060),(.98,.177,.056),(1.04,.158,.044)):
        anchor=x-.185-(h-.61)*.30
        chair.append(ellipse_ring(anchor,y,h,d,wr,count=18))
    for a,b in zip(chair,chair[1:]):
        g.prism("Contoured seat backrest",a,b,"Upholstery",smooth=True)
    for s in (-1,1):
        g.pipe("Headrest rails",(x-.323,y+s*.066,1.010),(x-.352,y+s*.066,1.124),.009,"Alloy",8)
        g.pipe("Seat adjustment",(x-.061,y+s*.177,.55),(x+.092,y+s*.177,.55),.016,"CabinPolymer",8)
    g.box("Padded head restraint",(x-.354,y,1.127),(.092,.235,.123),"Upholstery")
    g.box("Seatbelt buckle",(x-.108,y-(.228 if y>0 else -.228),.668),(.055,.032,.066),"RailBlack")
    g.box("Red belt release button",(x-.099,y-(.228 if y>0 else -.228),.705),(.039,.032,.015),"SokolRed")


def dial(g,name,center,r,high):
    center=Vector(center)
    g.pipe("Gauge bezel",center,center-Vector((.039,0,0)),r,"RollIron",24)
    g.pipe("Gauge face",center-Vector((.039,0,0)),center-Vector((.046,0,0)),r*.88,
           "Black",24)
    for i in range(15):
        a=(-.82+i*(.118))*pi
        for j in (0,1):
            d=r*(.73 if j else .81)
            loc=center+Vector((-.047-j*.002,cos(a)*d,sin(a)*d))
            g.pipe("Gauge scale tick",loc,loc+Vector((-.002,cos(a)*r*.13,sin(a)*r*.13)),
                   .003 if i%2 else .0043,"Linen",7)
    a=-.64*pi if high else -.48*pi
    g.beam("Gauge needle",center-Vector((.053,0,0)),center+Vector((-.054,cos(a)*r*.68,sin(a)*r*.68)),
           .008,.012,"SokolRed")


def cabin_shell():
    g=Geometry()
    # Rendering kit is fitted within the parent estate's outer size.
    g.box("Molded footwell and carpet",(-.47,0,.408),(2.93,1.425,.105),"Upholstery")
    g.box("Luggage carpet",(-1.72,0,.592),(.69,1.31,.10),"Upholstery")
    g.box("Folded storage side",(-1.67,.642,.722),(.63,.124,.24),"CabinPolymer")
    g.box("Folded storage side",(-1.67,-.642,.722),(.63,.124,.24),"CabinPolymer")
    for x in (-.04,-.914):
        for y in (-.356,.356):
            seat(g,x,y,x<-.5)
    # Molded skin follows the lower windshield line and wraps the binnacle.
    for i in range(28):
        y=(i-14)*.052
        z=.910+.051*cos(y*pi*.69)+.073*max(0.,1-abs(y-.365)/.23)
        f=.676+.114*(y*y)
        g.box("Soft-touch dash segments",(f,y,z),(.47,.055,.135),"CabinPolymer")
        g.box("Dashboard upper trim",(f-.027,y,z+.077),(.408,.058,.021),"CabinPolymer")
    for s in (-1,1):
        g.box("Aligned vent casing",(.490,s*.61,.945),(.055,.19,.075),"RollIron")
        for j in range(4):
            g.box("Vent vane",(.456,s*.61,.923+j*.015),(.023,.163,.007),"CabinPolymer")
        g.box("Center vent casing",(.481,s*.102,.945),(.054,.14,.077),"RollIron")
        for j in range(4):
            g.box("Center vent vane",(.449,s*.102,.922+j*.015),(.029,.125,.006),"CabinPolymer")
    g.box("Center roof console",(0.01,0,1.406),(.285,.339,.036),"Linen")
    g.box("Instrument pod",(.532,.364,1.057),(.122,.38,.213),"CabinPolymer")
    dial(g,"Speed",(.453,.273,1.065),.087,True)
    dial(g,"Engine",(.453,.454,1.065),.070,False)
    g.box("Indicator display",(.448,.365,1.007),(.018,.075,.025),"IndicatorBlue")
    g.box("Center display body",(.446,0,.815),(.085,.362,.224),"CabinPolymer")
    g.box("Screen glass",(.399,0,.826),(.013,.294,.141),"GlassDark")
    for z in (.721,.689,.658):
        g.box("Trim panel",(.397,0,z),(.028,.343,.023),"RollIron")
        for j in range(7):
            g.box("Climate buttons",(.375,(j-3)*.039,z),(.018,.023,.013),"CabinPolymer")
    g.box("Center tunnel",(.059,0,.570),(.98,.239,.242),"CabinPolymer")
    g.box("Armrest",(-.335,0,.746),(.338,.229,.092),"Upholstery")
    g.box("Gaiter trim",(.218,0,.697),(.131,.14,.029),"Alloy")
    g.pipe("Manual shifter",(.212,0,.704),(.241,0,.884),.026,"RollIron",14)
    g.pipe("Shift knob",(.242,0,.869),(.243,0,.923),.045,"CabinPolymer",16,.034)
    for i in range(3):
        y=.257+i*.089
        g.beam("Pedal arms",(.778,y,.537),(.704,y,.438),.015,.026,"RollIron")
        g.box("Pedal pad",(.681,y,.435),(.028,.062,.083),"Rubber")
        for j in range(3):
            g.box("Pedal grip lines",(.663,y,.406+j*.022),(.006,.053,.006),"Alloy")
    g.beam("Mirror stalk",(.43,0,1.354),(.34,0,1.314),.032,.04,"CabinPolymer")
    g.box("Rearview mirror body",(.304,0,1.304),(.040,.276,.079),"CabinPolymer")
    g.box("Rearview reflecting glass",(.278,0,1.305),(.020,.253,.061),"Alloy")
    for i in (-1,1):
        for j in (0,1):
            x=-.35-j*.86;y=i*.742
            g.beam("Visible seatbelt", (x,y,1.29),(x+.20,y,.59),.040,.010,"Upholstery")
    return g


def cabin_component(name):
    g=Geometry()
    if name=="SteeringWheel":
        for i in range(40):
            a,b=i*tau/40,(i+1)*tau/40
            p=(-.03,.168*cos(a),.170*sin(a));q=(-.03,.168*cos(b),.170*sin(b))
            g.pipe("Leather wheel rim",p,q,.023,"Upholstery",8)
            if i%4==0:
                g.pipe("Wheel seam stitches",(-.054,p[1],p[2]),(-.055,q[1],q[2]),.003,"CabinStitch",5)
        for a,b in (((0,-.013,.003),(0,-.148,-.035)),((0,.013,.003),(0,.148,-.035)),
                    ((0,0,-.024),(0,0,-.148))):
            g.beam("Metallic steering spoke",a,b,.092,.026,"Alloy")
        g.box("Horn and airbag cover",(-.038,0,0),(.074,.131,.105),"CabinPolymer")
    else:
        left=name.endswith("L")
        y=-1 if left else 1
        g.box("Fabric door card",(-.348,y*.027,.112),(.694,.060,.335),"Upholstery")
        g.box("Armrest and switch pod",(-.391,y*.09,.109),(.525,.147,.079),"CabinPolymer")
        g.box("Bright release handle",(-.316,y*.084,.213),(.088,.04,.038),"Alloy")
        g.box("Map pocket",(-.389,y*.068,-.041),(.533,.12,.143),"CabinPolymer")
        if "F" in name:
            for i in range(4):
                g.box("Window switches",(-.264-i*.053,y*.105,.159),(.037,.045,.02),"CabinPolymer")
        g.pipe("Oval speaker ring",(-.604,y*.069,-.051),(-.604,y*.105,-.051),.085,"RailBlack",22)
    return g


def train_shell():
    g=Geometry()
    # Original body layout and proportions, drawn for a fictional EU regional EMU.
    sections=[(-12.2,1.45,3.54),(-11.35,1.455,3.62),(-9.8,1.448,3.70),
              (-7.,1.455,3.74),(-3.1,1.445,3.76),(2.7,1.446,3.76),(8.2,1.44,3.74),
              (9.5,1.39,3.70),(10.85,1.32,3.50),(11.77,1.21,3.16),(12.47,1.03,2.50)]
    for s in (-1,1):
        roof=[]
        for x,y,z in sections:
            pts=[(x,0,z+.20),(x,s*y*.64,z+.16),(x,s*y*.95,z+.055),(x,s*y,z-.055)]
            roof.append(pts if s<0 else pts[::-1])
        for a,b in zip(roof,roof[1:]):
            for i in range(len(a)-1):
                g.face("Rounded roof surfaces",[a[i],a[i+1],b[i+1],b[i]],"RailWhite",smooth=True)
        for (x,y,z),(x2,y2,z2) in zip(sections,sections[1:]):
            if x>=8.19:
                points=[(x,s*y,1.12),(x2,s*y2,1.08),(x2,s*y2,z2-.055),(x,s*y,z-.055)]
                g.face("Formed driver cab side",points if s<0 else points[::-1],"RailBlue",smooth=True)
                continue
            g.box("Lower bodyside moulding",((x+x2)/2,s*(y-.055),1.35),(x2-x,.105,.52),"RailBlue")
            g.box("Upper bodyside header",((x+x2)/2,s*(y-.049),3.42),(x2-x,.116,.42),"RailWhite")
        doors=[(6.54,1.46),(-5.40,1.46)]
        for col in np.arange(-11.3,8.35,1.18):
            if any(abs(col-x)<1.17 for x,_ in doors):
                continue
            g.box("Passenger glass",(col,s*1.455,2.494),(1.013,.018,1.043),"GlassDark")
            g.box("Window vertical seals",(col-.522,s*1.451,2.485),(.031,.030,1.15),"RailBlack")
            g.box("Window pillar",(col-.571,s*1.422,2.492),(.079,.10,1.160),"RailWhite")
        g.box("Continuous belt",(-1.70,s*1.448,1.943),(19.9,.057,.085),"RailBlue")
    # Rounded safety nose lamination with lamp housings and large windscreen.
    outside=[(-1.10,1.10),(-1.19,1.51),(-1.07,2.07),(-.83,2.79),(-.55,3.107),
             (.55,3.107),(.83,2.79),(1.07,2.07),(1.19,1.51),(1.10,1.10)]
    low=[(12.13-abs(y)*.078,y,z) for y,z in outside]
    cap=[(12.446-(z-.95)*.16-abs(y)*.19,y,z) for y,z in outside]
    g.prism("Glassy lamination and energy nose",low,cap,"RailBlue")
    for s in (-1,1):
        corners=[(12.24,s*.89,2.02),(12.27,s*.05,2.02),(12.045,s*.06,3.00),
                 (12.022,s*.67,2.91)]
        g.panel("Cab windscreen tinted panes",corners,.027,"GlassDark")
        g.pipe("Cab lamp housing",(12.29,s*.782,1.56),(12.46,s*.782,1.56),.124,"GlassDark",22)
        g.pipe("Cab headlamp",(12.44,s*.782,1.56),(12.48,s*.782,1.56),.080,"Headlight",22)
        g.box("Red marker light",(12.449,s*.942,1.71),(.058,.093,.092),"Taillight")
    g.box("Coupler guard",(12.29,0,1.086),(.56,.71,.285),"RailBlack")
    g.pipe("Unbranded mechanical coupler",(12.39,0,1.095),(12.91,0,1.095),.092,"RollIron",16)
    g.box("Opposite vestibule end",(-12.224,0,2.135),(.096,2.75,2.273),"RailWhite")
    g.box("Vestibule corridor diaphragm",(-12.31,0,2.137),(.121,.92,1.65),"RailBlack")
    g.box("Main underframe",(-.32,0,1.068),(22.55,2.42,.253),"RailBlack")
    for x in (-4.2,-2.5,0,3.2):
        g.box("Underfloor converter cabinets",(x,0,.937),(1.29,1.83,.41),"RailGreenGrey")
        g.box("Roof HVAC panelling",(x,0,3.887),(1.17,1.39,.222),"WornConcrete")
        for j in range(13):
            g.box("Ventilation louvers",(x,(j-6)*.071,4.007),(1.08,.035,.02),"RailBlack")
    for y in (-.48,.48):
        for point_a,point_b in [((1.05,y,4.06),(1.88,y,4.43)),((1.88,y,4.43),(2.57,y,4.09)),
                                ((2.57,y,4.09),(3.16,y,4.66))]:
            g.beam("Folded pantograph arm",point_a,point_b,.059,.069,"RollIron")
    g.beam("Pantograph collector",(3.17,-.848,4.654),(3.17,.848,4.654),.055,.074,"RailBlack")
    return g


def rail_component(name):
    g=Geometry()
    if name.startswith("Bogie"):
        for y in (-.871,.871):
            g.box("Bogie side frame",(0,y,0),(2.71,.204,.278),"RailBlack")
            for x in (-.812,.812):
                g.pipe("Primary spring chamber",(x,y,.094),(x,y,.315),.124,"RollIron",17)
                for k in range(5):
                    z=.117+k*.039
                    g.pipe("Steel spring segment",(x,y,z),(x,y,z+.019),.131,"SteelRust",17)
        g.box("Bogie transverse bearer",(0,0,.081),(1.15,1.98,.24),"RailBlack")
    elif name.startswith("Wheelset"):
        g.pipe("Axle",(0,-.961,0),(0,.961,0),.083,"RailBlack",18)
        for s in (-1,1):
            g.pipe("Forged wheel",(0,s*.718,0),(0,s*.840,0),.437,"SteelRunning",44)
            g.pipe("Flange inner lip",(0,s*.690,0),(0,s*.728,0),.459,"RollIron",44)
            g.pipe("Wheel dish hub",(0,s*.84,0),(0,s*.89,0),.139,"RailBlack",32)
    else:
        side=1 if "_L" in name else -1
        for x in (-.344,.344):
            g.box("Pocket sliding panel",(x,0,1.176),(.671,.064,2.293),"RailBlue")
            g.box("Door flush window",(x,side*.039,1.622),(.475,.018,1.183),"GlassDark")
        g.box("Central seam",(0,side*.040,1.18),(.018,.009,2.29),"Black")
        g.box("Contrast lock strip",(0,side*.045,.241),(1.22,.014,.12),"Linen")
        g.pipe("Passenger request button",(.39,side*.045,1.160),(.39,side*.064,1.160),.030,"TactileYellow",12)
    return g
