"""Read the public DTM contours and verify their projection with both supplied exports."""
from collections import Counter
import json
from pathlib import Path
import sqlite3

import numpy as np
from pyproj import Transformer
import shapely as sh
from shapely.geometry import shape

METADATA = Path("Geo/Processed/geodata_manifest.json")
ORIGINAL = "Strancice_DTM_ZPS_20261130.gpkg"
ENVELOPE = (0, 32, 48, 48, 64)

def wkb(raw):
    assert raw[:2] == b"GP"
    return sh.from_wkb(raw[8 + ENVELOPE[(raw[3] >> 1) & 7]:])

def load_dtm(source, spec):
    origin_e, origin_n, datum = json.loads(METADATA.read_text("utf8"))["ue_origin_en_bpv_m"]
    assert datum == 425 and (origin_e,origin_n) == (475997,5533933)
    world = sh.box(0,0,2016,2016)
    def project(crs, geom):
        tr = transformers[crs]
        x,z = tr.transform(*geom)
        return x-origin_e, origin_n-z
    transformers = {crs:Transformer.from_crs(crs,25833,always_xy=True) for crs in (5514,4326)}
    def local(value, sr):
        return sh.transform(value,lambda x,y:project(sr,(x,y)),interleaved=False)
    alternate = json.loads((source/"plochy_zps_WGS84.geojson").read_text("utf8"))["features"]
    alt = {f["properties"]["id"]:f for f in alternate}
    with sqlite3.connect(f"file:{(source/ORIGINAL).resolve().as_posix()}?mode=ro",uri=True) as db:
        sr = dict(db.execute("select table_name,srs_id from gpkg_geometry_columns"))
        assert sr == {"plochy_zps":5514,"pokryti_ref":5514}
        db.row_factory = sqlite3.Row
        rows = list(db.execute("select * from plochy_zps order by fid"))
        refs = list(db.execute("select * from pokryti_ref order by fid"))
    records, disagreement, controls = [], [], []
    buildings = np.array([sh.make_valid(sh.Polygon(p)) for p,*_ in spec["region"]["homes"]])
    building_tree = sh.STRtree(buildings)
    assert len(rows) == len(alt) == 1496 and len(refs)==20
    counts = Counter()
    for r in rows:
        rec = {k:r[k] for k in r.keys() if k not in ("fid","geom")}
        key,kind = rec["id"],rec["typ"]
        assert alt[key]["properties"] == rec, key
        a = local(wkb(r["geom"]),5514)
        b = local(shape(alt[key]["geometry"]),4326)
        disagreement.append(float(a.hausdorff_distance(b)))
        if not a.intersects(world):
            rec["status"] = "Mimo hranice hry"
            records.append((rec,sh.Polygon()))
            continue
        a = sh.make_valid(a).intersection(world)
        if a.area > 1e-5:
            counts[kind] += 1
        if kind == "budova" and a.area>40:
            candidates = [(a.intersection(buildings[i]).area/a.union(buildings[i]).area,int(i))
                          for i in building_tree.query(a,predicate="intersects")]
            if candidates:
                iou,i = max(candidates)
                dist = a.boundary.hausdorff_distance(buildings[i].boundary)
                if iou>.95 and dist<1.6:
                    controls.append(dict(dtm=key,ruian=spec["region"]["homes"][i][1],
                                         x=round(a.centroid.x,2),z=round(a.centroid.y,2),
                                         iou=round(float(iou),4),offset=round(float(dist),3)))
        records.append((rec,a))
    d = np.asarray(disagreement)
    assert np.quantile(d,.95)<.35 and d.max()<.65, (d.max(),np.quantile(d,.95))
    controls.sort(key=lambda t:(t["x"],t["z"]))
    independent = []
    for c in sorted(controls,key=lambda c:c["offset"]):
        if all(np.hypot(c["x"]-b["x"],c["z"]-b["z"])>150 for b in independent):
            independent.append(c)
    assert len(independent)>=3,independent
    area_ref = sh.union_all([local(wkb(q["geom"]),5514).intersection(world) for q in refs if q["uroven"]=="0"])
    summary = {"total":len(records),"world":sum(counts.values()),"by_type":counts,
               "export_p95_m":round(float(np.quantile(d,.95)),4),"export_max_m":round(float(d.max()),4),
               "controls":independent,"ref_area":round(float(area_ref.area),2),"ref_count":len(refs)}
    return records,summary
