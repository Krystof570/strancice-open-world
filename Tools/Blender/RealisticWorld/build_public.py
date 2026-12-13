"""Public-realm art in metres using the existing road and station scene as constraints."""
from math import atan2, cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import world_base as c

Z=Vector((0,0,1))
FINISHES={
    "RailFrame":("#667979",.38,.67), "ShaftConcrete":("#aca6a0",.77,0),
    "RoofZinc":("#7a9195",.45,.68), "SafetyYellow":("#ddae32",.67,0),
    "StationBlue":("#1c4066",.42,.09), "SignalWhite":("#eeede4",.38,0),
    "LightDiffuser":("#fff0c8",.29,0), "StationDisplay":("#162630",.21,.06),
    "DotMatrix":("#e1b356",.47,0), "BusRed":("#a6272b",.45,.12),
    "TimberSlat":("#9b7551",.62,0), "TimberFence":("#82624a",.64,0),
    "Joinery":("#364449",.48,.61), "CastIron":("#55524b",.72,.57),
    "PavementPink":("#9c7d70",.75,0), "LeavesLight":("#71843a",.88,0),
    "LeavesDark":("#40572c",.89,0), "LeavesMid":("#526c34",.86,0), "Corten":("#85472b",.73,.46),
}


def material(key):
    if key=="PlatformGlass":
        return c.u.material("GlassDark")
    if key not in FINISHES:
        return c.u.material(key)
    name="V07_"+key
    if existing:=bpy.data.materials.get(name):
        return existing
    color,roughness,metal=FINISHES[key]
    m=bpy.data.materials.new(name)
    m.diffuse_color=c.u.original.linear_hex(color)
    m.use_nodes=True
    shader=m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=m.diffuse_color
    shader.inputs["Roughness"].default_value=roughness
    shader.inputs["Metallic"].default_value=metal
    if key in {"LightDiffuser","DotMatrix"}:
        shader.inputs["Emission Color"].default_value=m.diffuse_color
        shader.inputs["Emission Strength"].default_value=.70 if key=="DotMatrix" else .28
    return m


def bridge(g,lod):
    # Inherits the endpoints and levels of the prior reference-based asset.
    a=Vector((0,-13,7.35))
    b=Vector((16.4,11.8,7.35))
    f=(b-a).normalized()
    s=Z.cross(f)

    def xy(x,y,z):
        return a+f*x+s*y+Z*z

    length=(b-a).length
    g.panel("Overpass deck",[xy(0,-1.23,0),xy(length,-1.23,0),xy(length,1.23,0),xy(0,1.23,0)],.19,"ShaftConcrete")
    profile=[(-1.51+3.02*j/(6 if lod else 12),2.13+.56*sin(pi*j/(6 if lod else 12)))
             for j in range((6 if lod else 12)+1)]
    bays=11 if lod else 18
    for i in range(bays):
        x=i*length/bays
        x1=(i+1)*length/bays
        for sign in (-1,1):
            y=1.20*sign
            g.beam("Walkway steel mullions",xy(x,y,0),xy(x,y,2.24),.076,.094,"RailFrame")
            g.panel("Side glazing",[xy(x+.042,y,.41),xy(x1-.042,y,.41),xy(x1-.042,y,2.16),xy(x+.042,y,2.16)],
                    .015,"PlatformGlass")
            if not lod:
                g.beam("Diagonal bracing",xy(x,y,.10),xy(x1,y,2.23),.061,.063,"RailFrame")
                g.beam("Handrails",xy(x,y-.05*sign,1.02),xy(x1,y-.05*sign,1.02),.039,.042,"Joinery")
        for (u,z),(v,w) in zip(profile,profile[1:]):
            g.panel("Curved canopy",[xy(x,u,z),xy(x1,u,z),xy(x1,v,w),xy(x,v,w)],.024,"RoofZinc")
            g.beam("Curved steel canopy ribs",xy(x,u,z-.023),xy(x,v,w-.023),.049,.048,"RailFrame")
    for y in (-1.23,1.23):
        for z in (.12,.39,2.18):
            g.beam("Continuous chords",xy(0,y,z),xy(length,y,z),.097,.127,"Joinery")
    for x in (0,length):
        for y in (-.98,.98):
            g.beam("Concrete bearing piers",xy(x,y,-6.57),xy(x,y,-.15),.40,.38,"ShaftConcrete")
        lift=xy(x,-1.90 if x==0 else 1.90,0)
        for k in range(4):
            q=lift+Vector(((k%2-.5)*1.62,(k//2-.5)*1.69,0))
            g.beam("Lift frame posts",q-Z*6.53,q+Z*2.17,.094,.094,"RailFrame")
        for z in (-6.45,-4.32,-2.16,0,2.12):
            g.box("Lift slab",lift+Z*z,(1.75,1.82,.12),"RoofZinc")
        for sign in (-1,1):
            for z in (-6.4,-4.26,-2.10,.06):
                g.panel("Lift glass",[(lift.x-.785,lift.y+sign*.82,lift.z+z),
                    (lift.x+.785,lift.y+sign*.82,lift.z+z),(lift.x+.785,lift.y+sign*.82,lift.z+z+2.01),
                    (lift.x-.785,lift.y+sign*.82,lift.z+z+2.01)],.018,"PlatformGlass")
            q=lift+Vector((sign*.805,0,0))
            g.panel("Lift return glass",[q+Vector((0,-.8,-6.42)),q+Vector((0,.8,-6.42)),
                q+Vector((0,.8,2.10)),q+Vector((0,-.8,2.10))],.018,"PlatformGlass")
        g.box("Lift door",lift+Vector((0,-.85,-5.32)),(.99,.058,2.1),"RoofZinc")
        g.box("Lift indicator",lift+Vector((0,-.892,-4.16)),(.29,.021,.086),"DotMatrix")
    if not lod:
        for i in range(1,9):
            g.box("Overpass light",xy(length*i/9,0,2.38),(1.05,.11,.053),"LightDiffuser",f)


def platform_hall(g,lod):
    for x in (-7.2,-3.6,0,3.6,7.2):
        g.beam("Steel column",(x,0,.03),(x,0,3.08),.126,.138,"RailFrame")
        g.box("Column pedestal",(x,0,.09),(.33,.31,.18),"ShaftConcrete")
        for side in (-1,1):
            g.beam("Canopy cantilever",(x,0,2.72),(x,side*1.35,3.05),.089,.096,"RailFrame")
        if not lod:
            g.box("Platform canopy LED",(x+.28,0,3.03),(.93,.103,.071),"LightDiffuser")
    for i in range(8 if lod else 32):
        n=8 if lod else 32
        a=-7.65+15.30*i/n
        b=-7.65+15.30*(i+1)/n
        for side in (-1,1):
            g.panel("Canopy zinc pans",[(a,0,3.2),(b,0,3.2),(b,side*1.53,3.00),(a,side*1.53,3.00)],.034,"RoofZinc")
        if not lod:
            g.beam("Roof standing seams",(a,-1.53,3.015),(a,0,3.217),.019,.025,"RailFrame")
            g.beam("Roof standing seams",(a,0,3.217),(a,1.53,3.015),.019,.025,"RailFrame")
    for side in (-1,1):
        g.beam("Rain gutter",(-7.71,side*1.53,3.0),(7.71,side*1.53,3.0),.067,.095,"RailFrame")
    for x in (-4.2,3.0):
        g.box("Information display housing",(x,0,2.60),(1.56,.14,.42),"Joinery")
        for side in (-1,1):
            g.box("Information dark display",(x,side*.08,2.60),(1.48,.021,.32),"StationDisplay")
            if not lod:
                c.u.label(g,"Platform display","Strančice",(x,side*.097,2.64),(0,side,0),.79,"DotMatrix")
                c.u.label(g,"Platform sign","1",(x-.57,side*.098,2.63),(0,side,0),.10,"SignalWhite")
    for x in (-5.56,1.58):
        for sign in (-1,1):
            g.box("Bench supports",(x+sign*.46,.46,.237),(.086,.40,.47),"Joinery")
        for i in range(3 if lod else 6):
            g.box("Platform bench timber",(x,.26+.36*(i+.5)/(3 if lod else 6),.48),
                  (1.54,.108 if lod else .052,.052),"TimberSlat")
            g.box("Platform bench timber",(x,.65,.65+.20*(i+.5)/(3 if lod else 6)),
                  (1.54,.05,.058 if lod else .026),"TimberSlat")


def station_sign(g,lod):
    g.pipe("Post",(0,0,0),(0,0,2.8),.049,"Joinery",6 if lod else 12)
    g.box("Sign body",(0,0,2.70),(1.78,.086,.37),"StationBlue")
    if not lod:
        for sign in (-1,1):
            c.u.label(g,"Station identity","Strančice",(0,sign*.050,2.70),(0,sign,0),1.46,"SignalWhite")


def lamp(g,lod):
    segments=7 if lod else 14
    g.pipe("Tapered powder coated mast",(0,0,0),(0,0,4.14),.089,"Joinery",segments,.048)
    g.pipe("Anchoring sleeve",(0,0,0),(0,0,.58),.109,"Joinery",segments)
    arm=[Vector(p) for p in ((0,0,4.07),(0,.08,4.32),(0,.27,4.48),(0,.52,4.54))]
    for a,b in zip(arm,arm[1:]):
        g.pipe("Curved lighting arm",a,b,.037,"Joinery",segments)
    c.u.capsule(g,"Road lamp shell",(0,.60,4.53),(.22,.38,.119),"Joinery",segments)
    c.u.capsule(g,"Recessed lamp diffuser",(0,.61,4.485),(.17,.28,.041),"LightDiffuser",segments)


def bus(g,lod):
    g.pipe("Bus pole",(0,0,0),(0,0,2.72),.048,"Joinery",7 if lod else 14)
    g.box("Stop emblem frame",(0,0,2.65),(.49,.072,.46),"BusRed")
    for sign in (-1,1):
        g.box("Stop enamel",(0,sign*.041,2.65),(.41,.013,.38),"SignalWhite")
        g.box("Timetable glass",(0,sign*.051,1.50),(.35,.023,.47),"StationDisplay")
        g.box("Timetable paper",(0,sign*.069,1.50),(.29,.01,.40),"SignalWhite")
        if not lod:
            c.u.label(g,"Bus icon","BUS",(0,sign*.052,2.65),(0,sign,0),.27,"StationBlue")
            for row in range(9):
                g.box("Timetable rules",(0,sign*.075,1.355+row*.034),(.24,.006,.003),"StationBlue")


def shelter(g,lod):
    for x in (-1.23,1.23):
        for y in (-.38,.44):
            g.beam("Shelter square steel post",(x,y,0),(x,y,2.24),.073,.081,"Joinery")
        g.panel("Shelter side glass",[(x,-.36,.25),(x,.42,.25),(x,.42,2.11),(x,-.36,2.11)],
                .012,"PlatformGlass")
    g.panel("Shelter back glass",[(-1.23,.44,.28),(1.23,.44,.28),(1.23,.44,2.12),(-1.23,.44,2.12)],
            .013,"PlatformGlass")
    g.panel("Shelter roof",[(-1.36,-.50,2.33),(1.36,-.50,2.33),(1.36,.56,2.24),(-1.36,.56,2.24)],
            .045,"RoofZinc")
    g.beam("Shelter header",(-1.29,-.50,2.26),(1.29,-.50,2.26),.086,.126,"BusRed")
    for x in (-.64,.64):
        g.box("Bench leg",(x,.28,.25),(.065,.30,.48),"Joinery")
    for y in (.16,.24,.32,.40):
        g.box("Bench slat",(0,y,.48),(1.78,.063,.050),"TimberSlat")


def manhole(g,lod):
    n=12 if lod else 24
    g.pipe("Flush cast iron frame",(0,0,-.013),(0,0,.009),.318,"CastIron",n)
    g.pipe("Recessed cover",(0,0,.010),(0,0,.013),.270,"Joinery",n)
    if not lod:
        for i in range(9):
            for j in range(9):
                if (i-4)**2+(j-4)**2<=18:
                    g.box("Raised cast grid",((i-4)*.058,(j-4)*.058,.014),(.033,.033,.005),"CastIron")


def green(g,lod):
    for i in range(3):
        x=(i-1)*.86
        g.box("Unverified garden plinth",(x,0,-.02),(.85,.20,.36),"ShaftConcrete")
    for i in range(5 if lod else 13):
        x=2.37*((i+.5)/(5 if lod else 13)-.5)
        g.box("Garden fence verticals",(x,-.081,.58),(.068,.040,.89+.025*cos(i*1.37)),"TimberFence")
    for z in (.37,.82):
        g.box("Fence back rail",(0,-.05,z),(2.6,.057,.063),"TimberFence")
    for i in range(5 if lod else 9):
        x=2.24*(i/(4 if lod else 8)-.5)
        y=.25+.11*sin(i*3.4)
        c.u.capsule(g,"Clipped hedge leaf masses",(x,y,.57+.045*cos(i*1.3)),(.73,.73,1.17),
                    ("LeavesDark","LeavesMid","LeavesLight")[i%3],6 if lod else 10)
    if not lod:
        for i in range(64):
            x=1.14*sin(i*14.37)
            y=.25+.35*cos(i*12.01)
            z=.72+.32*sin(i*12.71)
            r=.055+.035*cos(i*12)
            g.face("Hedge sunlit leaves",[(x-r,y,z),(x,y-.013,z+r),(x+r,y,z+.016),(x,y+.012,z-r)],
                   "LeavesLight")


def planter(g,lod):
    g.box("Weathered planter shell",(0,0,.24),(1.57,.82,.59),"Corten")
    g.box("Decorative soil",(0,0,.54),(1.49,.74,.018),"CastIron")
    for x in (-.74,.74):
        g.box("Folded planter rim",(x,0,.561),(.045,.83,.035),"Corten")
    for y in (-.393,.393):
        g.box("Folded planter rim",(0,y,.561),(1.52,.045,.035),"Corten")
    for i in range(3 if lod else 9):
        x=.62*cos(i*2.39)
        y=.24*sin(i*2.39)
        c.u.capsule(g,"Planter shrubs",(x,y,.67+.033*cos(i)),(.46,.43,.43),
                    ("LeavesDark","LeavesMid","LeavesLight")[i%3],7 if lod else 11)


def plaque(g,lod):
    for x in (-.57,.57):
        g.beam("Dark steel foot",(x,0,-.055),(x,0,1.08),.068,.064,"Joinery")
    g.box("Plaque panel",(0,0,1.02),(1.42,.085,.38),"Corten")
    g.box("Information plate",(0,-.05,1.02),(1.34,.011,.31),"ShaftConcrete")
    if not lod:
        c.u.label(g,"Square plaque","Náměstí Emila Kolbena",(0,-.06,1.086),(0,-1,0),1.20,"Joinery")
        for i in range(3):
            g.box("Plaque printed rule",(0,-.062,.975-.025*i),(1.04-i*.08,.006,.003),"Joinery")


def tracks_at(x):
    alignment=c.read(c.ROOT/"Geo/Processed/surface_alignment_ue_cm.json")
    result=[]
    for row in alignment:
        if row["kind"]!="rail" or row["osm"]["osm_id"] not in {"49532513","1550522333","282471246"}:
            continue
        for a,b in zip(row["points_cm"],row["points_cm"][1:]):
            if min(a[0],b[0])<=x*100<=max(a[0],b[0]) and a[0]!=b[0]:
                t=(x*100-a[0])/(b[0]-a[0])
                point=Vector(a).lerp(Vector(b),t)/100
                result.append((row["osm"]["osm_id"],Vector((point.x,-point.y,point.z))))
                break
    return dict(result)


def wires(g,lod):
    sections=[tracks_at(x) for x in (928,950,973,994)]
    common=set.intersection(*(set(xs) for xs in sections))
    origin=Vector((928,-863,-15.26))
    for j in (1,2):
        p=[sections[j][key]-origin for key in sorted(common)]
        x=p[0].x
        left=min(p0.y for p0 in p)-3.4
        right=max(p0.y for p0 in p)+3.6
        for y in (left,right):
            g.box("Portal footing",(x,y,.17),(.61,.60,.34),"ShaftConcrete")
            for dx in (-.14,.14):
                g.beam("Lattice mast legs",(x+dx,y,.2),(x+dx*.6,y,6.83),.071,.068,"RailFrame")
            n=5 if lod else 11
            for i in range(n):
                z=.3+i*6.2/n
                g.beam("Portal mast diagonals",(x-.117,y,z),(x+.117,y,z+6.2/n),.035,.035,"RoofZinc")
        for z in (6.38,6.81):
            g.beam("Portal top chords",(x,left,z),(x,right,z),.083,.089,"RailFrame")
        n=6 if lod else 23
        for i in range(n):
            g.beam("Gantry lattice",(x,left+(right-left)*i/n,6.41),
                   (x,left+(right-left)*(i+1)/n,6.79),.038,.037,"RoofZinc")
        for q in p:
            g.pipe("Suspension insulator",q+Z*5.79,q+Z*6.42,.039,"ShaftConcrete",6 if lod else 12)
    for key in sorted(common):
        for before,after in zip(sections,sections[1:]):
            a,b=before[key]-origin,after[key]-origin
            top=[]
            n=3 if lod else 12
            for i in range(n+1):
                t=i/n
                top.append(a.lerp(b,t)+Z*(6.03-.35*sin(pi*t)))
            for aa,bb in zip(top,top[1:]):
                g.pipe("Messenger wire",aa,bb,.012,"Joinery",5 if lod else 8)
            g.pipe("Contact wire",a+Z*5.46,b+Z*5.46,.011,"CastIron",6 if lod else 9)
            if not lod:
                for i in (2,4,6,8,10):
                    point=a.lerp(b,i/n)+Z*5.46
                    g.pipe("Catenary suspension",point,top[i],.006,"Joinery",5)

def footprint_bvh(scene,layers):
    verts=[]
    polygons=[]
    for o in scene.objects:
        if o.type!="MESH" or o.get("source_layer") not in layers:
            continue
        offset=len(verts)
        for v in o.data.vertices:
            q=o.matrix_world@v.co
            verts.append((q.x,q.y,0))
        polygons.extend(tuple(offset+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(verts,polygons)


def covers(bvh,x,y):
    return bvh.ray_cast((x,y,2),(0,0,-1),4)[0] is not None


def protected(bvh,x,y,margin):
    return any(covers(bvh,x+margin*cos(i*tau/12),y+margin*sin(i*tau/12)) for i in range(12)) or covers(bvh,x,y)


def candidate(x,y,drive,sw,margin,max_shift):
    for d in (.0,.8,1.6,2.5,3.8,5.1,7.0):
        if d>max_shift:
            continue
        for k in range(12 if d else 1):
            xx=x+d*cos(k*tau/12)
            yy=y+d*sin(k*tau/12)
            if protected(drive,xx,yy,margin):
                continue
            if (hit:=c.ground(xx,yy)) and (hit[2].name.startswith("DMR_") or hit[2].get("source_layer") in sw):
                if hit[1].z>=.86 and not any(abs(hit[0].z-other[0].z)>.28
                   for angle in (0,pi/2,pi,3*pi/2)
                   if (other:=c.ground(xx+margin*cos(angle),yy+margin*sin(angle)))):
                    return hit[0]
    return None


def city_placements(scene):
    drive=footprint_bvh(scene,{"Asphalt","Setts","Track","Ballast"})
    walk=footprint_bvh(scene,{"Asphalt","Setts","Track","Ballast","Walk","Square"})
    surface={"Walk","Square","Terrain","Parking"}
    result=[]
    occupied=[]
    def add(kind,entry,xy,margin,angle,limit,exclusion=drive):
        p=candidate(*xy,exclusion,surface,margin,limit)
        if p is None or any((q-p).length<margin+r+.12 for q,r in occupied):
            return False
        occupied.append((p,margin))
        result.append((kind,entry,p,angle,margin))
        return True

    locations=c.read(c.ROOT/"Geo/RealLocations/locations.json")
    for row in locations["locations"]:
        if row["category"]!="transit_bus":
            continue
        x,y,_=row["blender_m"]
        if add("Bus",row["id"],(x,y),.24,0,5.1):
            for dx,dy,yaw in ((3.3,1.8,0),(-3.3,1.8,0),(1.9,-3.1,pi/2),(-2.2,-2.1,pi/2)):
                if add("Shelter",row["id"]+"-shelter",(x+dx,y+dy),1.45,yaw,2.5,walk):
                    break
    for i,(x,y,yaw) in enumerate(((916,-977,.08),(929,-969,0),(936,-968,0),(690,-1111,.06),(693,-1118,.04),
                                  (693,-1123,.04),(691,-1127,.03),(917,-888,-.18))):
        add("Planter",f"public-planter-{i}",(x,y),.92,yaw,2.5,walk)
    add("Plaque","square-public-interpretation",(920,-977),.81,-.40,2.5,walk)
    clusters=((926,-965),(695,-1124),(1381,-958),(1170,-1209),(921,-882),(1149,-1219))
    for j,(x,y) in enumerate(clusters):
        for i in range(24):
            angle=tau*i/24
            q=(x+34*cos(angle),y+31*sin(angle))
            p=candidate(*q,drive,surface,.32,3.8)
            if p is not None and any(covers(drive,p.x+2.5*cos(k*pi/4),p.y+2.5*sin(k*pi/4)) for k in range(8)):
                if not any((o-p).length<12 for o,_ in occupied):
                    add("Lamp",f"light-{j}-{i}",q,.32,angle,3.8)
        if j in (2,3,5):
            for i in range(7):
                angle=tau*i/7
                add("Garden",f"garden-{j}-{i}",(x+16*cos(angle),y+18*sin(angle)),
                    1.60,angle+pi/2,3.8,walk)
        # Covers are flush on the existing drape and are separate decorative meshes.
        for r in (6,23,42):
            for k in range(8):
                angle=tau*k/8
                xx,yy=x+r*cos(angle),y+r*sin(angle)
                hit=c.ground(xx,yy,layers={"Asphalt"})
                if not hit or not covers(drive,xx,yy) or hit[1].z<.93:
                    continue
                q=hit[0]
                if not any((p-q).length<4 for p,_ in occupied):
                    occupied.append((q,.33))
                    result.append(("Cover",f"cover-{j}-{r}",q,angle,.33))
                    break
    return result


SHAPES={"Lamp":lamp,"Bus":bus,"Garden":green,"Cover":manhole,"Shelter":shelter,
        "Bridge":bridge,"Canopy":platform_hall,"StationSign":station_sign,"Catenary":wires,
        "Planter":planter,"Plaque":plaque}


def model(kind,lod):
    g=c.u.Geometry()
    SHAPES[kind](g,lod)
    return g.build()


def place_lights(lights):
    for item in lights:
        lamp=bpy.data.lights.new("V07 public light",type="SPOT")
        lamp.energy=item["watts"]
        lamp.color=(1,.79,.53)
        lamp.shadow_soft_size=.26
        lamp.spot_size=1.92
        lamp.spot_blend=.61
        lamp_obj=bpy.data.objects.new(item["id"],lamp)
        bpy.context.scene.collection.objects.link(lamp_obj)
        lamp_obj.location=c.b([item["ue_cm"][0]/100,item["ue_cm"][1]/100,item["ue_cm"][2]/100])


def main():
    source=c.world()
    placements=city_placements(source)
    placements.extend([
        ("Bridge","existing-footbridge-anchor",Vector((906.60,-861.20,-15.2605)),0,0),
        ("Canopy","existing-platform-1-canopy",Vector((966.50,-855.60,-14.5805)),-.05061,0),
        ("StationSign","station-forecourt-sign",Vector((907.1,-864.10,-14.39)),.126,0),
        ("Catenary","existing-three-rail-alignments",Vector((928,-863,-15.26)),0,0),
    ])
    directory=c.ART/"Public"
    directory.mkdir(exist_ok=True)
    records=[]
    prototypes_glb=[]
    lights=[]
    c.u.start()
    c.u.original.material=material
    for kind in sorted(set(r[0] for r in placements)):
        specific=[entry for entry in placements if entry[0]==kind]
        for lod in (0,1):
            prototypes=model(kind,lod)
            name=f"Public_{kind}_LOD{lod}"
            if not lod and kind in {"Bridge","Canopy","Catenary","Lamp","Shelter","Garden","Planter"}:
                key=f"Public_{kind}_Prototype.glb"
                c.u.original.select(prototypes)
                bpy.ops.export_scene.gltf(filepath=str(directory/key),export_format="GLB",
                                          use_selection=True,export_yup=True)
                prototypes_glb.append({"file":key,"mesh_count":len(prototypes),
                                       "triangles":c.face_count(prototypes)})
            group=c.collection(name)
            anchor=specific[0][2]
            objects=[]
            for _,label,position,angle,_ in specific:
                for prototype in prototypes:
                    obj=prototype.copy()
                    obj.name=f"{label}_{prototype.name}_L{lod}"
                    local=position-anchor
                    obj.location=local
                    obj.rotation_euler.z=angle
                    obj["v07"]=True
                    group.objects.link(obj)
                    objects.append(obj)
                if kind=="Lamp" and lod==0:
                    point=position+Vector((-.61*sin(angle),.61*cos(angle),4.45))
                    lights.append({"id":label,"ue_cm":c.ue(point),"watts":82})
            c.u.export(directory/(name+".fbx"),objects)
            records.append({"file":name+".fbx","collection":name,"asset":kind,"lod":lod,
                "mesh_count":len(objects),"anchor_ue_cm":c.ue(anchor),"triangles":c.face_count(objects),
                "collision":False})
            for o in objects:
                o.location+=anchor
            group.hide_render=group.hide_viewport=bool(lod)
            for proto in prototypes:
                bpy.data.objects.remove(proto,do_unlink=True)
    for x in (-7.2,-3.6,0,3.6,7.2):
        lights.append({"id":"platform light","ue_cm":c.ue(Vector((966.5+x,-855.6,-11.60))),"watts":32})
    c.u.save(directory/"PublicRealm.blend")
    c.dump(directory/"public.json",{"origin_en_bpv_m":c.ORIGIN,"groups":records,
        "hide_baseline_preview":["Station_Footbridge","Station_Canopy"],"lights":lights,
        "glb":prototypes_glb,
        "placements":[{"kind":kind,"id":label,"anchor_ue_cm":c.ue(p),"yaw_ue_deg":-a*180/pi,
                       "exclusion_radius_m":margin,"visual_accuracy":"approximation"}
                      for kind,label,p,a,margin in placements]})
    print("V07 Public",len(placements),"placements",len(records),"exports",flush=True)


if __name__=="__main__":
    main()
