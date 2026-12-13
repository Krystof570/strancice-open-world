"""Model and export small living-world props at their real-world sizes."""
import argparse
import json
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u
from build_transit import collect, stats
from review_cars import load_fbx, read_bounds, extent_error

ROOT=u.OUT/"Props"


def round_outline(x,y,z,rx,ry,r,n):
    pts=[]
    for i,(dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t=tau*(i+j/n)/4
            pts.append((x+dx*(rx-r)+r*cos(t),y+dy*(ry-r)+r*sin(t),z))
    return pts


def rounded(g,part,center,size,r,mat,n):
    x,y,z=center
    sx,sy,sz=size
    bevel=min(r*.22,sz*.25)
    slices=[round_outline(x,y,z+h,sx*.5-c,sy*.5-c,r-c,n) for h,c in
            ((-sz*.5,bevel),(-sz*.5+bevel,0),(sz*.5-bevel,0),(sz*.5,bevel))]
    u.strip(g,part,[p+[p[0]] for p in slices],mat,reverse=True)
    g.face(part,slices[0][::-1],mat)
    g.face(part,slices[-1],mat)


def tire(g,part,x,r,w,lod,mountain):
    n=(64,40,26)[lod]
    edges=((-.50,.92),(-.39,.979),(-.21,1),(.21,1),(.39,.979),(.50,.92),(.42,.91),(-.42,.91),(-.50,.92))
    rings=[[(x+r*rr*cos(tau*i/n),w*y,r+r*rr*sin(tau*i/n)) for i in range(n+1)] for y,rr in edges]
    u.strip(g,part,rings,"Tire")
    rims=[[(x+(r-a)*cos(tau*i/n),w*y,r+(r-a)*sin(tau*i/n)) for i in range(n+1)]
          for a,y in ((.058,-.26),(.024,-.40),(.024,.40),(.058,.26),(.058,-.26))]
    u.strip(g,part,rims,"Aluminum")
    g.pipe(part,(x,-.053,r),(x,.053,r),.025,"Trim",n//2)
    if lod!=2:
        for i in range((28,16)[lod]):
            a=tau*i/(28,16)[lod]
            y=.033 if i%2 else -.033
            g.pipe(part,(x,y,r),(x+(r-.046)*cos(a),0,r+(r-.046)*sin(a)),.0016,"Aluminum",5)
    if mountain and not lod:
        for i in range(50):
            angle=tau*i/50
            for sign in (-1,1):
                a=angle+sign*.025
                g.pipe(part,(x+r*.984*cos(a),sign*w*.33,r+r*.984*sin(a)),
                           (x+r*1.013*cos(a),sign*w*.33,r+r*1.013*sin(a)),.0135,"Tire",6)


def bike(g,model,lod):
    mountain=model=="Mountain_Bike"
    r=.369 if mountain else .342
    rear,front=-.54,.59
    wheel_w=.067 if mountain else .044
    for part,x in (("RearWheel",rear),("FrontWheel",front)):
        tire(g,part,x,r,wheel_w,lod,mountain)
    frame=(("crank",0,.329),("seat",-.19,.826),("steering",.362,.873),("fork",.407,.711))
    point={n:(x,0,h) for n,x,h in frame}
    point["axle"]=(rear,0,r)
    width=.038 if mountain else .029
    pairs=[("crank","seat"),("crank","fork"),("steering","fork"),("crank","axle"),("seat","axle")]
    if mountain: pairs.append(("seat","steering"))
    for a,b in pairs:
        g.pipe("Frame",point[a],point[b],width if "axle" not in (a,b) else width*.58,"PaintBlue",16 if not lod else 9)
    if not mountain:
        g.pipe("Frame",(-.10,0,.49),(.35,0,.797),.022,"PaintBlue",12)
    g.pipe("Frame",point["seat"],(-.23,0,1.027),.0155,"Aluminum",14)
    u.capsule(g,"Frame",(-.211,0,1.038),(.288,.167,.044),"Leather",18 if not lod else 10)
    pivot=point["steering"]
    g.pipe("Steering",point["fork"],(.342,0,.936),.018,"PaintBlue",14)
    for s in (-1,1):
        g.pipe("Steering",(.40,s*.038,.741),(front,s*.053,r),.015,"Aluminum",14)
        g.pipe("Steering",(.431,s*.038,.667),(front,s*.053,r),.021,"Trim",14)
        g.pipe("Steering",(.342,0,.936),(.343,s*.275,1.014),.012,"Aluminum",12)
        g.pipe("Steering",(.343,s*.239,1.004),(.333,s*.341,1.019),.016,"Leather",12)
    g.pipe("Crank",(0,-.077,.329),(0,.077,.329),.019,"Aluminum",13)
    for sign in (-1,1):
        g.pipe("Crank",(0,sign*.074,.329),(sign*.127,sign*.091,.335),.013,"Aluminum",12)
        g.box("Crank",(sign*.127,sign*.127,.335),(.107,.074,.023),"Trim")
    g.pipe("Frame",(0,-.067,.329),(0,-.073,.329),.082,"Trim",24)
    if lod<2:
        g.pipe("Frame",(-.008,-.074,.391),(rear,-.059,r+.033),.006,"BrakeDisc",9)
        g.pipe("Frame",(-.008,-.074,.267),(rear,-.059,r-.029),.006,"BrakeDisc",9)
        if mountain: g.pipe("Frame",(-.166,0,.697),(.045,0,.435),.025,"BrakeDisc",16)
        else:
            for s in (-1,1):
                g.pipe("Frame",(rear-.143,s*.084,.766),(rear+.231,s*.084,.766),.008,"Trim",10)
                g.pipe("Frame",(rear+.001,s*.050,.362),(rear-.116,s*.084,.765),.007,"Trim",10)
                g.pipe("Frame",(rear+.171,s*.084,.766),(-.203,s*.023,.806),.007,"Trim",9)
            for x in (rear-.137,rear-.030,rear+.08,rear+.22):
                g.pipe("Frame",(x,-.084,.766),(x,.084,.766),.007,"Trim",10)
            for x in (front,rear):
                n=24 if lod==0 else 12
                rings=[[(x+(r+.025+q)*cos(.22+2.5*i/n),y,r+(r+.025+q)*sin(.22+2.5*i/n))
                        for i in range(n+1)] for q,y in ((0,-.032),(.010,0),(0,.032))]
                u.strip(g,"Steering" if x==front else "Frame",rings,"Trim")
            rounded(g,"Steering",(.444,0,.850),(.086,.073,.054),.019,"Trim",4)
            g.pipe("Steering",(.482,0,.850),(.489,0,.850),.023,"Headlight",16)
            g.box("Frame",(rear-.151,0,.742),(.037,.095,.045),"Taillight")
    return {"RearWheel":(rear,0,r),"FrontWheel":(front,0,r),"Steering":pivot,"Crank":point["crank"]}


def backpack(g,lod):
    n=(24,16,10)[lod]
    u.capsule(g,"Bag",(0,0,.232),(.208,.346,.464),"Fabric",n)
    u.capsule(g,"Bag",(.094,0,.145),(.107,.290,.214),"FabricTrim",n)
    for s in (-1,1):
        path=[(-.072,s*.097,.416),(-.164,s*.112,.309),(-.162,s*.127,.173),(-.083,s*.121,.068)]
        for a,b in zip(path,path[1:]): g.beam("Straps",a,b,.052,.025,"Leather")
        if lod<2:
            g.box("Straps",(-.117,s*.124,.129),(.032,.068,.036),"Trim")
            g.pipe("Bag",(.139,s*.097,.232),(.139,s*.11,.234),.008,"Aluminum",12)
    if not lod:
        curve=[(.134+.020*sin(tau*i/40),-.124+.248*i/20,.218+.023*sin(tau*i/40)) for i in range(21)]
        for a,b in zip(curve,curve[1:]): g.pipe("Bag",a,b,.0038,"Trim",6)
    return {}


def phone(g,lod):
    n=(7,5,3)[lod]
    rounded(g,"Handset",(0,0,.005),(.155,.074,.010),.010,"Aluminum",n)
    rounded(g,"Handset",(0,0,.010),(.149,.067,.0028),.007,"Display",n)
    rounded(g,"Handset",(-.058,0,.0116),(.009,.031,.0004),.004,"Trim",n)
    rounded(g,"Handset",(.062,.020,-.00015),(.030,.029,.003),.005,"Trim",n)
    for x,y in ((.057,.015),(.068,.022)):
        g.pipe("Handset",(x,y,-.002),(x,y,-.0012),.0045,"GlassDark",n*3)
    if lod<2: g.box("Handset",(.026,.037,.006),(.029,.0026,.0032),"Trim")
    return {}


def accessory(g,lod):
    n=(6,4,3)[lod]
    rounded(g,"KeyFob",(.0,.0,.007),(.072,.037,.014),.010,"Trim",n)
    g.box("KeyFob",(-.006,0,.0145),(.018,.012,.002),"FabricTrim")
    g.box("Key",(.039,0,.004),(.035,.015,.006),"Aluminum")
    if lod<2:
        for i in range(3): g.box("Key",(.044+i*.005,.008,.004),(.002,.003,.006),"Aluminum")
    return {}


PROPS={"City_Bike":bike,"Mountain_Bike":bike,"School_Backpack":backpack,"Mobile_Phone":phone,"Car_Key":accessory}
VIEWS={"City_Bike":((1.85,-2.61,1.3),(0,0,.55),54),"Mountain_Bike":((1.97,-2.58,1.5),(0,0,.55),54),
       "School_Backpack":((.72,-.63,.66),(0,0,.231),48),"Mobile_Phone":((.175,-.123,.207),(0,0,.006),50),
       "Car_Key":((.124,-.124,.145),(.014,0,.006),59)}


def build(name):
    u.start("yellow" if name=="Mountain_Bike" else "ink")
    path=ROOT/name
    path.mkdir(parents=True,exist_ok=True)
    levels=[]
    for lod in range(3):
        g=u.Geometry()
        pivots=bike(g,name,lod) if name.endswith("_Bike") else PROPS[name](g,lod)
        objs=g.build()
        for o in objs:
            position=Vector(pivots.get(o.name,(0,0,0)))
            for v in o.data.vertices:
                v.co-=position
            o.location=position
        col=collect(objs,f"LOD{lod}")
        bpy.context.view_layer.update()
        f=f"SM_{name}_LOD{lod}.fbx"
        u.export(path/f,objs)
        levels.append(dict(lod=lod,file=f,bounds_m=read_bounds(objs),triangles=stats(objs),parts=len(objs)))
        for o in objs:o.name+=f".LOD{lod}"
        col.hide_render=col.hide_viewport=lod>0
    u.stage(1.7,[("Asset",*VIEWS[name])])
    u.save(path/(name+".blend"))
    (path/"asset.json").write_text(json.dumps(dict(id=name,origin="floor or contact plane",
                pivot_blender_m=pivots,lods=levels,axes="+X forward,+Y left,+Z up"),indent=2)+"\n")
    print("BUILT",name,[l["triangles"] for l in levels],flush=True)


def verify(name):
    path=ROOT/name
    data=json.loads((path/"asset.json").read_text())
    for lod in data["lods"]:
        objects={o.name:o for o in load_fbx(path/lod["file"]) if o.type=="MESH"}
        assert len(objects)==lod["parts"] and all(o.data.uv_layers for o in objects.values()), (name,lod)
        for part,pivot in data["pivot_blender_m"].items():
            assert (objects[part].location-Vector(pivot)).length<.0002,(part,objects[part].location)
        lod["reimport_triangles"]=sum(len(o.data.polygons) for o in objects.values())
        assert lod["reimport_triangles"]==lod["triangles"],(name,lod)
        lod["bounds_delta_m"]=extent_error(read_bounds(list(objects.values())),lod["bounds_m"])
        assert lod["bounds_delta_m"]<.0002,(name,lod)
    (path/"verification.json").write_text(json.dumps({"blender":bpy.app.version_string,"reimported":data["lods"]},indent=2)+"\n")
    print("PASS",name,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models",nargs="*",choices=PROPS,default=list(PROPS))
    parser.add_argument("--verify",action="store_true")
    parser.add_argument("--render",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for name in args.models:
        if args.verify:
            verify(name)
        elif args.render:
            bpy.ops.wm.open_mainfile(filepath=str(ROOT/name/(name+".blend")))
            bpy.context.scene.cycles.samples=32
            u.render("Asset",u.OUT/"Previews"/f"Prop_{name}.jpg")
        else:
            build(name)


if __name__=="__main__":
    main()
