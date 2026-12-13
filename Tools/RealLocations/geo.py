"""Sdílené geografické funkce nad stávajícími daty projektu (EPSG:25833, Bpv)."""
import json
from pathlib import Path

import pyogrio
import rasterio
from pyproj import Transformer
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[2]
AOI = json.loads((ROOT / "Geo/config/aoi.json").read_text(encoding="utf-8"))
WEST, SOUTH, EAST, NORTH = AOI["world_bounds_en_m"]
ORIGIN = (WEST, NORTH, AOI["landscape_z_reference_bpv_m"])
OSM = ROOT / "Geo/Processed/strancice_osm.gpkg"
RUIAN = ROOT / "Geo/Processed/strancice_ruian.gpkg"
_TO_METRIC = Transformer.from_crs(4326, 25833, always_xy=True)
_TO_WGS = Transformer.from_crs(25833, 4326, always_xy=True)


def to_metric(lat, lon):
    return _TO_METRIC.transform(lon, lat)


def to_wgs(e, n):
    lon, lat = _TO_WGS.transform(e, n)
    return lat, lon


def blender(e, n, h):
    return [round(e - ORIGIN[0], 3), round(n - ORIGIN[1], 3), round(h - ORIGIN[2], 3)]


def ue_cm(e, n, h):
    x, y, z = blender(e, n, h)
    return [round(100 * x, 1), round(-100 * y, 1), round(100 * z, 1)]


def ue_yaw(de, dn):
    """Yaw v UE (+X východ, +Y jih) pro směrový vektor v metrických souřadnicích."""
    import math
    return round(math.degrees(math.atan2(-dn, de)), 1)


def in_game_map(e, n):
    return WEST <= e <= EAST and SOUTH <= n <= NORTH


def in_detail(e, n):
    w, s, ea, no = AOI["detail_bounds_en_m"]
    return w <= e <= ea and s <= n <= no


def layer(path, name):
    return pyogrio.read_dataframe(path, layer=name)


class Terrain:
    def __init__(self):
        with rasterio.open(ROOT / "Geo/Processed/Strancice_2016m_Bpv.tif") as src:
            self.world = (src.read(1), src.transform)
        with rasterio.open(ROOT / "Geo/Processed/Centrum_500m_Bpv.tif") as src:
            self.detail = (src.read(1), src.transform)

    def height(self, e, n):
        """Bilineární výška terénu (DMR 5G) v Bpv; None mimo rastr."""
        data, tf = self.detail if in_detail(e, n) else self.world
        col, row = ~tf * (e, n)
        col, row = col - 0.5, row - 0.5
        rows, cols = data.shape
        if not (-0.5 <= col <= cols - 0.5 and -0.5 <= row <= rows - 0.5):
            return None
        col, row = min(max(col, 0), cols - 1.001), min(max(row, 0), rows - 1.001)
        c, r = int(col), int(row)
        fc, fr = col - c, row - r
        top = data[r, c] * (1 - fc) + data[r, c + 1] * fc
        bottom = data[r + 1, c] * (1 - fc) + data[r + 1, c + 1] * fc
        return round(float(top * (1 - fr) + bottom * fr), 3)


class Buildings:
    def __init__(self):
        self.frame = layer(RUIAN, "buildings_ruian")
        self.by_id = {row.ruian_id: row.geometry for row in self.frame.itertuples()}

    def match(self, e, n, max_distance=30.0):
        distance = self.frame.distance(Point(e, n))
        index = distance.idxmin()
        d = float(distance[index])
        if d > max_distance:
            return None, None, round(d, 2)
        method = "point_in_footprint" if d == 0 else "nearest_footprint"
        return self.frame.ruian_id[index], method, round(d, 2)


class Streets:
    def __init__(self):
        roads = layer(OSM, "roads")
        roads = roads[~roads.highway.isin(["motorway", "motorway_link", "track"])]
        self.roads = unary_union(list(roads.geometry))
        self.walk = unary_union(list(roads.geometry) + list(layer(OSM, "paths").geometry))


def entrance_proposal(footprint, streets, terrain, offset=0.6):
    """Návrh vstupu: bod obvodu nejblíže veřejné cestě, odsazený ven. Nejde o ověřený vstup."""
    largest = max(getattr(footprint, "geoms", [footprint]), key=lambda g: g.area)
    on_wall, on_way = nearest_points(largest.exterior, streets.walk)
    dx, dy = on_way.x - on_wall.x, on_way.y - on_wall.y
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / length, dy / length
    # pokud by odsazený bod padl do půdorysu, odsadíme na druhou stranu
    if largest.contains(Point(on_wall.x + ux * offset, on_wall.y + uy * offset)):
        ux, uy = -ux, -uy
    e, n = on_wall.x + ux * offset, on_wall.y + uy * offset
    h = terrain.height(e, n)
    return {"status": "navrh", "confidence": "low", "e": round(e, 2), "n": round(n, 2), "h_bpv_m": h,
            "outward_normal_en": [round(ux, 3), round(uy, 3)], "ue_cm": ue_cm(e, n, h),
            "facing_ue_yaw_deg": ue_yaw(-ux, -uy),
            "method": "nejbližší bod půdorysu RÚIAN k cestě OSM, odsazení 0,6 m"}
