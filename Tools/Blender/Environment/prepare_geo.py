"""Use the Codex surface TIN and published geodata to prepare collision-free art."""
import argparse
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from math import atan2, cos, degrees, floor, hypot, pi, sin
from pathlib import Path
from PIL import Image
import random
import sqlite3

import numpy as np
from shapely import constrained_delaunay_triangles, contains_xy, from_wkb
from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[3]
ORIGIN = (475997., 5533933., 425.)
CRS = {"type":"name","properties":{"name":"urn:ogc:def:crs:EPSG::25833"}}
ROAD_ORIGIN = (900., 924., -12.)
RAIL_ORIGIN = (900., 863., 0.)
RAIL_XY = box(798, 835, 1019, 889)
STATION_XY = (881., 882.)
LANDMARKS = {"14544661","14544679","14545942","14548020","26715023","26715031","27498506"}
CROSSINGS = {"303785830","451696426","3792545605","3792545619","11014597983","13902349882"}
TYPE_RULES = [
    "Starsi_Sedlova", "Mestsky_Sedlovy", "Mansarda", "Prizemni_Valba",
    "Patrova_Valba", "Polovalba", "Novostavba_Flat", "Vila_Valba",
    "Bytovy_Dum", "Mensich_Blok", "Garaz_Pultova", "Zahradni_Zazemi",
]


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def parts(geom, typ):
    if geom.is_empty:
        return
    if isinstance(geom, typ):
        yield geom
    elif hasattr(geom,"geoms"):
        for member in geom.geoms:
            yield from parts(member,typ)


def get_base(base):
    spec=importlib.util.spec_from_file_location("codex_world_reference",base/"Tools/Unreal/prepare_world.py")
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.GEO=base/"Geo/Processed"
    return mod


def gpkgs(base, table):
    """Fixed whole-table reads. The GIS source remains untouched."""
    sizes={0:0,1:32,2:48,3:48,4:64}
    filename=base/"Geo/Processed/strancice_osm.gpkg"
    if table not in ("public_features","platforms","parking"):
        raise ValueError(table)
    with sqlite3.connect(f"{filename.resolve().as_uri()}?mode=ro",uri=True) as db:
        db.row_factory=sqlite3.Row
        for row in db.execute(f"select * from {table} where detail=1 order by fid"):
            it=dict(row)
            blob=it.pop("geom")
            shape=from_wkb(blob[8+sizes[(blob[3]>>1)&7]:])
            yield affine_transform(shape,[1,0,0,-1,-ORIGIN[0],ORIGIN[1]]),it


def en(e,n):
    return (e-ORIGIN[0],ORIGIN[1]-n)


def world(shape):
    return affine_transform(shape,[1,0,0,-1,ORIGIN[0],ORIGIN[1]])


def feature(shape, **properties):
    return {"type":"Feature","geometry":mapping(world(shape)),"properties":properties}


def orient_at(line, d):
    a=line.interpolate(max(0,d-.8));b=line.interpolate(min(line.length,d+.8))
    if a.distance(b) < .02:
        raise ValueError("Degenerate direction")
    return degrees(atan2(b.y-a.y,b.x-a.x))


def rect(c,length,width,deg):
    return translate(rotate(box(-length/2,-width/2,length/2,width/2),deg,origin=(0,0)),c.x,c.y)


class RoadTIN:
    def __init__(self, path):
        records={r["name"]:r for r in load(path/"world_import.json")["meshes"]}
        self.shapes=defaultdict(list)
        self.pts=defaultdict(list)
        for ln in (path/"road_meshes.jsonl").open(encoding="utf-8"):
            row=json.loads(ln);meta=records[row["name"]];kind=meta["kind"]
            if kind not in {"Asphalt","Setts","Walk","Curb"}:
                continue
            x0,y0,_=[v/100 for v in meta["origin_cm"]]
            v=[(a+x0,b+y0,c) for a,b,c in row["vertices"]]
            for f in row["faces"]:
                if len(f)!=3:
                    continue
                xyz=[v[i] for i in f]
                poly=Polygon([p[:2] for p in xyz])
                if poly.area>1e-8:
                    self.pts[kind].append(xyz);self.shapes[kind].append(poly)
        self.trees={k:STRtree(v) for k,v in self.shapes.items()}

    @staticmethod
    def z(x, y, xyz):
        (ax,ay,az),(bx,by,bz),(cx,cy,cz)=xyz
        det=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        t=((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/det
        s=((bx-ax)*(y-ay)-(x-ax)*(by-ay))/det
        return az+t*(bz-az)+s*(cz-az)

    def cut(self, shape, kinds, lift):
        ret=[]
        for kind in kinds:
            for j in self.trees[kind].query(shape,predicate="intersects"):
                common=shape.intersection(self.shapes[kind][j])
                for fragment in parts(common,Polygon):
                    for tri in parts(constrained_delaunay_triangles(fragment),Polygon):
                        if tri.area < .00004:
                            continue
                        points=list(orient(tri,sign=1.).exterior.coords)[:3]
                        ret.append([(round(x,5),round(y,5),round(self.z(x,y,self.pts[kind][j])+lift,6))
                                    for x,y in points])
        return ret

    def spot(self, point, kind="Asphalt"):
        for j in self.trees[kind].query(point,predicate="intersects"):
            return self.z(point.x,point.y,self.pts[kind][j])
        return None


def road_features(base, mod, terrain, lines, physical, tin, route, buildings):
    driving=physical["Asphalt"].union(physical["Setts"])
    ref=[]
    layers=defaultdict(list)
    byroad=[r for r in lines if r["kind"]=="roads" and r["osm"].get("highway") in
            {"residential","tertiary","service","living_street","pedestrian"}]
    detailed=[]
    occupied=[]
    for p,item in gpkgs(base,"public_features"):
        if item["osm_id"] not in CROSSINGS or p.distance(route)>43:
            continue
        r=min(byroad,key=lambda r:r["line"].distance(p))
        if p.distance(r["line"])>2.7:
            continue
        dist=r["line"].project(p);center=r["line"].interpolate(dist)
        a=orient_at(r["line"],dist)
        road_width=mod.width(r["osm"])
        width=min(road_width-.48,6.6)
        for j in range(ceil_div(width,.86)):
            off=(j-(ceil_div(width,.86)-1)/2)*.86
            c=Point(center.x-sin(a*pi/180)*off,center.y+cos(a*pi/180)*off)
            stripe=rect(c,2.95,.42,a).intersection(driving.buffer(-.095))
            triangles=tin.cut(stripe,["Asphalt","Setts"],.004)
            if triangles:
                layers["ZebraPaint"]+=triangles
                occupied.append(stripe)
        detailed.append(center)
        ref.append(feature(center,kind="crossing",osm_id=item["osm_id"],line_osm_id=r["osm"]["osm_id"],
                           axis_ue_yaw_deg=round(a,2),source="OSM point; stripe metrics read from photo and estimated",
                           license="ODbL-1.0; OSM contributors"))
    for parking, item in gpkgs(base,"parking"):
        if item["osm_way_id"] not in {"1205963458","1205963457"}:
            continue
        for poly in parts(parking,Polygon):
            rectpoints=list(poly.minimum_rotated_rectangle.exterior.coords)[:4]
            a,b=max(zip(rectpoints,rectpoints[1:]+rectpoints[:1]),key=lambda e:hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
            angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
            long_axis=LineString([a,b])
            center=poly.centroid
            for j in range(-floor(long_axis.length/5),floor(long_axis.length/5)+1):
                u=angle*pi/180
                x=center.x+j*2.52*cos(u);y=center.y+j*2.52*sin(u)
                stripe=rect(Point(x,y),.072,4.7,angle).intersection(poly.buffer(-.26))
                layers["ParkingPaint"]+=tin.cut(stripe,["Asphalt","Setts"],.004)
            ref.append(feature(poly,kind="parking",osm_id=item["osm_way_id"],
                               source="OSM parking outline; stall size and placement visual interpretation",
                               license="ODbL-1.0; OSM contributors"))
    rng=random.Random(8781)
    patches=driving.buffer(-.31).difference(unary_union(occupied).buffer(1.6)).difference(physical["Marking"].buffer(.15))
    placement=[]
    for d in range(8,int(route.length),13):
        p=route.interpolate(d)
        a=orient_at(route,d)
        v=a*pi/180
        off=rng.choice((-1,1))*rng.uniform(.90,1.66)
        center=Point(p.x-sin(v)*off,p.y+cos(v)*off)
        if any(center.distance(q)<4.0 for q in detailed):
            continue
        k=("RepairDark","RepairFaded")[d%2]
        rw=rng.uniform(.36,1.04);rl=rng.uniform(.62,2.02)
        corners=[(-1.,-.92),(.12,-1),(.98,-.84),(1,.18),(.78,.97),(-.32,1),(-1,.80)]
        patch=translate(rotate(Polygon([(x*rl/2,y*rw/2) for x,y in corners]),a,origin=(0,0)),
                        center.x,center.y).intersection(patches)
        if patch.area>.15:
            layers[k]+=tin.cut(patch,["Asphalt"],.0032)
            ref.append(feature(patch,kind="patch",source="procedural candidate; not surveyed",
                               license="original placement recipe; DMR and OSM underlying"))
        if d%3==2:
            points=[]
            for j in range(7):
                t=(j-3)*.29
                wiggle=rng.uniform(-.11,.11)
                points.append((center.x+cos(v)*t-sin(v)*wiggle,center.y+sin(v)*t+cos(v)*wiggle))
            crack=LineString(points).buffer(.015,quad_segs=2).intersection(patches)
            layers["SealedCrack"]+=tin.cut(crack,["Asphalt"],.005)
        if d%5==1:
            for part,radius in [("Road_Manhole",.33),("Road_StormGrate",.26)]:
                q=Point(center.x-cos(v)*(1.8 if part.endswith("Grate") else .82),
                        center.y-sin(v)*(1.8 if part.endswith("Grate") else .82))
                z=tin.spot(q)
                if z is not None and patches.covers(q.buffer(radius+.03)):
                    dz=[]
                    for axis in (0,1):
                        dx=.26 if axis==0 else 0
                        dy=.26 if axis==1 else 0
                        v0=tin.spot(Point(q.x-dx,q.y-dy));v1=tin.spot(Point(q.x+dx,q.y+dy))
                        dz.append((v1-v0)/.52 if v0 is not None and v1 is not None else 0.0)
                    normal=np.array([-dz[0],-dz[1],1.])
                    normal/=np.linalg.norm(normal)
                    placement.append({"asset":part,"source":"candidate, approximate accessory location",
                                      "position_m":[q.x,q.y,z+.006],"yaw_ue_deg":a,"surface_normal_ue":normal.tolist(),
                                      "collision":False})
                    ref.append(feature(q,kind="proposed accessory",asset=part,
                                       source="procedural candidate, no infrastructure survey"))
    for r in byroad:
        if r["osm"].get("osm_id") not in mod.ROUTE:
            continue
        ln=r["line"]
        shape=ln.buffer(mod.width(r["osm"])/2+1.18,quad_segs=5).difference(driving.buffer(.21))
        shape=shape.difference(physical["Walk"].buffer(.12)).difference(buildings.buffer(.31))
        for poly in parts(shape.intersection(route.buffer(8)),Polygon):
            if poly.area<2.1:
                continue
            layers["GrassVerge"]+=drape(terrain,poly,.008,1.0)
    # Sokolská reconstruction: the 2026 reference shows a paver sidewalk under construction.
    # Trace the shown NW edge. Apply only outside the exact existing corridor and walls.
    sidewalk=LineString([en(476814.6,5533015.2),en(476841.5,5533032.0),en(476857.6,5533033.4),
                         en(476879.6,5533033.6),en(476892.5,5533033.6)])
    sidewalk=sidewalk.buffer(.73,cap_style="flat").difference(driving.buffer(.095)).difference(buildings.buffer(.12))
    sidewalk=sidewalk.intersection(terrain.bounds)
    layers["WalkPavers"]+=drape(terrain,sidewalk,.226,.88)
    curbs=sidewalk.boundary.buffer(.061,join_style="mitre").difference(driving.buffer(.028))
    layers["KerbEdge"]+=drape(terrain,curbs,.258,.85)
    ref.append(feature(sidewalk,kind="sidewalk_study",source="orthophoto alignment estimate and Sokolská 2026 photo",
                       integration="visual only; treat as approximate 2026 improvement",
                       license="ČÚZK CC BY 4.0 and referenced Palickap CC BY 4.0 photo"))
    for p in [Point(881.1,908.0),Point(914.9,942.3),Point(929.6,937.2)]:
        area=p.buffer(1.7,cap_style="square").difference(driving.buffer(.07)).difference(buildings.buffer(.05))
        if area.area>1.1:
            layers["DrivewayPavers"]+=drape(terrain,area,.135,.78)
            ref.append(feature(area,kind="candidate driveway",source="proposed apron aligned on terrain; verify in UE"))
    return {"surfaces":layers,"objects":placement,"road_origin_m":ROAD_ORIGIN},ref


def ceil_div(a,b):
    return max(1,int(np.ceil(a/b)))


def drape(terrain,shape,lift,spacing):
    triangles=[]
    for part in parts(shape,Polygon):
        g=part.bounds
        for i in range(floor(g[0]/spacing),int(np.ceil(g[2]/spacing))):
            for j in range(floor(g[1]/spacing),int(np.ceil(g[3]/spacing))):
                cell=box(i*spacing,j*spacing,(i+1)*spacing,(j+1)*spacing)
                for poly in parts(part.intersection(cell),Polygon):
                    for tri in parts(constrained_delaunay_triangles(poly),Polygon):
                        if tri.area>.000085:
                            coords=list(orient(tri,sign=1).exterior.coords)[:3]
                            triangles.append([(round(x,5),round(y,5),round(terrain.z(x,y)+lift,6)) for x,y in coords])
    return triangles


def rail_features(base, terrain, lines):
    tracks=[];refs=[];plat=[]
    zs=[]
    for row in lines:
        if row["kind"]=="rail" and row["osm"].get("railway")=="rail":
            for k,line in enumerate(parts(row["line"].intersection(RAIL_XY),LineString)):
                if line.length<6:
                    continue
                n=max(3,int(np.ceil(line.length/1.35)))
                ds=np.linspace(0,line.length,n+1)
                pts=[line.interpolate(d) for d in ds]
                for p in pts:
                    zs.append(terrain.z(p.x,p.y))
                tracks.append({"id":row["key"]+f":{k}","source_id":row["osm"]["osm_id"],"service":row["osm"].get("service"),
                               "xy":[[round(p.x,5),round(p.y,5)] for p in pts]})
                refs.append(feature(line,kind="track_axis",osm_id=row["osm"]["osm_id"],
                                    height_status="preview datum only",license="ODbL-1.0; OSM contributors"))
    zref=float(np.median(zs))
    for item in tracks:
        coords=item["xy"];axis=LineString(coords)
        v=np.array([terrain.z(x,y) for x,y in coords]);dx=np.array([axis.project(Point(x,y)) for x,y in coords])
        # Smooth the georeferenced ground profile into a relative visual datum.
        coeff=np.polyfit(dx, v, deg=min(2,len(dx)-1))
        item["relative_preview_z_m"]=(np.polyval(coeff,dx)-zref).round(5).tolist()
    for poly, row in gpkgs(base,"platforms"):
        poly=poly.intersection(RAIL_XY)
        for p in parts(poly,Polygon):
            if p.area<=2:
                continue
            top=[]
            for t in parts(constrained_delaunay_triangles(p),Polygon):
                top.append(list(orient(t,sign=1.).exterior.coords)[:3])
            plat.append({"id":row["osm_way_id"],"name":row["name"],
                         "outline":list(p.exterior.coords),"top":top,"height_status":"abstain_world_z"})
            refs.append(feature(p,kind="platform_outline",osm_id=row["osm_way_id"],platform=row["name"],
                                height_status="measured Bpv deck unknown; relative modelling unit only",
                                license="ODbL-1.0; OSM contributors"))
    geo={"rail_origin_xy_m":RAIL_ORIGIN[:2],"verified_world_z_cm":None,
         "preview_ue_z_cm":round(zref*100,2),"tracks":tracks,"platforms":plat,
         "preview_grade_method":"quadratic fit per OSM way to DMR, relative to median; not a rail survey",
         "deck_offset_from_demo_railhead_m":.55,
         "deck_height_policy":"unmeasured; policy dimensions are modelling references only"}
    return geo,refs


def roof_color(ortho, footprint):
    low_x,low_y,high_x,high_y=footprint.bounds
    u0=max(0,floor((low_x-653.)*4))
    v0=max(0,floor((low_y-793.)*4))
    u1=min(2000,int(np.ceil((high_x-653.)*4)))
    v1=min(2000,int(np.ceil((high_y-793.)*4)))
    xx,yy=np.meshgrid(653.+(np.arange(u0,u1)+.5)/4,793.+(np.arange(v0,v1)+.5)/4)
    shape=footprint.buffer(-.85)
    if shape.is_empty:
        return None
    samples=ortho[v0:v1,u0:u1,:][contains_xy(shape,xx,yy)]
    if not len(samples):
        return None
    v=samples.astype(float)
    v=v[(v.mean(axis=1)>31) & (v.mean(axis=1)<221)]
    if not len(v):
        return None
    median=np.median(v,axis=0).round().astype(int).tolist()
    warm=round(float(np.mean((v[:,0]-v[:,2]>21)&(v[:,0]-v[:,1]>7))),3)
    return {"median_srgb":median,"warm_fraction_of_inner_polygon":warm,
            "source":"ČÚZK Centrum_ortofoto_CUZK.tif; dated export, roof/mixed material cue only"}


def houses(base, terrain, route):
    raw=load(base/"Geo/Processed/building_shells.json")
    ranked=[]
    with Image.open(base/"Geo/Processed/Centrum_ortofoto_CUZK.tif") as image:
        orthophoto=np.asarray(image.convert("RGB"))
    for row in raw:
        id=row["id"].partition("_")[0]
        if id in LANDMARKS:
            continue
        rings=[[(x,-y) for x,y in ring] for ring in row["rings_blender_m"]]
        poly=Polygon(rings[0],rings[1:])
        if not poly.is_valid or poly.area<16 or poly.distance(route)>32:
            continue
        ranked.append([row,poly,rings,poly.distance(route)])
    criteria=[
        (65,160,2),(75,190,2),(95,210,2),(48,145,1),
        (120,240,2),(77,210,2),(60,156,1),(125,300,2),
        (180,1050,3),(130,390,2),(16,47,1),(16,70,1),
    ]
    chosen=[];geo=[]
    for t,(mn,mx,storeys) in zip(TYPE_RULES,criteria):
        match=[v for v in ranked if v[0]["id"] not in [f["id"] for f in chosen] and mn<v[1].area<mx]
        if not match:
            continue
        row,p,rings,dist=min(match,key=lambda v:v[3]+abs((v[0].get("ruian_storeys") or 1)-storeys)*24)
        c=p.centroid
        street=route.interpolate(route.project(c))
        z=terrain.z(c.x,c.y)
        color=roof_color(orthophoto,p)
        chosen.append({"id":row["id"],"type":t,"floor_count_file":row.get("ruian_storeys"),
                       "anchor_m":[round(c.x,5),round(c.y,5),round(z,6)],
                       "plan_area_m2":p.area,"distance_to_test_loop_m":dist,"source":"RÚIAN and DMR; facades prototype",
                       "height_est_m":row["height_estimate_m"],"roof_type_status":"typology for this geometry, verify actual roof",
                       "observed_roof_color":color,
                       "rings":[[[round(x-c.x,5),round(c.y-y,5)] for x,y in ring] for ring in rings],
                       "street_direction":[street.x-c.x,c.y-street.y]})
        geo.append(feature(p,kind="building footprint",ruian_id=row["id"],art_type=t,license="ČÚZK CC BY 4.0",
                           elevation_status="existing DMR and building estimate",roof_color_sample=color))
    return chosen,geo


def plant_anchors(base,terrain,physical,buildings):
    paved=physical["Asphalt"].union(physical["Setts"]).union(physical["Walk"])
    points=[]
    for point,row in gpkgs(base,"public_features"):
        if row.get("natural")=="tree":
            points.append(feature(point,kind="existing tree point",osm_id=row["osm_id"],
                                  position_ue_cm=[point.x*100,point.y*100,terrain.z(point.x,point.y)*100],
                                  model="previous Broadleaf_Low or another visually calibrated species",
                                  species_status="undetermined",license="ODbL-1.0; OSM contributors"))
    for e,n,id in [(476819.3,5533021.2,"Lipa_Crown"),(476824.6,5533049.6,"Dub_Spread"),
                   (476933.5,5533090.6,"Briza_Slender"),(476976.4,5532962.8,"Javor_Domed"),
                   (476905.5,5532996.2,"Okrasny_Kompaktni"),(476958.1,5533039.2,"Dense_Shrub"),
                   (476835.7,5532982.4,"Trimmed_Hedge"),(476922.5,5532883.7,"Meadow_Forbs"),
                   (476801.2,5532985.0,"Forest_Ferns"),(476846.5,5532987.4,"Roadside_Grass"),
                   (476889.7,5532918.9,"Dense_Shrub"),(476916.8,5532927.7,"Granite_Rock")]:
        x,y=en(e,n);p=Point(x,y)
        if not terrain.bounds.contains(p) or p.distance(paved)<.30 or p.distance(buildings)<.75:
            continue
        points.append(feature(p,kind="candidate planting",model=id,position_ue_cm=[100*x,100*y,100*terrain.z(x,y)],
                              species_status="illustrative instance only",template_scale=1.0,
                              source="procedural candidate; no onsite survey",license="original design"))
    return points


def build(base, codex, out, meta):
    mod=get_base(base);terrain=mod.Terrain();bp=mod.footprints()
    lines,closed=mod.lines_for(terrain)
    route,report=mod.route_check(terrain,lines,bp)
    assert abs(report["length_m"]-493.65)<.02
    physical=mod.surfaces(terrain,lines,closed,bp)
    tin=RoadTIN(codex)
    roads,road_refs=road_features(base,mod,terrain,lines,physical,tin,route,bp)
    rail,rail_refs=rail_features(base,terrain,lines)
    houses_list,houses_refs=houses(base,terrain,route)
    greens=plant_anchors(base,terrain,physical,bp)
    # Only for a studio/scene render. Base surfaces are never copied to the deliverable.
    core=[]
    scene=box(746,813,1032,1061)
    for k in ("Asphalt","Setts","Walk"):
        core.append({"kind":k,"tris":tin.cut(scene,(k,),0.)})
    core.append({"kind":"Marking","tris":drape(terrain,physical["Marking"].intersection(scene),mod.LIFT["Marking"],1.2)})
    preview=[]
    step=2.5
    for i in range(144):
        for j in range(128):
            x=692+i*step;y=793+j*step
            corners=[(x,y),(x+step,y),(x+step,y+step),(x,y+step)]
            preview.append([(a,b,terrain.z(a,b)-.055) for a,b in corners])
    dump(out,{"roads":roads,"rail":rail,"houses":houses_list,"preview_surfaces":core,
              "preview_terrain":preview,"route_qa":report,"trees":[f["properties"] for f in greens],
              "parent_tin_sha256":sha256((codex/"road_meshes.jsonl").read_bytes().replace(b"\r\n", b"\n")).hexdigest()})
    dump(meta,{"type":"FeatureCollection","crs":CRS,"features":road_refs+rail_refs+houses_refs+greens})
    print(f"PASS generated {sum(len(x) for x in roads['surfaces'].values())} art triangles, "
          f"{len(rail['tracks'])} rail axes, {len(rail['platforms'])} platforms, {len(houses_list)} buildings")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base",type=Path,default=ROOT)
    cli.add_argument("--codex-geo",type=Path,required=True)
    cli.add_argument("--plan",type=Path,required=True)
    cli.add_argument("--geojson",type=Path,default=ROOT/"Geo/Environment/placements.geojson")
    args=cli.parse_args()
    build(args.base.resolve(),args.codex_geo,args.plan,args.geojson)
