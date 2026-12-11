"""Extract georeferenced visual anchors from the existing 1:1 project rasters and vector layers."""
import argparse
import json
from pathlib import Path
from statistics import median

import numpy as np
from osgeo import gdal, ogr
from scipy.ndimage import map_coordinates

gdal.UseExceptions()
ogr.UseExceptions()

ROOT = Path(__file__).resolve().parents[3]
ORIGIN = (475997.0, 5533933.0, 425.0)
BUILDINGS = {
    "Station": ("14544679", "Strancice_Station", (476877.8, 5533035.1)),
    "14544661": ("14544661", "Sokolovna", (476849.7, 5533014.0)),
    "14548020": ("14548020", "Obecni_Dum", (476903.7, 5533021.0)),
    "14545942": ("14545942", "ZS_Emila_Kolbena", (476696.0, 5532794.6)),
    "27498506": ("27498506", "Namesti_Sever", None),
    "26715023": ("26715023", "Namesti_Vychod", None),
    "26715031": ("26715031", "Namesti_Jih", None),
}


class Height:
    def __init__(self, path):
        d = gdal.Open(str(path))
        e, dx, _, n, _, dy = d.GetGeoTransform()
        self.transform = e, dx, n, dy
        self.grid = d.ReadAsArray()

    def sample(self, e, n):
        x, dx, y, dy = self.transform
        v = float(map_coordinates(self.grid, [[(n-y)/dy-.5], [(e-x)/dx-.5]], order=1)[0])
        if not (375 < v < 480):
            raise ValueError(f"No valid ground sample for {e}, {n}")
        return v


def extract(data, output):
    ruian = ogr.Open(str(data / "strancice_ruian.gpkg"))
    layer = ruian.GetLayerByName("buildings_ruian")
    h = Height(data / "Centrum_500m_Bpv.tif")
    result = {}
    for key, (building_id, name, datum_xy) in BUILDINGS.items():
        layer.SetAttributeFilter(f"ruian_id='{building_id}'")
        rec = layer.GetNextFeature()
        geom = rec.GetGeometryRef()
        midpoint = geom.Centroid()
        e, n = round(midpoint.GetX(), 3), round(midpoint.GetY(), 3)
        outline = [[[[round(x-e, 4), round(y-n, 4)] for x, y in ring.GetPoints()[:-1]]
                    for ring in polygon] for polygon in geom]
        heights = [h.sample(e+x, n+y) for polygon in outline for x, y in polygon[0]]
        z = round(h.sample(*datum_xy) if datum_xy else median(heights), 3)
        result[key] = {
            "ruian_id": building_id, "asset": name, "footprint_en_m": outline,
            "footprint_area_m2": round(geom.GetArea(), 3), "storeys_ruian": rec["storeys"],
            "anchor_en_bpv_m": [e, n, z],
            "anchor_ue_cm": [round((e-ORIGIN[0])*100, 2), round((ORIGIN[1]-n)*100, 2),
                             round((z-ORIGIN[2])*100, 2)],
            "pivot_blender_m": [0, 0, 0],
            "datum_source": "DMR 5G near entrance" if datum_xy else "DMR 5G median at footprint perimeter",
            "datum_sample_en_m": datum_xy,
            "dmr_perimeter_bpv_m": [round(min(heights), 3), round(max(heights), 3)],
        }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "Geo/Processed")
    parser.add_argument("--output", type=Path, default=ROOT / "Geo/References/Facade/footprints.json")
    args = parser.parse_args()
    extract(args.data, args.output)
