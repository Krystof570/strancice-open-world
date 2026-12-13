"""Build modular residential details and RÚIAN-anchored façade overlays."""
import argparse
import hashlib
import json
from math import ceil, cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from build_transit import collect, stats
from review_cars import extent_error, load_fbx, read_bounds

OUT=u.OUT/"Architecture"
Z=Vector((0,0,1))
IDS=("14546485_0","25532529_0","90286821_0","14546302_0","92100155_0","26753111_0")
CONTRACT={"origin_en_bpv_m":[475997,5533933,425],"horizontal_epsg":25833,"vertical_epsg":8357}
CLAUDE="9762a549c536f128c72c803f1f8e0532b69e747e"


def finishes():
    u.FINISH.update({
        "WindowWhite":("#dedad0",.53,0,"Polymer",0),
        "WindowOak":("#604c39",.37,.03,"Polymer",0),
        "FacadeGlass":("#52727c",.18,.25,None,.38),
        "GlassEdge":("#2f414b",.45,0,None,0),
        "Plinth":("#807770",.82,0,"Polymer",0),
        "RainZinc":("#757f85",.40,.77,None,0),
        "RoofCeramic":("#834235",.67,.02,"Polymer",0),
        "ChimneyBrick":("#84503d",.80,0,"Polymer",0),
        "FencingIron":("#323c35",.59,.48,None,0),
        "Larch":("#886444",.70,0,"Polymer",0),
        "Paving":("#a69d8c",.85,0,"Polymer",0),
        "GardenGreen":("#385b32",.83,0,None,0),
        "SoilInset":("#59493d",.92,0,None,0),
    })


class Panel:
    def __init__(self, g, part, p, tangent=(1,0,0)):
        self.g,self.id,self.p=g,part,Vector(p)
        self.t=Vector(tangent).normalized()
        self.n=Vector((-self.t.y,self.t.x,0))

    def point(self,x,y,z):
        return self.p+self.t*x+self.n*y+Z*z

    def box(self,x,y,z,w,d,h,mat):
        self.g.box(self.id,self.point(x,y,z),(w,d,h),mat,self.t)

    def bar(self,a,b,w,mat,sides=8):
        self.g.pipe(self.id,self.point(*a),self.point(*b),w,mat,sides)


def window(p,width=1.36,height=1.30,mat="WindowWhite",lod=0):
    p.box(0,.012,0,width+.20,.044,height+.19,"Plinth")
    p.box(0,.039,0,width,.044,height,"GlassEdge")
    p.box(0,.060,0,width-.11,.016,height-.10,"FacadeGlass")
    for s in (-1,1):
        p.box(s*(width*.5-.028),.077,0,.056,.075,height,mat)
        p.box(0,.077,s*(height*.5-.028),width-.11,.075,.056,mat)
    p.box(0,.081,0,.050,.070,height-.11,mat)
    p.box(0,.083,-height*.5-.075,width+.21,.26,.059,"Paving")
    if not lod:
        p.box(.065,.092,-.002,.092,.03,.021,"RainZinc")


def door(p,width=1.05,height=2.12,lod=0):
    p.box(0,.032,height*.5,width+.15,.048,height+.10,"Plinth")
    p.box(0,.074,height*.5,width,.068,height,"WindowOak")
    for side in (-1,1):
        p.box(side*width*.46,.127,height*.5,.073,.054,height,"WindowWhite")
    p.box(0,.125,height-.028,width,.048,.062,"WindowWhite")
    p.box(0,.117,height*.76,width*.63,.023,height*.19,"FacadeGlass")
    p.box(0,.167,-.018,width+.21,.38,.103,"Paving")
    p.box(width*.34,.132,1.04,.113,.095,.032,"RainZinc")
    if not lod:
        for i in range(4):
            p.box((i-1.5)*width*.151,.115,.61,.006,.02,.78,"Larch")


def gutter(p,width,drop=2.75,lod=0):
    for x in (-width*.5,width*.5):
        p.box(x*.94,.092,-.010,.041,.045,.099,"RainZinc")
    for a,b,y,z in ((-width*.5,width*.5,.152,-.036),(-width*.5,width*.5,.108,-.009),
                     (-width*.5,width*.5,.193,-.012)):
        p.bar((a,y,z),(b,y,z),.024,"RainZinc",10 if not lod else 6)
    x=width*.43
    p.bar((x,.151,-.025),(x,.110,-.24),.036,"RainZinc")
    p.bar((x,.105,-.235),(x,.105,-drop+.12),.036,"RainZinc",12 if not lod else 7)
    p.bar((x,.105,-drop+.12),(x,.202,-drop+.026),.036,"RainZinc")
    for z in (-.41,-drop+.27):
        p.box(x,.042,z,.074,.115,.038,"RainZinc")


def roof(p,width=2.9,depth=1.35,lod=0):
    rows,cols=(5,8) if lod==0 else (2,4)
    for row in range(rows):
        for j in range(cols):
            x=(j+.5)/cols*width-width*.5
            y=(row+.5)/rows*depth-depth*.5
            p.box(x,y,.04+row*.014,width/cols*.986,depth/rows*1.05,.079,"RoofCeramic")
    p.box(0,0,-.045,width,depth,.08,"Larch")


def chimney(p,lod=0):
    p.box(0,0,.45,.61,.49,.93,"ChimneyBrick")
    p.box(0,0,.88,.68,.55,.084,"Paving")
    p.box(0,0,.942,.41,.30,.083,"RainZinc")
    if not lod:
        for i in range(7):
            p.box(0,.248,.18+i*.102,.613,.008,.009,"Plinth")


def balcony(p,width=2.45,depth=.82,lod=0):
    p.box(0,depth*.5,.028,width,depth,.126,"Paving")
    points=[(-width*.5,0),(-width*.5,depth),(width*.5,depth),(width*.5,0)]
    for a,b in zip(points,points[1:]):
        p.bar((*a,1.03),(*b,1.03),.029,"FencingIron")
        count=max(1,ceil((Vector(b)-Vector(a)).length/(.20 if not lod else .40)))
        for i in range(count):
            x,y=Vector(a).lerp(Vector(b),i/count)
            p.bar((x,y,.08),(x,y,1.03),.016,"FencingIron",6)


def fence(p,width=2.55,lod=0):
    for x in (-width*.5,width*.5):
        p.box(x,0,.475,.095,.107,1.06,"FencingIron")
    for z in (.214,.73):
        p.box(0,0,z,width,.055,.045,"FencingIron")
    count=18 if not lod else 9
    for i in range(count):
        x=width*((i+.5)/count-.5)
        p.box(x,.023,.47,.074,.035,.78,"Larch")


def drive(p,width=2.82,depth=2.89,lod=0):
    n,m=(8,13) if not lod else (3,5)
    for i in range(n):
        for j in range(m):
            p.box(width*((i+.5)/n-.5),depth*((j+.5)/m-.5),.03,width/n*.968,depth/m*.96,.058,"Paving")
    for side in (-1,1):
        p.box(side*(width*.5+.042),0,.031,.087,depth,.077,"Plinth")


def garage(p,width=2.45,lod=0):
    p.box(0,.03,1.075,width+.19,.052,2.24,"Plinth")
    for i in range(7 if not lod else 3):
        div=7 if not lod else 3
        p.box(0,.073,(i+.5)*2.12/div,width,.068,2.07/div,"RainZinc")
    p.box(0,.12,.87,.15,.051,.035,"FencingIron")


def garden(p,lod=0):
    p.box(0,0,.227,.80,.52,.45,"Larch")
    p.box(0,0,.46,.74,.46,.038,"SoilInset")
    for i in range(7 if not lod else 4):
        x=(i%4-.5*(min(4,7)-1))*.13
        y=(i//4-.5)*.24
        u.capsule(p.g,p.id,p.point(x,y,.565),(.24,.23,.27),"GardenGreen",12 if not lod else 7)


MODULES={"Window":window,"EntryDoor":door,"Gutter":gutter,"RoofTiles":roof,"Chimney":chimney,"Balcony":balcony,
         "Fence":fence,"DrivePaving":drive,"GarageDoor":garage,"Planter":garden}


def record_export(path,objects):
    u.export(path,objects)
    return {"file":path.name,"objects":len(objects),"triangles":stats(objects),"bounds_m":read_bounds(objects)}


def kit():
    u.start()
    finishes()
    models=[]
    for level in range(2):
        meshes=[]
        collection=bpy.data.collections.new(f"LOD{level}")
        bpy.context.scene.collection.children.link(collection)
        for i,(name,model) in enumerate(MODULES.items()):
            g=u.Geometry()
            pane=Panel(g,name,(0,0,0))
            if name=="Gutter":
                model(pane,2.75,lod=level)
            else:
                model(pane,lod=level)
            objects=g.build()
            assert len(objects)==1,name
            obj=objects[0]
            obj["module_id"]=name
            for old in list(obj.users_collection):
                old.objects.unlink(obj)
            collection.objects.link(obj)
            meshes.append(obj)
        bpy.context.view_layer.update()
        models.append(record_export(OUT/f"Facade_Kit_LOD{level}.fbx",meshes))
        for i,obj in enumerate(meshes):
            obj.name+=f"_LOD{level}"
            obj.location=((i%5)*3.34,(i//5)*3.9,3.05 if obj["module_id"]=="Gutter" else 0)
        collection.hide_render=collection.hide_viewport=level>0
    u.stage(13,[("Kit",(18.4,18.3,12.5),(6.6,2.,.84),45)])
    bsp=bpy.data.objects["Kit"].data
    bsp.lens=40
    u.save(OUT/"Facade_Kit.blend")
    return {"modules":list(MODULES),"units":"m","lods":models,
            "note":"Modules in FBX share a zero origin. Import them as separate objects. The native scene has display offsets."}


def world_point(v):
    return Vector((v[0],-v[1],v[2]))


def wall_height(record,x,y):
    profile=record["profile"]
    if not profile:
        return record["eaves"]
    cx,cy,dx,dy,extent,rise=profile
    return record["eaves"]+max(0,1-abs((x-cx)*dx+(-y-cy)*dy)/extent)*rise


def fixed_building(record):
    g=u.Geometry()
    origin=world_point(record["axes"][0][0])
    jobs=[]
    lengthiest=0
    all_panes=[]
    block=record["id"]
    for row in record["axes"]:
        for aa,bb in zip(row,row[1:]):
            a,b=world_point(aa),world_point(bb)
            edge=(b-a)
            flat=Vector((edge.x,edge.y,0))
            if flat.length>=3.3:
                jobs.append((a,b,flat/flat.length))
                lengthiest=max(lengthiest,flat.length)
    for a,b,tangent in jobs:
        width=Vector((b.x-a.x,b.y-a.y)).length
        entry=width>=lengthiest-.002 and width>4.
        bays=max(1,int(width/2.63))
        for bay in range(bays):
            mid=a.lerp(b,(bay+.5)/bays)
            pane_width=min(1.43,width/bays*.67)
            first=record["eaves"]-2.56*max(0,record["storeys"]-1)-1.51
            for level in range(record["storeys"]):
                h=first+2.56*level
                if h-mid.z<.67 or h+.78>wall_height(record,mid.x,mid.y):
                    continue
                pos=Vector((mid.x,mid.y,h))-origin
                if entry and bay==0 and level==0:
                    if mid.z+2.28<record["eaves"]:
                        door(Panel(g,"EntryDoor",mid-origin,tangent))
                    continue
                panel=Panel(g,"Windows",pos,tangent)
                frame="WindowOak" if int(block[0])+int(block[1])+int(block[2]) in (6,13) else "WindowWhite"
                window(panel,width=pane_width,mat=frame)
                all_panes.append((pos,tangent,pane_width,level))
        # The roof eaves stay at their recorded profile. Only add thin edge trim.
        h0,h1=wall_height(record,a.x,a.y),wall_height(record,b.x,b.y)
        mid=a.lerp(b,.5)
        hc=wall_height(record,mid.x,mid.y)
        if max(h0,h1,hc)-min(h0,h1,hc)<.15 and hc<record["eaves"]+.17:
            eave=Vector((mid.x,mid.y,hc-.032))
            drainage=Panel(g,"Rainware",eave-origin,tangent)
            gutter(drainage,width,max(1.4,eave.z-(b.z*.93+a.z*.07)-.07))
        floor_height=.30
        for i in range(ceil(width/.75)):
            n=ceil(width/.75)
            frac0,frac1=i/n,(i+1)/n
            start,end=a.lerp(b,frac0),a.lerp(b,frac1)
            spot=start.lerp(end,.5)-origin
            plinth=Panel(g,"Plinth",spot,tangent)
            plinth.box(0,.025,.09,width/n+.005,.051,floor_height,"Plinth")
    if record["roof"]:
        triangle=max(record["roof"],key=lambda tri: (Vector(tri[1])-Vector(tri[0])).cross(Vector(tri[2])-Vector(tri[0])).length)
        x,y,z=sum((Vector(p) for p in triangle),Vector())/3
        anchor=Vector((x,-y,record["eaves"]+z-.10))-origin
        chimney(Panel(g,"Chimney",anchor))
    if block=="26753111_0":
        for pos,tangent,width,level in all_panes:
            if level==1:
                balcony(Panel(g,"Balcony",pos-Z*.73,tangent),2.02,.58)
                break
    objects=g.build()
    for obj in objects:
        obj.name=f"RU_{block}_{obj.name}"
        obj["ruian_id"]=record["ruian_id"]
        obj["appearance"]="approximation"
    return origin,objects


def overlays(site):
    u.start()
    finishes()
    bpy.context.scene["origin_en_bpv_m"]=CONTRACT["origin_en_bpv_m"]
    entries=[]
    for record in site["buildings"]:
        root,objects=fixed_building(record)
        collect(objects,record["id"])
        bpy.context.view_layer.update()
        report=record_export(OUT/f"Facade_{record['id']}.fbx",objects)
        for obj in objects:
            obj.location=root
        entries.append({"ruian_id":record["ruian_id"],"id":record["id"],
            "anchor_ue_cm":[round(t*100,4) for t in (root.x,-root.y,root.z)],
            "appearance":"approximation","mesh_roles":[o.name for o in objects],**report})
    u.save(OUT/"Facade_Overrides.blend")
    return entries


def pin_site(plan,spawns):
    raw=Path(plan).read_bytes()
    base=json.loads(raw)
    assert all(base["geo"][k]==v for k,v in CONTRACT.items())
    data={"coordinates":CONTRACT,"plan_sha256":hashlib.sha256(raw).hexdigest(),
          "claude_reference_commit":CLAUDE,"buildings":[],"cameras":[]}
    rows={r["id"]:r for r in base["buildings"]}
    for identifier in IDS:
        r=rows[identifier]
        assert not r["detail_asset"] and r["axes"]
        data["buildings"].append({k:r[k] for k in ("id","ruian_id","axes","eaves","profile","roof","storeys")})
    for s in json.loads(Path(spawns).read_text())["spawns"][:2]:
        angle=radians(s["yaw_ue_deg"])
        x,y,z=s["blender_m"]
        data["cameras"].append({"id":s["id"],"eye":s["camera"]["blender_m"],"lens_mm":22,
                                "target":[x+6*cos(angle),y-6*sin(angle),z+1.2]})
    (OUT/"site.json").write_text(json.dumps(data,indent=2)+"\n")


def verify():
    manifest=json.loads((OUT/"facades.json").read_text())
    for item in [*manifest["kit"]["lods"],*manifest["overlays"]]:
        objects=[o for o in load_fbx(OUT/item["file"]) if o.type=="MESH"]
        assert len(objects)==item["objects"] and all(o.data.uv_layers for o in objects),item["file"]
        actual=sum(len(o.data.polygons) for o in objects)
        assert abs(actual-item["triangles"])<=max(5,int(actual*.002)),(item["file"],actual,item["triangles"])
        item["reimport_bbox_delta_m"]=extent_error(item["bounds_m"],read_bounds(objects))
        assert item["reimport_bbox_delta_m"]<.00005,item
    manifest["blender_reimport"]=bpy.app.version_string
    (OUT/"facades.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("PASS 8 facade FBX reimports",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin",nargs=2,metavar=("PLAN","SPAWNS"))
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    OUT.mkdir(exist_ok=True)
    if args.verify:
        verify()
        return
    if args.pin:
        pin_site(*args.pin)
    site=json.loads((OUT/"site.json").read_text())
    catalogue={"geo_reference":CONTRACT,"kit":kit(),"overlays":overlays(site)}
    (OUT/"facades.json").write_text(json.dumps(catalogue,indent=2)+"\n")


if __name__=="__main__":
    main()
