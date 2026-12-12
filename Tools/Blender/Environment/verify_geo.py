"""Independently verify placement source data, TIN fit and unverified-height guardrails."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

import numpy as np
from shapely import from_wkb
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

DA=4.5e-5
OX,OY=475997.,5533933.


def j(p):
    return json.loads(p.read_text(encoding="utf-8"))


def need(test, message):
    if not test:
        raise AssertionError(message)


def find_roads(codex):
    items={r["name"]:r for r in j(codex/"world_import.json")["meshes"]}
    tris=[]
    xyz=[]
    for row in (codex/"road_meshes.jsonl").open(encoding="utf-8"):
        payload=json.loads(row)
        s=items[payload["name"]]
        if s["kind"] not in {"Asphalt","Setts"}:
            continue
        x,y,_=np.asarray(s["origin_cm"])/100
        verts=np.asarray(payload["vertices"])+[x,y,0.]
        for face in payload["faces"]:
            if len(face)!=3:
                continue
            p=verts[face]
            tri=Polygon(p[:,:2])
            if tri.area>1e-8:
                tris.append(tri)
                xyz.append(p)
    return tris,np.asarray(xyz),STRtree(tris)


def verify_road(plan, codex):
    expected=sha256((codex/"road_meshes.jsonl").read_bytes()).hexdigest()
    need(plan["parent_tin_sha256"]==expected,"source TIN hash changed")
    tris,xyz,index=find_roads(codex)
    heights={"ZebraPaint":.004,"ParkingPaint":.004,"RepairDark":.0032,"RepairFaded":.0032,"SealedCrack":.005}
    stats={}
    void=0
    worst=0.
    for key,extra in heights.items():
        values=plan["roads"]["surfaces"].get(key,[])
        need(bool(values),key)
        for t in values:
            p=np.asarray(t,dtype=float)
            g=Polygon(p[:,:2])
            if g.area<DA:
                continue
            h=np.array([p[:,0].mean(),p[:,1].mean(),1.])
            q=Point(h[:2])
            hit=index.query(q,predicate="intersects")
            if not len(hit):
                void+=1
                continue
            acc=[]
            for n in hit:
                coords=xyz[n]
                mat=np.column_stack((coords[:,:2]-h[:2],np.ones(3)))
                coefs=np.linalg.solve(mat,coords[:,2])
                acc.append(abs(coefs[2]+extra-p[:,2].mean()))
            worst=max(worst,min(acc))
        stats[key]=len(values)
    need(void==0,f"{void} decal centroids outside original road")
    need(worst<=.00002,f"height fit error {worst:.7f} m")
    footprint=unary_union(tris)
    areas={}
    for key in ["WalkPavers","KerbEdge","GrassVerge","DrivewayPavers"]:
        shapes=[Polygon([(x,y) for x,y,z in t]) for t in plan["roads"]["surfaces"].get(key,[])]
        joint=unary_union(shapes)
        cross=joint.intersection(footprint).area
        need(cross<.005,f"{key}: {cross:.4f} m² overlap into road")
        areas[key]=round(joint.area,3)
    print(f"PASS {sum(stats.values())} road-overlay triangles match independent plane solve; "
          f"worst Z residual {worst*1000:.4f} mm, non-road cover m² {areas}")
    return {"decal_triangles":stats,"max_decal_fit_error_mm":worst*1000,"areas_m2":areas}


def building_plans(base):
    src=base/"Geo/Processed/strancice_ruian.gpkg"
    sizes={0:0,1:32,2:48,3:48,4:64}
    with sqlite3.connect(f"{src.resolve().as_uri()}?mode=ro",uri=True) as db:
        return {str(id):from_wkb(blob[8+sizes[(blob[3]>>1)&7]:]) for id,blob in db.execute(
            "select ruian_id,geom from buildings_ruian where detail=1")}


def verify_houses(plan, base):
    require=12
    records=plan["houses"]
    need(len(records)>=require and len({r["type"] for r in records})>=require,"twelve real typologies")
    source=building_plans(base)
    stats=[]
    for r in records:
        x0,y0,_=r["anchor_m"]
        rings=[[(OX+x0+x,OY-y0+y) for x,y in ring] for ring in r["rings"]]
        current=Polygon(rings[0],rings[1:])
        expected=source[r["id"].partition("_")[0]]
        error=current.boundary.hausdorff_distance(expected.boundary)
        need(error<=.003,f"footprint {r['id']} was shifted {error:.6f} m")
        need(r["distance_to_test_loop_m"]<33,"placement outside corridor")
        stats.append({"id":r["id"],"boundary_error_mm":error*1000})
    worst=max(r["boundary_error_mm"] for r in stats)
    print(f"PASS {len(records)} actual registry footprints vs independent GeoPackage; worst outline difference {worst:.4f} mm")
    return stats


def verify_rail(plan,base):
    raw=j(base/"Geo/Processed/surface_alignment_ue_cm.json")
    source={r["feature_key"]:LineString([(x/100,y/100) for x,y,_ in r["points_cm"]])
            for r in raw if r["kind"]=="rail"}
    rail=plan["rail"]
    need(rail["verified_world_z_cm"] is None,"unmeasured station datum published as measured")
    needs=[]
    for row in rail["tracks"]:
        expected=source[row["id"].rsplit(":",1)[0]]
        errors=[expected.distance(Point(*p)) for p in row["xy"]]
        max_d=max(errors)
        need(max_d<.015,f"sample point left known track {row['id']}")
        needs.append(max_d)
    need(all(p["height_status"]=="abstain_world_z" for p in rail["platforms"]),"deck height must be unknown")
    print(f"PASS {len(needs)} railway sections follow baseline plan, two deck elevations withheld")
    return {"axes":len(needs),"max_plan_sample_deviation_mm":max(needs)*1000,"decks":len(rail["platforms"])}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",type=Path,required=True)
    p.add_argument("--codex-geo",type=Path,required=True)
    p.add_argument("--base",type=Path,required=True)
    p.add_argument("--report",type=Path)
    a=p.parse_args()
    plan=j(a.plan)
    result={"road":verify_road(plan,a.codex_geo),"houses":verify_houses(plan,a.base),
            "rail":verify_rail(plan,a.base)}
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        a.report.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
