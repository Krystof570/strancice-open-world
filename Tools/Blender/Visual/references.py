"""Write the reviewed photo inventory, camera points and vegetation GeoJSON."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

from osgeo import osr
from geo_inputs import Height, ORIGIN, ROOT

CCBY="https://creativecommons.org/licenses/by/4.0/"
WIKI="https://commons.wikimedia.org/wiki/File:"
UTC_DATE="2026-12-11"
STATION=[
    ("Strančice, Sokolská 39, nádraží.jpg","ŠJů","2015-04-22",[14.6779147,49.9491281],315,"uliční průčelí včetně soklu, špalet, střechy a přístřešku"),
    ("Strančice, nádražní budova, z lávky.jpg","ŠJů","2015-04-22",[14.678222,49.949556],240,"nástupištní průčelí, střecha a přístřešek"),
    ("Strančice, Ulička, pošta a nádraží.jpg","ŠJů","2015-04-22",[14.678083,49.948944],350,"příchod z Uličky, nádraží a obecní dům"),
]
SOKOL=[
    ("Strančice, sokolovna (1).jpg","Palickap","2026-08-13",[476852,5533022],221,"hlavní průčelí, schodiště, vchod, balkon a nápis"),
    ("Strančice, sokolovna (2).jpg","Palickap","2026-08-13",[476853,5533027],231,"rytmus oken, dlouhá fasáda a korunní římsa"),
    ("Strančice, Sokolská.jpg","Palickap","2026-08-13",[476853,5533028],230,"chodník, lampa, dlouhá fasáda a terénní opěra"),
]
TOWN=[
    ("Strančice, OÚ.jpg","Palickap","2026-08-13",[476933,5533007],310,"jižní věž, střešní okna, dřevěné zavětrování"),
    ("Strančice, Ulička, Revoluční 383, obecní dům.jpg","ŠJů","2015-04-22",[14.6779931,49.949095],126,"nádvoří, věž a dřevěné prosklení"),
    STATION[2],
]
SQUARE=[
    ("Strančice, náměstí Emila Kolbena (1).jpg","Palickap","2026-08-13",[476947,5532946],126,"chodníková strana, arkády, balkony, hodiny a střecha"),
    ("Strančice, náměstí Emila Kolbena (2).jpg","Palickap","2026-08-13",[476950,5532943],321,"květináče, lavička, veřejné fasády a dlažba"),
]
SCHOOL=[
    ("https://www.skolastrancice.cz/o-skole/","ZŠ Emila Kolbena","undated historical overview",
     "etapizace pavilonů; poslední přístavba 2020"),
    ("https://c.trigema.cz/files/vyrocni_zprava-2019.pdf#page=56","Trigema","2019",
     "veřejné referenční zobrazení přístavby, barevné proporce a horizontální členění"),
]
TREES=[
    ("Station_01",476913.957,5533049.866,6.6,4.7,"OSM","13902349813","Broadleaf_Low",2.0),
    ("Station_02",476832.3,5533051.5,12.4,8.5,"orthophoto","crown centroid","Broadleaf_Tall",2.8),
    ("Sokol_01",476856.1,5533015.2,12.0,8.5,"orthophoto","crown centroid","Broadleaf_Tall",2.6),
    ("Sokol_02",476821.9,5533010.1,11.0,7.2,"orthophoto","crown centroid","Broadleaf_Tall",2.6),
    ("Square_01",476927.2,5532948.9,5.9,4.9,"orthophoto","crown centroid","Broadleaf_Low",2.0),
    ("Square_02",476978.2,5532981.2,9.3,7.7,"orthophoto","crown centroid","Broadleaf_Tall",2.4),
    ("Square_03",476975.6,5532944.5,7.5,5.7,"orthophoto","crown centroid","Broadleaf_Low",2.2),
    ("Town_01",476940.5,5533036.4,8.8,5.6,"orthophoto","crown centroid","Broadleaf_Tall",2.4),
]


def dump(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def coordinate_transform():
    a,b=osr.SpatialReference(),osr.SpatialReference()
    a.ImportFromEPSG(4326);b.ImportFromEPSG(25833)
    a.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    b.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return osr.CoordinateTransformation(a,b)


def photo_entry(unit,item,objects,tx):
    name,author,date,p,azimuth,detail=item
    gps=p[0]<50
    coords=[round(x,3) for x in tx.TransformPoint(*p)[:2]] if gps else p
    return {
        "title":name,"url":WIKI+quote(name.replace(" ","_")),"author":author,
        "photo_date":date,"accessed":UTC_DATE,"source_version":"Commons original as accessed",
        "license":"CC BY 4.0","license_url":CCBY,
        "attribution":f"{name} · {author}, Wikimedia Commons · CC BY 4.0",
        "photo_changes":"linked only; own original mesh geometry and materials, no image pixels reused",
        "camera_epsg25833":coords,"camera_accuracy_m": 5 if gps else 8,
        "camera_evidence":"Commons location converted from WGS84" if gps else "estimated from photographed view",
        "heading_true_deg_approx":azimuth,"heading_tolerance_deg":15 if gps else 22,
        "public_exterior_detail":detail,"visual_asset":unit,
        "measurement_method":"proportional photograph interpretation anchored to official RÚIAN plan",
        "plan_area_m2":objects[unit]["footprint_area_m2"],"object_scale_m_per_blender_unit":1.0,
        "dimension_status":"surveyed registry outline; fixture dimensions estimated",
    }


def emit(geo_root, data):
    refs=geo_root/"Facade"
    objects=json.loads((refs/"footprints.json").read_text(encoding="utf-8"))
    tx=coordinate_transform()
    street=[]
    for unit,photos in {"Station":STATION,"14544661":SOKOL,"14548020":TOWN,
                        "27498506":SQUARE,"26715023":SQUARE,"26715031":SQUARE}.items():
        items=[photo_entry(unit,p,objects,tx) for p in photos]
        dump(refs/unit/"references.json",items)
        for record in items:
            if record["url"] not in [f["properties"]["url"] for f in street]:
                street.append({"type":"Feature","geometry":{"type":"Point","coordinates":record["camera_epsg25833"]},
                               "properties":{k:x for k,x in record.items() if k!="camera_epsg25833"}})
    dump(refs/"14545942/references.json",[
        {"url":url,"author":author,"source_version":ver,"license":"reference link only, no redistribution permission",
         "use":"documentary facts, geometry from RÚIAN and own model","evidence":event,
         "accessed":UTC_DATE,"measurement_method":"2D roof blocks from Ortofoto ČR and RÚIAN"}
        for url,author,ver,event in SCHOOL]+
        [{"url":"https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R",
          "author":"Zeměměřický úřad","license":"CC BY 4.0","accessed":UTC_DATE,
          "source_version":"Geo/Processed/Centrum_ortofoto_CUZK.tif",
          "evidence":"půdorysy střech, sklonová změna a výrazné pásy fotovoltaiky",
          "source_scale_m_per_px":.25}])
    crs={"type":"name","properties":{"name":"urn:ogc:def:crs:EPSG::25833"}}
    dump(geo_root/"Street/camera_stations.geojson",{"type":"FeatureCollection","crs":crs,"features":street})
    h=Height(data/"Centrum_500m_Bpv.tif")
    files=[]
    for name,e,n,height,crown,author,source,model,error in TREES:
        z=round(h.sample(e,n),3)
        osm=author=="OSM"
        files.append({"type":"Feature","geometry":{"type":"Point","coordinates":[e,n]},
         "properties":{"id":name,"model":model,"axis":"EPSG:25833 E,N; Bpv height",
          "height_est_m":height,"crown_diameter_est_m":crown,"height_uncertainty_m":2.5,
          "horizontal_uncertainty_m":error,"base_bpv_m":z,"ue_cm":[round((e-ORIGIN[0])*100,1),
          round((ORIGIN[1]-n)*100,1),round((z-ORIGIN[2])*100,1)],
          "placement_confidence":"OSM mapped trunk" if osm else "visible crown centre; verify trunk on site",
          "species_confidence":"broadleaf silhouette; genus unknown",
          "source_url":f"https://www.openstreetmap.org/node/{source}" if osm else
                       "https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R",
          "author":"OpenStreetMap contributors" if osm else "Zeměměřický úřad",
          "license":"ODbL-1.0" if osm else "CC BY 4.0","revision":"visual-1",
          "map_data_ref_date":UTC_DATE,"observation_date":None,
          "note":"2026-12-11 is export/review date; aerial exposure and tree mapping dates unrecorded"}})
    dump(geo_root/"Vegetation/positions.geojson",{"type":"FeatureCollection","crs":crs,"features":files})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=ROOT/"Geo/Processed")
    args=p.parse_args()
    emit(ROOT/"Geo/References",args.data)
