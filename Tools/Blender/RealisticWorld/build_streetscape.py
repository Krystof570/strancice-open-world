"""Populate the exact CompleteWorld footprint plane with metric facade detail."""
import argparse
from collections import defaultdict
from hashlib import blake2b
from math import ceil,cos,pi,sin
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import world_base as c
from build_facades import Panel, balcony, chimney, door, garage

STYLES=(
    ("Lime", "FrameBrown", "RoofRust", 1.16, 1.32),
    ("Ochre", "FrameWhite", "RoofRust", 1.31, 1.30),
    ("Sage", "FrameWhite", "RoofSlate", 1.29, 1.37),
    ("Sand", "FrameWhite", "RoofRust", 1.58, 1.21),
    ("PaleGrey", "FrameDark", "RoofMetalDark", 1.59, 1.37),
    ("Rose", "FrameBrown", "RoofSlate", 1.12, 1.45),
    ("Ivory", "FrameDark", "RoofMetalDark", 1.42, 1.48),
)
COLOURS={
 "Lime":"#c3c4b5","Ochre":"#c6a674","Sage":"#9ea88d","Sand":"#c2af96","PaleGrey":"#a8aab0",
 "Rose":"#ba9b90","Ivory":"#d6cdb9","RoofRust":"#904738","RoofSlate":"#535251","RoofMetalDark":"#545d60",
 "FrameBrown":"#555149","FrameWhite":"#d7d9d3","FrameDark":"#4d5152","GlassBlue":"#556c75",
 "GlassCurtain":"#8a949a","GlassDarkBlue":"#3f525a","Plinth":"#74706b","Paving":"#a2a19a",
 "RainZinc":"#7f8a8b","ChimneyBrick":"#95665b","FencingIron":"#414749","WindowOak":"#685346",
 "WindowWhite":"#d7dbd5","FacadeGlass":"#557482","Larch":"#9b7954","ShopBlue":"#2f556d",
 "ShopGreen":"#41694e","ShopFabric":"#a79568","ShopLetters":"#e7e6d9",
}

Z=Vector((0,0,1))
DISTRICTS={
 "Square":(925,966,258),"Station":(911,871,215),"School":(686,1130,224),
 "Student":(1382,962,237),"Adult":(1164,1211,225),"Residential":(1221,1035,172),
}


def stable(text):
    return int.from_bytes(blake2b(text.encode(),digest_size=8).digest(),"little")


def wall_material(name):
    name=name.removeprefix("V07_")
    if name not in COLOURS:
        return c.u.material(name)
    full=f"V07_{name}"
    if (m:=bpy.data.materials.get(full)) is not None:
        return m
    color=COLOURS[name]
    material=bpy.data.materials.new(full)
    material.diffuse_color=c.u.original.linear_hex(color)
    material.use_nodes=True
    shader=material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=material.diffuse_color
    if name.startswith("Glass"):
        shader.inputs["Roughness"].default_value=.22
        shader.inputs["Metallic"].default_value=.31
        shader.inputs["Coat Weight"].default_value=.35
    elif name in ("RainZinc","FencingIron"):
        shader.inputs["Roughness"].default_value=.43
        shader.inputs["Metallic"].default_value=.79
    else:
        shader.inputs["Roughness"].default_value=.79
    return material


def box(p,x,y,z,w,d,h,mat):
    p.box(x,y,z,w,d,h,mat)


def glazing(p,w,h,frame,glass,lod,shutters=False):
    if lod:
        v=[p.point(u,.116,z) for u,z in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
        p.g.face(p.id,v,glass)
        box(p,0,.108,-h*.5-.032,w+.12,.091,.042,"Paving")
        return
    box(p,0,.031,0,w+.14,.158,h+.15,"Plinth")
    box(p,0,.119,0,w-.08,.013,h-.08,glass)
    for s in (-1,1):
        box(p,s*(w*.5-.026),.136,0,.055,.090,h,frame)
        box(p,0,.136,s*(h*.5-.027),w-.10,.089,.056,frame)
    if w>.96:
        box(p,w*.092,.139,0,.050,.088,h-.065,frame)
    if h>1.3:
        box(p,0,.142,h*.20,w-.10,.066,.036,frame)
    box(p,0,.106,-h*.5-.074,w+.20,.28,.061,"Paving")
    if shutters:
        for side in (-1,1):
            box(p,side*(w*.5+.225),.115,0,.41,.057,h*.96,frame)
            for i in range(6):
                box(p,side*(w*.5+.225),.151,(i-2.5)*h*.136,.34,.018,.017,"Plinth")


def plinth(g,a,b,tangent,lod):
    if lod:
        return
    dist=(b-a).xy.length
    steps=max(1,ceil(dist/1.1))
    for j in range(steps):
        point=a.lerp(b,(j+.5)/steps)
        p=Panel(g,"Cladding",point,tangent)
        box(p,0,.02,.133,dist/steps+.003,.078,.33,"Plinth")


def gutter_band(p,width,drop,lod):
    n=6 if lod else 9
    for z,depth in ((-.045,.134),(-.012,.186)):
        p.bar((-width*.49,depth,z),(width*.49,depth,z),.027,"RainZinc",n)
    x=width*.43
    p.bar((x,.16,-.042),(x,.105,-.30),.034,"RainZinc",n)
    p.bar((x,.105,-.30),(x,.106,-drop+.08),.035,"RainZinc",n)


def roof_height(record,x,y):
    profile=record["profile"]
    if not profile:
        return record["eaves"]
    cx,cy,dx,dy,extent,rise=profile
    return record["eaves"]+max(0.,1.-abs((x-cx)*dx+(-y-cy)*dy)/extent)*rise


def polygon_area(ring):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:])))*.5


def wall_segments(record):
    for ring in record["axes"]:
        for aa,bb in zip(ring,ring[1:]):
            a,b=c.b(aa),c.b(bb)
            edge=Vector((b.x-a.x,b.y-a.y,0))
            if edge.length>=2.45:
                yield a,b,edge.normalized(),edge.length


def facade(g,row,offset,id_seed,lod,high):
    rng=random.Random(id_seed)
    style=STYLES[id_seed%len(STYLES)]
    _,frame,_,base_w,base_h=style
    eave=row["eaves"]
    segments=list(wall_segments(row))
    if not segments:
        return False
    main_edge=max(segments,key=lambda seg:seg[3])
    area=polygon_area(row["axes"][0])
    levels=min(max(1,row["storeys"]),4)
    floor=eave-.35-levels*2.50
    is_small=area<46 and eave-min(p[2] for p in row["axes"][0])<4.7
    glazing_count=0
    for a,b,tangent,w in segments:
        edge_point=a.lerp(b,.5)
        entry=(a,b,tangent,w)==main_edge
        plinth(g,a-offset,b-offset,tangent,lod or not high)
        heights=[roof_height(row,v.x,v.y) for v in (a,edge_point,b)]
        if (high or entry) and max(heights)-min(heights)<.13 and heights[1]-eave<.14:
            p=Panel(g,"Rainware",Vector((edge_point.x,edge_point.y,eave-.07))-offset,tangent)
            bottom=b.z*.92+a.z*.08
            gutter_band(p,w,max(1.05,eave-bottom-.10),lod or not high)
        if is_small and entry and w>3.4:
            garage(Panel(g,"Joinery",edge_point-offset,tangent),min(2.9,w*.65),lod or not high)
            glazing_count+=1
            continue
        bays=max(1,min(11,int(w/(2.52 if base_w<1.38 else 2.85))))
        bay_shift=.13 if rng.random()<.54 else -.12
        for i in range(bays):
            mid=a.lerp(b,(i+.5+bay_shift)/bays)
            for level in range(levels):
                h=floor+1.50+level*2.50
                if h-mid.z<.97:
                    h=mid.z+1.36
                    if level==0 and levels>1 and h>floor+3.03:
                        continue
                height=min(base_h,eave-h-.12)
                if height<.85 or h+height/2>eave-.07:
                    continue
                p=Panel(g,"Joinery",Vector((mid.x,mid.y,h))-offset,tangent)
                if entry and i==0 and level==0 and w>=5.2 and mid.z+2.25<eave:
                    landing=Panel(g,"Entries",mid-offset,tangent)
                    door(landing,1.04,2.13,lod or not high)
                    if high and not lod:
                        box(landing,0,.23,.015,1.40,.53,.136,"Paving")
                    glazing_count+=1
                    continue
                glass=("GlassBlue","GlassBlue","GlassDarkBlue","GlassCurtain")[(i+2*level+id_seed)%4]
                glazing(p,min(base_w,w/bays*.72),height,frame,glass,lod or not high,
                        shutters=(id_seed%13==0 and entry and high))
                glazing_count+=1
                if entry and level==1 and i==bays//2 and id_seed%12==1 and high and not lod and area>85:
                    balcony(Panel(g,"Balconies",p.p-Z*(height/2+.24),tangent),min(2.28,w*.48),.54)
    if row["roof"] and high and area>=55 and id_seed%4!=3:
        triangle=max(row["roof"],key=lambda tri:(Vector(tri[1])-Vector(tri[0])).cross(Vector(tri[2])-Vector(tri[0])).length)
        x,y,h=sum((Vector(x) for x in triangle),Vector())/3
        chimney(Panel(g,"Flues",Vector((x,-y,eave+h-.18))-offset),lod)
    return glazing_count>0


def face_fit(ring,target):
    best=None
    for aa,bb in zip(ring,ring[1:]):
        a,b=c.b(aa),c.b(bb)
        length=(b-a).xy.length
        if length<3.0:
            continue
        direction=Vector((b.x-a.x,b.y-a.y,0)).normalized()
        along=max(1.45,min(length-1.45,(target-a).dot(direction)))
        p=a.lerp(b,along/length)
        score=(p-target).xy.length
        if best is None or score<best[0]:
            best=(score,p,direction,length)
    return best


def public_fronts(plan):
    data=c.read(c.ROOT/"Geo/RealLocations/anchors.json")["anchors"]
    plans=[
        ("str-potraviny-bala","14544504","POTRAVINY BALA","ShopGreen","Shopfront"),
        ("str-kamil-potraviny","14546922","KAMIL POTRAVINY","ShopBlue","Shopfront"),
        ("str-benea","14545896","BENEA","ShopBlue","Shopfront"),
        ("str-zs-emila-kolbena","14545942","ZÁKLADNÍ ŠKOLA EMILA KOLBENA","ShopBlue","School"),
    ]
    geo={}
    for row in plan["buildings"]:
        geo.setdefault(row["ruian_id"],row)
    result=[]
    for site,rid,text,material,kind in plans:
        a=next((x for x in data if x["location_id"]==site and x["kind"]=="entrance"),None)
        row=geo.get(rid)
        if not a or not row:
            continue
        target=c.b([v/100 for v in a["ue_cm"]])
        ring=row.get("axes",row["edge"])[0]
        if "axes" not in row:
            # Merge the redundant surveyed samples on a straight wall, keeping its end coordinates.
            def straight(a,b,d):
                u=Vector((b[0]-a[0],b[1]-a[1]))
                v=Vector((d[0]-b[0],d[1]-b[1]))
                return u.length and v.length and abs(u.normalized().cross(v.normalized()))<.007
            clean=[ring[0]]
            for i,p in enumerate(ring[1:-1],1):
                if not straight(clean[-1],p,ring[i+1]):
                    clean.append(p)
            ring=[*clean,ring[0]]
        fit=face_fit(ring,target)
        if not fit:
            continue
        _,p,t,w=fit
        p.z=max(p.z,target.z-.05)
        result.append((site,rid,text,material,kind,p,t,w))
    return result


def make_public(g,offset,front):
    place,rid,text,material,kind,point,t,w=front
    p=Panel(g,kind,point-offset,t)
    if kind=="School":
        width=min(5.1,w*.62)
        box(p,0,.19,2.46,width+.20,.31,.36,material)
        c.u.label(g,kind,text,p.point(0,.35,2.46),p.n,width*.94,"ShopLetters")
        box(p,0,.35,.08,width*.69,.60,.19,"Paving")
    else:
        width=min(4.01,w*.74)
        box(p,0,.177,2.38,width,.31,.38,material)
        c.u.label(g,kind,text,p.point(0,.342,2.39),p.n,width*.86,"ShopLetters")
        for s in (-1,1):
            q=Panel(g,kind,p.point(s*width*.249,.116,1.32),t)
            glazing(q,width*.453,1.50,"FrameDark","GlassDarkBlue",0)
            for h in (.99,1.23,1.47):
                box(p,s*width*.248,.268,h,width*.364,.020,.030,"FrameBrown")
        box(p,0,.28,2.13,width,.58,.087,"ShopFabric")
        box(p,0,.25,.13,width,.45,.26,"Paving")


def build(plan, output):
    c.u.start()
    c.u.original.material=wall_material
    scene=bpy.context.scene
    scene["origin_en_bpv_m"]=c.ORIGIN
    output.mkdir(parents=True,exist_ok=True)
    tiles=defaultdict(list)
    exclusions={row["id"] for row in c.read(c.ROOT/"Assets/Source/LivingWorld/Architecture/site.json")["buildings"]}
    by_id={}
    for row in plan["buildings"]:
        if row["detail_asset"] or row["id"] in exclusions or polygon_area(row["axes"][0])<25:
            continue
        outer=row["axes"][0][:-1]
        x=float(np.mean([p[0] for p in outer]))
        y=float(np.mean([p[1] for p in outer]))
        if not(160<x<1880 and 160<y<1856):
            continue
        nearest,dist=min(((k,((x-e)**2+(y-s)**2)**.5/r) for k,(e,s,r) in DISTRICTS.items()),key=lambda t:t[1])
        density="near" if dist<.80 else "local" if dist<1.27 else "outer"
        tiles[(int(x//192),int(y//192))].append((row,nearest,density))
    public=public_fronts(plan)
    pub_tiles=defaultdict(list)
    for entry in public:
        point=entry[-3]
        pub_tiles[(int(point.x//192),int(-point.y//192))].append(entry)
    objects=[]
    stats=[]
    for cell in sorted(set(tiles)|set(pub_tiles)):
        xx,yy=cell
        offset=Vector((xx*192,-yy*192,0))
        token=f"Facade_{xx:02}_{yy:02}"
        levels=[]
        ids=[]
        for lod in (0,1):
            ge=c.u.Geometry()
            for row,nearest,density in tiles[cell]:
                key=row["id"]
                sd=stable(key)
                if facade(ge,row,offset,sd,lod,density=="near") and not lod:
                    ids.append(key)
                    by_id[key]={"ruian_id":row["ruian_id"],"district":nearest,"detail":density,
                      "wall":STYLES[sd%len(STYLES)][0],"roof":STYLES[sd%len(STYLES)][2],
                      "appearance":"approximation","original_frames":row["centre"]}
            if not lod:
                for front in pub_tiles[cell]:
                    make_public(ge,offset,front)
            parts=ge.build()
            if not parts:
                continue
            layer=c.collection(f"{token}_LOD{lod}")
            file=f"{token}_LOD{lod}.fbx"
            for obj in parts:
                c.collect(obj,layer)
                obj.name=f"{token}_{obj.name.split('.')[0]}_L{lod}"
                obj["v07"]=True
            c.u.export(output/file,parts)
            levels.append({"file":file,"lod":lod,"triangles":c.face_count(parts),
                           "mesh_count":len(parts),"collection":layer.name})
            for obj in parts:
                obj.location=offset
            layer.hide_render=layer.hide_viewport=bool(lod)
            objects.extend(parts)
        if levels:
            stats.append({"tile":token,"anchor_ue_cm":c.ue(offset),"lods":levels,"buildings":ids})
    scene["v07_scope"]="facade only"
    c.u.save(output/"Streetscape.blend")
    c.dump(output/"facades.json",{"origin_en_bpv_m":c.ORIGIN,
           "tiles":stats,"buildings":by_id,
           "public":[{"location":x[0],"ruian_id":x[1],"label":x[2],"appearance":"approximation",
                      "anchor_ue_cm":c.ue(x[-3])} for x in public]})
    print("V07 facades",len(by_id),"buildings",len(stats),"tiles",len(public),"public fronts",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan",type=Path,default=c.ROOT/"Saved/CompleteWorld/plan.json")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    build(c.read(args.plan),c.ART/"Facades")


if __name__=="__main__":
    main()
