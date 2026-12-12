"""Model roadway details, street furniture and Strančice station infrastructure."""
from math import cos, pi, sin, tau

from mathutils import Vector

from common import Geometry, as_local, draped, ribbon, section_sample

ROAD_KIT={
    "Road_Manhole":"flush insert, round utility cast iron",
    "Road_StormGrate":"flush rectangular drainage",
    "Kerb_Granite":"single straight road edge; pavement/kerb pair",
    "Kerb_Dropped":"descending driveway edge; attach high side at -X",
    "Paver_Interlock":"common paving, hex-offset pattern",
    "Cracked_Asphalt_Module":"small irregular repaired visual insert",
    "GrassRoad_Margin":"single grass-soil transition",
}
CIVIC_KIT={
    "BusStop_Sokol_Type":"glazed shelter, directional sign and bench",
    "Rail_Seat_ThreeBay":"galvanized three-seat bench",
    "Rail_Clock_Dual":"clock and generic platform information board",
    "Civic_Light_Twin":"two-head aluminium platform luminaire",
    "Civic_MeshFence":"plinth, steel posts and welded wire",
    "Civic_Bollard_Green":"short cylindrical reflective bollard",
    "Civic_Utility_Cabinet":"painted utility cabinet with louvers",
    "Civic_Waste_Container":"wheelie container with hinged lid",
    "Platform_PicketRail":"painted horizontal + vertical public railing",
    "Road_Zebra_Sign":"original crossing sign representation",
    "Civic_Retaining_Panel":"panel of natural-stone retaining wall",
    "Civic_TimberPlanter":"outside square timber planter and fill",
}


def source_road(plan):
    g=Geometry();origin=plan["road_origin_m"]
    for k,tris in plan["surfaces"].items():
        draped(g,k,tris,k,origin)
    return g


def manhole(g):
    g.pipe("Cast rim",(0,0,-.045),(0,0,.001),.351,"RollIron",32)
    g.pipe("Recessed seating",(0,0,.001),(0,0,.006),.322,"RailBlack",32)
    g.pipe("Cover",(0,0,.006),(0,0,.016),.301,"RollIron",32)
    for i in range(-4,5):
        for j in range(-4,5):
            x=i*.061;y=j*.061
            if x*x+y*y<.273**2:
                g.box("Diamond slip-resistant studs",(x,y,.019),(.035,.024,.004),
                      "SteelRust",(.707,.707,0))
    for x in (-.175,.175):
        g.box("Recessed lifting mark",(x,0,.023),(.062,.020,.002),"RailBlack")
    return g


def storm_grate(g):
    for x in (-.241,.241):
        g.box("Outer frame",(x,0,-.023),(.037,.434,.071),"RollIron")
    for y in (-.20,.20):
        g.box("Outer frame",(0,y,-.023),(.46,.036,.071),"RollIron")
    g.box("Dark recess",(0,0,-.065),(.439,.376,.012),"Black")
    for i in range(10):
        g.box("Cast transverse grate bar",(0,(i-4.5)*.032,-.004),(.442,.017,.024),"RollIron")
    g.box("Central spine",(0,0,.010),(.023,.361,.013),"SteelRust")
    return g


def road_kit(name):
    g=Geometry()
    if name=="Road_Manhole":
        return manhole(g)
    if name=="Road_StormGrate":
        return storm_grate(g)
    if name in {"Kerb_Granite","Kerb_Dropped"}:
        low=.023 if name=="Kerb_Dropped" else .13
        cross=[(-.104,-.055),(-.104,.094),(-.082,.13),(.092,.13),(.102,.102),(.102,-.055)]
        a=[(-.50,y,z) for y,z in cross]
        b=[(.50,y,z if z<0 else z*low/.13) for y,z in cross]
        g.prism("Granite edge unit",a,b,"KerbEdge")
    if name=="Paver_Interlock":
        for i in range(8):
            for j in range(5):
                x=(i-3.5)*.18;y=(j-2.)*.13
                ix=x+(j%2)*.08
                if ix>.72:
                    continue
                g.box("Individual offset paver",(ix,y,-.018),(.167,.120,.056),"WalkPavers")
    if name=="Cracked_Asphalt_Module":
        ring=[(-.71,-.38),(.39,-.44),(.74,-.33),(.70,.20),(.49,.39),
              (-.34,.42),(-.69,.27)]
        g.prism("Weathered repair",[(x,y,-.009) for x,y in ring],[(x,y,.004) for x,y in ring],"RepairDark")
        g.beam("Tar seam",(-.52,-.30,.009),(-.16,.11,.009),.021,.003,"SealedCrack")
        g.beam("Tar seam",(-.16,.11,.009),(.27,.29,.009),.021,.003,"SealedCrack")
    if name=="GrassRoad_Margin":
        g.panel("Soil border",[(-.7,-.63,.02),(.7,-.63,.021),(.7,.57,.047),(-.7,.57,.06)],.04,"GrassVerge")
        g.box("Soil shoulder",(0,-.59,.007),(1.39,.14,.030),"SoilWarm")
    return g


def benches(g):
    for x in (-.82,.82):
        g.pipe("Seat legs",(x,-.06,.02),(x,-.06,.426),.052,"Galvanized",10)
        g.box("Folded foot",(x,-.061,.014),(.22,.19,.031),"Galvanized")
    for x in (-.65,0,.65):
        for i in range(4):
            g.box("Perforated seat slats",(x,(i-1.6)*.110,.456),(.59,.088,.035),"Galvanized")
        for i in range(4):
            g.box("Raised horizontal backrest",(x,.213+i*.021,.61+i*.080),(.59,.057,.058),"Galvanized")
        g.beam("Seat band",(x-.35,-.24,.49),(x-.35,.20,.63),.028,.027,"RollIron")


def civic(name):
    g=Geometry()
    box,beam,pipe,panel=g.box,g.beam,g.pipe,g.panel
    if name=="Rail_Seat_ThreeBay":
        benches(g)
    if name=="Rail_Clock_Dual":
        h=2.76
        pipe("Pole",(0,0,.018),(0,0,h),.055,"Galvanized",14)
        box("Black display",(0,0,2.14),(.76,.11,.24),"RailBlack")
        box("Guide field",(0,-.063,2.13),(.71,.03,.20),"IndicatorBlue")
        for sign in (-1,1):
            pipe("Clock case",(0,sign*.028,2.63),(0,sign*.09,2.63),.229,"RailBlack",36)
            pipe("Clock dial",(0,sign*.09,2.63),(0,sign*.10,2.63),.205,"Linen",36)
            for i in range(12):
                a=tau*i/12
                beam("Hour marks",(.169*cos(a),sign*.108,2.63+.169*sin(a)),
                     (.196*cos(a),sign*.108,2.63+.196*sin(a)),.013,.014,"RailBlack")
            beam("Hour hands",(0,sign*.111,2.63),(.092,sign*.111,2.684),.022,.010,"RailBlack")
            beam("Hour hands",(0,sign*.112,2.63),(-.029,sign*.112,2.487),.013,.012,"RailBlack")
    if name=="Civic_Light_Twin":
        pipe("Light post",(0,0,.03),(0,0,4.27),.062,"Galvanized",16,.034)
        pipe("Post base",(0,0,.002),(0,0,.2),.079,"RailGreenGrey",16)
        for s in (-1,1):
            beam("Light arm",(0,0,4.10),(s*.67,0,4.37),.055,.052,"Galvanized")
            box("Luminaire body",(s*.79,0,4.37),(.38,.225,.087),"Galvanized")
            box("Frosted diffuser",(s*.79,0,4.32),(.303,.17,.023),"Linen")
    if name=="BusStop_Sokol_Type":
        for x in (-1.36,1.36):
            for y in (-.60,.55):
                beam("Painted steel posts",(x,y,.045),(x,y,2.27),.078,.078,"RailGreenGrey")
                box("Post footing",(x,y,.035),(.16,.16,.069),"WornConcrete")
        for x in (-1.35,0,1.35):
            beam("Back mullions",(x,.55,.13),(x,.55,2.18),.063,.055,"RailGreenGrey")
        for x in (-.66,.66):
            box("Back pane",(x,.55,1.24),(1.31,.026,1.86),"DriverGlass")
            box("Glass contrast band",(x,.53,1.17),(1.28,.018,.062),"Linen")
        box("Side pane",(1.36,-.04,1.24),(.026,1.10,1.89),"DriverGlass")
        panel("Shed metal roof",[(-1.48,-.72,2.36),(1.48,-.72,2.36),
                                 (1.48,.67,2.25),(-1.48,.67,2.25)],.065,"RailGreenGrey")
        box("Shelter seat",(0,.29,.487),(1.79,.335,.043),"WoodBrown")
        for x in (-.66,.66):
            beam("Seat brackets",(x,.44,.47),(x,.23,.49),.034,.046,"Galvanized")
        box("Public timetable",(1.27,.09,1.55),(.035,.33,.32),"Linen")
    if name=="Civic_MeshFence":
        box("Precast base",(0,0,.146),(2.39,.18,.28),"WornConcrete")
        for x in (-1.18,1.18):
            box("Fence posts",(x,0,.90),(.065,.065,1.80),"RailGreenGrey")
        for i in range(27):
            x=(i-13)*.086
            pipe("Welded vertical wires",(x,0,.29),(x,0,1.67),.0037,"Galvanized",6)
        for i in range(12):
            z=.329+i*.117
            pipe("Welded horizontal wires",(-1.18,0,z),(1.18,0,z),.0042,"Galvanized",6)
    if name=="Civic_Bollard_Green":
        pipe("Painted body",(0,0,.023),(0,0,.765),.071,"SquareGreen",19)
        for z in (.54,.66):
            pipe("Reflective bands",(0,0,z),(0,0,z+.059),.072,"Linen",19)
        pipe("Rounded crown",(0,0,.766),(0,0,.796),.071,"SquareGreen",19,.049)
    if name=="Civic_Utility_Cabinet":
        box("Cabinet plinth",(0,0,.091),(.67,.47,.181),"WornConcrete")
        box("Painted shell",(0,0,.66),(.62,.424,.97),"RailGreenGrey")
        box("Hinged panel",(0,-.219,.66),(.536,.025,.888),"Galvanized")
        box("Door seal",(0,-.233,.66),(.013,.009,.906),"RailBlack")
        for i in range(8):
            box("Pressed vents",(0,-.238,.22+i*.035),(.42,.024,.015),"RailGreenGrey")
        for x in (-.112,.112):
            box("Flush handle",(x,-.242,.864),(.042,.023,.13),"RollIron")
    if name=="Civic_Waste_Container":
        base=[(-.56,-.44,.19),(.56,-.44,.19),(.56,.44,.19),(-.56,.44,.19)]
        top=[(-.65,-.48,1.01),(.65,-.48,1.01),(.65,.48,1.01),(-.65,.48,1.01)]
        g.prism("Pressed steel container",base,top,"RailGreenGrey")
        panel("Hinged container lid",[(x,y,z+.024+(.1 if y>0 else 0)) for x,y,z in top],.057,"CabinPolymer")
        for x in (-.43,.43):
            for y in (-.31,.31):
                pipe("Waste caster",(x-.045,y,.108),(x+.045,y,.108),.107,"Rubber",16)
                box("Caster mount",(x,y,.185),(.113,.17,.074),"Galvanized")
    if name=="Platform_PicketRail":
        for x in (-1.19,1.19):
            pipe("Railing posts",(x,0,.015),(x,0,1.15),.026,"Galvanized",10)
            box("Anchor plates",(x,0,.018),(.115,.12,.038),"Galvanized")
        for z in (.21,1.10):
            pipe("Railing horizontals",(-1.21,0,z),(1.21,0,z),.023,"Galvanized",10)
        for j in range(15):
            x=(j-7)*.151
            pipe("Railing verticals",(x,0,.224),(x,0,1.082),.012,"Galvanized",7)
    if name=="Road_Zebra_Sign":
        pipe("Sign pole",(0,0,0),(0,0,2.62),.040,"Galvanized",15)
        box("Blue traffic sign",(0,0,2.49),(.59,.052,.59),"IndicatorBlue")
        pts=[(-.20,-.030,2.29),(.20,-.030,2.29),(0,-.030,2.72)]
        g.face("White triangular field",pts,"Linen")
        pipe("Walker head",(0,-.034,2.561),(0,-.044,2.561),.038,"Black",14)
        paths=[[(0,-.039,2.52),(-.033,-.039,2.41),(-.09,-.039,2.33)],
               [(-.033,-.039,2.41),(.017,-.039,2.377),(.072,-.039,2.331)],
               [(-.08,-.039,2.450),(-.003,-.039,2.493),(.077,-.039,2.448)]]
        for path in paths:
            for a,b in zip(path,path[1:]):
                beam("Walker figure",a,b,.024,.010,"Black")
    if name=="Civic_Retaining_Panel":
        for j in range(5):
            for i in range(6):
                x=(i-2.5)*.335+(j%2)*.078;z=.116+j*.217
                box("Irregular dressed stone",(x,.05*sin(x*2.9+j),z),(.317,.285,.203),
                    ("Quoin","DarkStone","QuoinLight")[(i*3+j)%3])
        box("Coping",(0,0,1.155),(2.09,.39,.128),"WornConcrete")
    if name=="Civic_TimberPlanter":
        for h in (.18,.31,.44,.57):
            for s in (-1,1):
                box("Planter boards",(0,s*.389,h),(1.22,.065,.124),"WoodBrown")
                box("Planter boards",(s*.584,0,h),(.068,.80,.124),"WoodBrown")
        box("Planting soil",(0,0,.491),(1.12,.73,.11),"SoilWarm")
    return g


def rails(plan):
    g=Geometry();ox,oy=plan["rail_origin_xy_m"]
    track_metrics=[]
    bed_profile=[(-1.79,-.245),(-1.26,.012),(1.26,.012),(1.79,-.245)]
    profile=[(-.077,.15),(-.077,.17),(-.036,.18),(-.014,.21),(-.014,.271),
             (-.036,.282),(-.036,.320),(.036,.320),(.036,.282),(.014,.271),
             (.014,.21),(.036,.18),(.077,.17),(.077,.15)]
    for index,record in enumerate(plan["tracks"]):
        data=[(x-ox,oy-y,z) for (x,y),z in zip(record["xy"],record["relative_preview_z_m"])]
        line=section_sample(data,1.30)
        ribbon(g,"Trapezoid ballast bed",line,bed_profile,"TrackGravel")
        for s in (-1,1):
            center=s*(.7175+.036)
            section=[(k+center,z) for k,z in profile]
            sides=set(range(len(section)-1))-{6}
            ribbon(g,"Rail web and flange",line,section,"SteelRust",sides)
            ribbon(g,"Rail polished tread",line,section,"SteelRunning",{6})
        sleepers=section_sample(data,.605)
        for i,p in enumerate(sleepers):
            if i in (0,len(sleepers)-1):
                continue
            forward=(sleepers[i+1]-sleepers[i-1]).normalized()
            side=Vector((-forward.y,forward.x,0)).normalized()
            g.box("Chamfer-like concrete sleepers",p+Vector((0,0,.068)),(2.49,.234,.131),"SleeperConcrete",side)
            for s in (-1,1):
                p1=p+side*(s*.754)+Vector((0,0,.129))
                g.box("Rail fastener base plate",p1,(.251,.199,.037),"RollIron",side)
                if i%2==0:
                    for side_fix in (-1,1):
                        a=p1+side*side_fix*.09
                        g.pipe("Elastic rail clip",a-forward*.044,a+forward*.044,.014,"SteelRust",7)
        track_metrics.append({"source_track_id":record["source_id"],"parent_segment":record["id"],
                              "nominal_gauge_m":1.435,"rail_head_width_m":.072,
                              "sleeper_count":max(0,len(sleepers)-2)})
    return g,track_metrics


def platforms(plan):
    g=Geometry();ox,oy=plan["rail_origin_xy_m"]
    results=[]
    for p in plan["platforms"]:
        # State all levels relative to a provisional platform datum.
        def base(x):
            return .87-.003*(x-900)
        for t in p["top"]:
            pts=[(x-ox,oy-y,base(x)) for x,y in t]
            uv=[(x/2.05,y/2.05) for x,y in t]
            g.face("Concrete interlock paving",pts[::-1],"PlatformPavers",uv[::-1])
        ring=[Vector((x-ox,oy-y,base(x))) for x,y in p["outline"]]
        for aa,bb in zip(ring,ring[1:]):
            dist=(bb-aa).length
            if dist<.075:
                continue
            direction=(bb-aa).normalized()
            mid=(aa+bb)/2
            g.face("Platform exposed vertical panel",[aa,bb,bb-Vector((0,0,.68)),aa-Vector((0,0,.68))],
                   "WornConcrete")
            if dist<2.8:
                continue
            # Find inside normal with polygon winding, so the tactile blocks stay on the deck.
            sign=-1. if sum(a.x*b.y-a.y*b.x for a,b in zip(ring,ring[1:]))<0 else 1.
            inside=Vector((-direction.y,direction.x,0))*sign
            g.box("Pale coping strip",mid+inside*.136-Vector((0,0,.022)),(dist,.275,.073),
                  "WornConcrete",direction)
            n=max(1,int(dist/.527))
            for i in range(n):
                t=(i+.5)/n
                pt=aa.lerp(bb,t)+inside*.423+Vector((0,0,.013))
                g.box("Yellow tactile module",pt,(dist/n-.012,.36,.025),"TactileYellow",direction)
                if i%2==0 and dist>9:
                    for j in (-1,0,1):
                        g.box("Directional ribs",pt+inside*j*.096+Vector((0,0,.021)),
                              (dist/n-.031,.021,.013),"TactileYellow",direction)
        results.append({"osm_id":p["id"],"platform":p["name"],"height_status":"requires independent Bpv measurement"})
    return g,results


def station_structure():
    g=Geometry()
    # Local study anchored separately in plan. Constrain bridge and flight heights
    # to the photographic composition only; no field height is supplied.
    a=Vector((0.,-13.,.90));b=Vector((16.4,11.8,.90))
    forward=(b-a).normalized();side=Vector((-forward.y,forward.x,0))
    c0=a+Vector((0,0,6.45));c1=b+Vector((0,0,6.45))
    for offset in (-1.25,1.25):
        bottom0=c0+side*offset
        bottom1=c1+side*offset
        top0=bottom0+Vector((0,0,2.13))
        top1=bottom1+Vector((0,0,2.13))
        g.beam("Walkway truss lower chords",bottom0,bottom1,.172,.177,"RailGreenGrey")
        g.beam("Walkway truss upper chords",top0,top1,.162,.169,"RailGreenGrey")
        for i in range(14):
            s=i/14;t=(i+1)/14
            p=bottom0.lerp(bottom1,s);q=bottom0.lerp(bottom1,t)
            g.beam("Cross braces",p,q+Vector((0,0,2.10)),.095,.095,"Galvanized")
            g.beam("Truss posts",p,p+Vector((0,0,2.10)),.086,.092,"Galvanized")
    g.panel("Walkway floor",[c0-side*1.25,c1-side*1.25,c1+side*1.25,c0+side*1.25],.14,"WornConcrete")
    levels=[(-1.6,2.16),(-.8,2.50),(0.,2.62),(.8,2.50),(1.6,2.16)]
    for (x,z),(q,r) in zip(levels,levels[1:]):
        p0=c0+side*x+Vector((0,0,z));p1=c1+side*x+Vector((0,0,z))
        p2=c1+side*q+Vector((0,0,r));p3=c0+side*q+Vector((0,0,r))
        g.panel("Carved arched metal deck canopy",[p0,p1,p2,p3],.125,"RoofGrey")
    for point in (a,b):
        for s in (-1,1):
            for d in (-1,1):
                pos=point+side*s*.76+forward*d*.83
                g.beam("Lift tower mullions",pos,pos+Vector((0,0,8.35)),.107,.11,"Galvanized")
        for i in range(4):
            lo=point+Vector((0,0,.18+i*2.04))
            top=lo+Vector((0,0,2.02))
            for s in (-1,1):
                v0=lo+side*s*.78
                v1=top+side*s*.78
                g.face("Lift tower glazed panels",[v0-forward*.84,v0+forward*.84,v1+forward*.84,v1-forward*.84],
                       "DriverGlass")
            for z in (lo,top):
                u=z-forward*.84
                q=z+forward*.84
                g.beam("Tower horizontal frames",u-side*.79,u+side*.79,.09,.09,"RailGreenGrey")
                g.beam("Tower horizontal frames",q-side*.79,q+side*.79,.09,.09,"RailGreenGrey")
        z=point+Vector((0,0,8.33))
        g.panel("Flat lift shaft cap",[z-side*.87-forward*.94,z+side*.87-forward*.94,
                                      z+side*.87+forward*.94,z-side*.87+forward*.94],.16,"RoofGrey")
    return g


def station_canopy():
    g=Geometry()
    for x in (-6.6,-2.16,2.16,6.6):
        g.beam("Tapered-style upright",(x,0,0),(x,0,2.76),.135,.140,"RailGreenGrey")
        g.beam("Canted canopy cross beam",(x,-1.23,2.71),(x,1.20,3.18),.13,.14,"Galvanized")
        for s in (-1,1):
            g.beam("Diagonal canopy brace",(x,0,2.09),(x,s*1.04,2.86+s*.17),.069,.07,"Galvanized")
    for y,z in [(-1.32,2.70),(-.44,2.85),(.44,3.02),(1.32,3.19)]:
        g.beam("Continuous canopy purlin",(-7.52,y,z),(7.52,y,z),.072,.083,"Galvanized")
    g.panel("Sloping corrugated canopy",[(-7.54,-1.35,2.75),(7.54,-1.35,2.75),
                                        (7.54,1.35,3.23),(-7.54,1.35,3.23)],.08,"RoofGrey")
    return g


def station_access():
    g=Geometry()
    # A reusable analytical stair flight, placed only after surveying the landing.
    for j in range(19):
        top=(j+1)*.177
        g.box("Precast visual treads",(j*.281,0,top/2),(.288,1.64,top),"WornConcrete")
        g.box("Contrasting nosing",(j*.281-.123,0,top+.011),(.03,1.65,.018),"RollIron")
    for y in (-.84,.84):
        for j in (0,5,11,18):
            a=Vector((j*.281,y,(j+1)*.177))
            g.pipe("Access rail posts",a,a+Vector((0,0,.92)),.029,"Galvanized",10)
        g.pipe("Access handrails",(-.027,y,1.10),(18*.281,y,19*.177+.92),.041,"Galvanized",12)
    return g


def catenary():
    g=Geometry()
    # Photo reference part. Local neutral sample spans document proportions,
    # without claiming surveyed positions or electrical design values.
    for x,y in [(-19,-11),(-19,11),(19,-11),(19,11)]:
        g.box("Lattice mast plinth",(x,y,.12),(.63,.61,.24),"WornConcrete")
        for s in (-1,1):
            g.beam("Tower leg",(x+s*.176,y,0.12),(x+s*.123,y,7.44),.071,.078,"RailGreenGrey")
        for j in range(13):
            z=.18+j*.55
            g.beam("Mast lattice",(x-.144,y,z),(x+.144,y,z+.55),.038,.037,"Galvanized")
    for x in (-19,19):
        for z in (6.94,7.42):
            g.beam("Transverse lattice portal chords",(x,-11.08,z),(x,11.08,z),.105,.105,"RailGreenGrey")
        for j in range(27):
            y=(j-13)*.816
            g.beam("Portal braces",(x,y,6.96),(x,y+.791,7.40),.043,.044,"Galvanized")
    for y in (-6.0,-.7,4.9):
        cable=[]
        for j in range(39):
            t=j/38
            cable.append((-19+38*t,y,.28+5.88-.68*(1-(2*t-1)**2)))
        for a,b in zip(cable,cable[1:]):
            g.pipe("Catenary upper messenger",a,b,.010,"RollIron",7)
        g.pipe("Contact wire",(-19,y,5.51),(19,y,5.51),.008,"RollIron",8)
        for j in (3,8,13,24,29,34):
            x,y,z=cable[j]
            g.pipe("Suspension dropper",(x,y,5.51),(x,y,max(5.52,z)),.005,"RollIron",6)
    return g
