"""Build the Blender assembly plan from the versioned OSM, RÚIAN and height snapshots."""
import argparse
from collections import Counter
import json
from pathlib import Path
import math
import random
import sqlite3
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter
from shapely import constrained_delaunay_triangles, contains_xy, from_wkb, make_valid
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / "Geo/Processed"
OUT = ROOT / "Saved/CompleteWorld"
ENV = ROOT / "Assets/Source/Environment"
sys.path.insert(0, str(ROOT / "Tools/Unreal"))
import prepare_world as roads
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Environment"))
from prepare_geo import rail_features

ORIGIN = (475997, 5533933, 425)
DETAIL = (653, 793, 1153, 1293)
STATION = box(798, 835, 1019, 889)
WORLD_SIZE = 2016
DENSITY_GRID = 126
ROAD_MATERIALS = {"Asphalt": "DepotAsphalt", "Setts": "WalkPavers", "Walk": "WornConcrete",
                  "Curb": "KerbEdge", "Ballast": "TrackGravel", "Track": "SteelRunning",
                  "Marking": "ParkingPaint", "Square": "WalkPavers"}
LANDMARKS = {"14544679", "14544661", "14545942", "14548020", "26715023", "26715031", "27498506"}
ENVELOPE = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                    encoding="utf-8")


class Ground:
    """One continuous mesh, sharing identical vertices along all eight centre borders."""

    def __init__(self):
        cfg = read(GEO / "geodata_manifest.json")
        assert tuple(cfg["ue_origin_en_bpv_m"]) == ORIGIN
        self.detail = roads.Terrain()
        self.wide_heights = self.heightmap(GEO / "Strancice_2016m_UE16.png")
        self.detail_heights = self.heightmap(GEO / "Centrum_500m_UE16.png")
        self.x = self.axis(DETAIL[0], DETAIL[2])
        self.y = self.axis(DETAIL[1], DETAIL[3])
        x, y = np.meshgrid(self.x, self.y)
        wide = self.bilinear(self.wide_heights, x / 2, y / 2)
        u = (x - self.detail.west) / self.detail.step
        v = (y - self.detail.north) / self.detail.step
        centre = self.bilinear(self.detail_heights, u, v)
        distance = np.minimum.reduce([x - DETAIL[0], DETAIL[2] - x, y - DETAIL[1], DETAIL[3] - y])
        t = np.clip(distance / 20, 0, 1)
        self.heights = wide + (centre - wide) * (t * t * (3 - 2 * t))

    @staticmethod
    def heightmap(path):
        with Image.open(path) as image:
            return (np.asarray(image, dtype=np.float64) - 32768) * (25 / 12800)

    @staticmethod
    def axis(start, end):
        return np.concatenate([np.linspace(0, start, math.ceil(start / 8), endpoint=False),
                               np.linspace(start, end, 253, endpoint=False),
                               np.linspace(end, WORLD_SIZE, math.ceil((WORLD_SIZE - end) / 8) + 1)])

    @staticmethod
    def bilinear(heights, u, v):
        u = np.clip(u, 0, heights.shape[1] - 1)
        v = np.clip(v, 0, heights.shape[0] - 1)
        i = np.minimum(u.astype(int), heights.shape[1] - 2)
        j = np.minimum(v.astype(int), heights.shape[0] - 2)
        a, b = u - i, v - j
        return ((1 - a) * (1 - b) * heights[j, i] + a * (1 - b) * heights[j, i + 1] +
                (1 - a) * b * heights[j + 1, i] + a * b * heights[j + 1, i + 1])

    def z(self, x, y):
        i = min(max(self.x.searchsorted(x, side="right") - 1, 0), len(self.x) - 2)
        j = min(max(self.y.searchsorted(y, side="right") - 1, 0), len(self.y) - 2)
        u = (x - self.x[i]) / (self.x[i + 1] - self.x[i])
        v = (y - self.y[j]) / (self.y[j + 1] - self.y[j])
        nw, ne = self.heights[j, i:i + 2]
        sw, se = self.heights[j + 1, i:i + 2]
        return float(nw + u * (ne - nw) + v * (se - ne) if u >= v else
                     nw + v * (sw - nw) + u * (se - sw))


class WideRoadGrid:
    def __init__(self, ground):
        self.bounds = box(0, 0, WORLD_SIZE, WORLD_SIZE)
        self.west = self.north = 0
        self.step = WORLD_SIZE / (4 * DENSITY_GRID)
        self.z = ground.z

    def grid(self, x, y):
        return x / self.step, y / self.step

    def raster_cell(self, i, j):
        return box(i * self.step, j * self.step, (i + 1) * self.step, (j + 1) * self.step)


def features(filename, table):
    with sqlite3.connect(f"{filename.as_uri()}?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        for row in db.execute(f'SELECT * FROM "{table}" ORDER BY fid'):
            attrs = dict(row)
            blob = attrs.pop("geom")
            shape = from_wkb(blob[8 + ENVELOPE[(blob[3] >> 1) & 7]:])
            yield affine_transform(shape, [1, 0, 0, -1, -ORIGIN[0], ORIGIN[1]]), attrs


def polygons(shape):
    return roads.parts(shape, Polygon)


def tris(shape):
    return [list(orient(p, sign=1).exterior.coords)[:3]
            for p in polygons(constrained_delaunay_triangles(shape)) if p.area > 1e-5]


def roof_plan(poly):
    ends = list(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    a, b = max(zip(ends, ends[1:] + ends[:1]), key=lambda edge: math.dist(*edge))
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    normal = (-dy / length, dx / length)
    center = poly.minimum_rotated_rectangle.centroid
    cross = lambda x, y: (x - center.x) * normal[0] + (y - center.y) * normal[1]
    extent = max(abs(cross(x, y)) for x, y in poly.exterior.coords)
    if extent < 0.8 or poly.area < 21 or poly.area > 1600:
        return [[(*xy, 0) for xy in face] for face in tris(poly)], 0, None, None
    reach = 2 * length + 1
    ridge = LineString([(center.x - dx / length * reach, center.y - dy / length * reach),
                        (center.x + dx / length * reach, center.y + dy / length * reach)])
    rise = min(3.2, extent * .52)
    faces = [[(x, y, max(0, 1 - abs(cross(x, y)) / extent) * rise) for x, y in triangle]
             for part in polygons(split(poly, ridge)) for triangle in tris(part)]
    return faces, rise, (center.x, center.y, *normal, extent, rise), ridge


def buildings(ground):
    shells = {r["id"]: r for r in read(GEO / "building_shells.json")}
    residential = read(ENV / "Residential/asset_catalog.json")["houses"]
    detail_ids = {row["id"] for row in residential}
    rows, parts, tree_parts = [], [], []
    world = box(0, 0, WORLD_SIZE, WORLD_SIZE)
    centre = box(*DETAIL)
    for shape, attrs in features(GEO / "strancice_ruian.gpkg", "buildings_ruian"):
        rid = str(attrs["ruian_id"])
        for index, original in enumerate(polygons(make_valid(shape))):
            key = f"{rid}_{index}"
            detailed = rid in LANDMARKS or key in detail_ids
            poly = original if detailed else original.intersection(world)
            for part in polygons(poly):
                if part.area < .05:
                    continue
                rows.append((key, rid, detailed, len(parts), part, attrs))
                parts.append(part)
    index = STRtree(parts)
    overlaps = []
    accepted = []
    for key, rid, detailed, part_index, poly, attrs in sorted(rows, key=lambda row: (not row[2], row[3])):
        cutters = []
        for other in index.query(poly, predicate="intersects"):
            other = int(other)
            other_row = rows[other]
            other_key, _, other_detailed = other_row[:3]
            if other == part_index or (not other_detailed and (other > part_index or detailed)) or (
                    detailed and other_detailed and other > part_index):
                continue
            intersection = poly.intersection(parts[other])
            if intersection.area > .04:
                overlaps.append({"id": key, "other": other_key, "m2": round(intersection.area, 3),
                                 "resolution": "preserve reference" if detailed else "clip proxy"})
                if not detailed:
                    cutters.append(parts[other])
        current = poly.difference(unary_union(cutters)) if cutters else poly
        for shape in polygons(current):
            if shape.area < .05:
                continue
            tree_parts.append(shape)
            rings = [list(orient(shape, sign=1).exterior.coords), *[list(r.coords) for r in orient(shape).interiors]]
            roof, rise, profile, ridge = roof_plan(shape) if not detailed else ([], 0, None, None)
            boundaries = [LineString(ring) for ring in rings]
            edge = []
            for border in boundaries:
                edge_line = list(border.segmentize(.45 if detailed else 1.8).coords)
                if ridge is not None:
                    hits = list(roads.parts(border.intersection(ridge), Point))
                    closed = edge_line.pop()
                    edge_line.extend((p.x, p.y) for p in hits)
                    edge_line.sort(key=lambda xy: border.project(Point(xy)))
                    edge_line.append(closed)
                edge.append(edge_line)
            edge = [[(x, y, ground.z(x, y)) for x, y in ring] for ring in edge]
            storeys = attrs.get("storeys") or 1
            if detailed:
                accepted.append({"id": key, "ruian_id": rid, "edge": edge, "detail_asset": True})
                continue
            height = shells.get(key, {}).get("height_estimate_m", max(3.0, min(20.0, 2.85 * storeys + 1.25)))
            samples = [z for r in edge for _, _, z in r]
            level = float(np.quantile(samples, .65)) + max(2.35, height - rise)
            eaves = max(level, max(samples) + 2.15)
            inside = centre.intersects(shape)
            accepted.append({"id": key, "ruian_id": rid, "edge": edge, "eaves": eaves, "roof": roof, "profile": profile,
                             "axes": [[(x, y, ground.z(x, y)) for x, y in ring] for ring in rings],
                             "storeys": storeys, "centre": inside, "detail_asset": False,
                             "variant": (int(rid) + part_index * 3) % 8})
    return accepted, tree_parts, overlaps, len({r[1] for r in rows})


def road_layers(ground, footprint_geoms, out):
    wide_grid = WideRoadGrid(ground)
    lines, closed = roads.lines_for(wide_grid)
    simple = unary_union(footprint_geoms)
    wide_layers = roads.surfaces(wide_grid, lines, closed, simple)
    # Detail keeps the production TIN and its visual overlays. Match the outer edge to the single terrain.
    centre = box(*DETAIL)
    # Visible common paving outline traced on the existing ČÚZK centre orthophoto.
    paving = Polygon([(926, 951), (948, 947), (961, 961), (955, 974), (948, 982),
                      (943, 992), (926, 995), (919, 979), (923, 967)])
    wide_layers["Square"] = paving.difference(simple.buffer(.04)).difference(
        unary_union([wide_layers["Asphalt"], wide_layers["Setts"]]).buffer(.035))
    wide_layers["Walk"] = wide_layers["Walk"].difference(wide_layers["Square"])
    roads.LIFT["Square"] = .205
    # The entire road network shares a single planimetric mask. Only sampling density changes at the centre.
    # The old centre geometry cuts parking, pavements and asphalt in this priority order.
    custom_walks = [g for g, _ in features(GEO / "strancice_osm.gpkg", "parking")]
    if custom_walks:
        covered = unary_union([wide_layers["Asphalt"], *custom_walks])
        wide_layers["Asphalt"] = covered.difference(simple.buffer(.04)).intersection(wide_grid.bounds)
        for k in ("Walk", "Setts", "Curb", "Square"):
            wide_layers[k] = wide_layers[k].difference(wide_layers["Asphalt"])
    for k in ("Ballast", "Track"):
        wide_layers[k] = wide_layers[k].difference(STATION)
    centre_layers = {k: g.intersection(centre) for k, g in wide_layers.items() if k in ROAD_MATERIALS}
    outside = {k: g.difference(centre) for k, g in wide_layers.items() if k in ROAD_MATERIALS and k != "Marking"}
    centre_layers["Curb"] = centre_layers["Curb"].difference(centre_layers["Asphalt"].buffer(.012))
    count = Counter()
    triangles = 0
    with (out / "roads.jsonl").open("w", encoding="utf-8") as file:
        for label, grid, layers in (("Centrum", ground.detail, centre_layers), ("Okolí", wide_grid, outside)):
            for layer in roads.mesh_tiles(grid, layers):
                layer["zone"] = label
                x0, y0, _ = layer["origin_cm"]
                if label == "Centrum":
                    adjusted = []
                    for x, y, z in layer["vertices"]:
                        e, s = x0 / 100 + x, y0 / 100 + y
                        d = min(e - DETAIL[0], DETAIL[2] - e, s - DETAIL[1], DETAIL[3] - s)
                        if d < 22:
                            z += ground.z(e, s) - ground.detail.z(e, s)
                        adjusted.append((x, y, z))
                    layer["vertices"] = adjusted
                file.write(json.dumps(layer, separators=(",", ":")) + "\n")
                count[f"{label}/{layer['kind']}"] += 1
                triangles += len(layer["faces"])
    blocked = [r["key"] for r in closed]
    return wide_layers, dict(count), triangles, blocked


def ortho_canopies():
    """Conservative candidates from cover and local shadows in the centre orthophoto."""
    with Image.open(GEO / "Centrum_ortofoto_CUZK.tif") as image:
        rgb = np.asarray(image.convert("RGB"), dtype=np.float32) / 255
    red, green, blue = np.moveaxis(rgb, -1, 0)
    eligible = (green - red > .015) & (green - blue > .04) & (green > .115) & (green < .60)
    cover = gaussian_filter(eligible.astype(np.float32), 5)
    shade = gaussian_filter(green, 6)
    contrast = gaussian_filter(green, 21) - shade
    score = cover * np.clip(contrast + .055, .02, .22)
    mask = (maximum_filter(score, size=25) == score) & (score > .077) & (cover > .61) & (shade < .42)
    radius = distance_transform_edt(cover > .54) / 4
    candidates = np.argwhere(mask)
    for j, i in sorted(candidates, key=lambda ji: -score[tuple(ji)]):
        p = Point(653 + (i + .5) / 4, 793 + (j + .5) / 4)
        width = min(7.5, max(2.6, radius[j, i] * 2 + 1.1))
        yield p, width


def landcover(ground, footprint_geoms, road_areas):
    areas = list(features(GEO / "strancice_osm.gpkg", "landcover"))
    waters = list(features(GEO / "strancice_osm.gpkg", "water_areas"))
    mask = unary_union([*footprint_geoms, *(road_areas[k] for k in ("Asphalt", "Setts", "Walk", "Track", "Ballast", "Square")),
                        *(g for g, _ in waters)])
    station_lines, _ = roads.lines_for(ground.detail)
    station_conflicts = unary_union([
        *(r["line"].intersection(STATION).buffer(2.1) for r in station_lines if r["kind"] == "rail"),
        *(g for g, _ in features(GEO / "strancice_osm.gpkg", "platforms")),
    ])
    blockers = STRtree(list(polygons(mask)))
    rng = random.Random(90143)
    vegetation = []
    explicit = []
    forest_species = ["Dub_Spread", "Javor_Domed", "Briza_Slender", "Smrk_Conical", "Borovice_Umbrella"]
    for entry in read(ROOT / "Geo/References/Vegetation/positions.geojson")["features"] + read(
            ROOT / "Geo/Environment/placements.geojson")["features"]:
        props, shape = entry["properties"], entry["geometry"]
        if shape["type"] != "Point" or not ("placement_confidence" in props or props.get("kind") in
                                                  {"candidate planting", "existing tree point"}):
            continue
        x, y = shape["coordinates"][:2]
        p = Point(x - ORIGIN[0], ORIGIN[1] - y)
        explicit.append((p, props.get("model", ""), props.get("height_est_m"), props))
    for p, attrs in features(GEO / "strancice_osm.gpkg", "public_features"):
        if attrs.get("natural") == "tree":
            explicit.append((p, "Javor_Domed", None, attrs))
    occupied = []
    rejected = 0
    for p, model, height, meta in explicit:
        if any(q.distance(p) < 1.5 for q in occupied):
            continue
        if len(blockers.query(p.buffer(.36), predicate="intersects")) or station_conflicts.distance(p) < .36:
            rejected += 1
            continue
        model = {"Broadleaf_Low": "Javor_Domed", "Broadleaf_Tall": "Lipa_Crown"}.get(model, model)
        if not model or model.startswith("previous"):
            model = "Javor_Domed"
        occupied.append(p)
        vegetation.append((p.x, p.y, ground.z(p.x, p.y), model, .85, rng.uniform(-math.pi, math.pi),
                           "mapped" if "osm_id" in meta or "mapped trunk" in meta.get("placement_confidence", "") else
                           "candidate", height))
    canopy_total = 0
    for p, crown in ortho_canopies():
        clearance = min(3.2, crown * .41)
        if STATION.distance(p) < clearance or len(blockers.query(p.buffer(clearance), predicate="intersects")):
            continue
        if any(q.distance(p) < max(4.5, crown * .85) for q in occupied):
            continue
        occupied.append(p)
        height = min(9.4, crown * 1.31 + .65)
        variety = "Javor_Domed" if crown >= 4.1 else "Okrasny_Kompaktni"
        vegetation.append((p.x, p.y, ground.z(p.x, p.y), variety, 1, rng.uniform(-math.pi, math.pi),
                           "ČÚZK orthophoto canopy candidate", height))
        canopy_total += 1
    zones = Counter({"ČÚZK orthophoto canopy candidate": canopy_total})
    ground_tints = []
    for geometry, attrs in areas:
        kind = attrs.get("landuse") or attrs.get("natural") or attrs.get("leisure") or attrs.get("class")
        for poly in polygons(geometry):
            kind = kind or "unknown"
            ground_tints.append((kind, [list(poly.exterior.coords), *[list(r.coords) for r in poly.interiors]]))
            if kind not in {"forest", "wood", "orchard", "scrub"}:
                continue
            step = 9 if kind in {"wood", "forest"} else 13
            low_x, low_y, high_x, high_y = poly.bounds
            for y in range(math.floor(low_y), math.ceil(high_y), step):
                for x in range(math.floor(low_x), math.ceil(high_x), step):
                    p = Point(x + rng.uniform(0, step), y + rng.uniform(0, step))
                    if not poly.contains(p) or len(blockers.query(p.buffer(1.7), predicate="intersects")) or any(
                            q.distance(p) < 5.2 for q in occupied):
                        continue
                    occupied.append(p)
                    species = rng.choice(forest_species) if kind != "scrub" else "Dense_Shrub"
                    vegetation.append((p.x, p.y, ground.z(p.x, p.y), species, rng.uniform(.72, 1.18),
                                       rng.uniform(-math.pi, math.pi), f"mapped {kind} region", None))
                    zones[kind] += 1
    water_mesh = []
    for geom, meta in waters:
        for poly in polygons(geom):
            dense = poly.segmentize(3)
            z = float(np.median([ground.z(x, y) for x, y in dense.exterior.coords])) + .05
            water_mesh.append((meta.get("name") or "Vodní plocha OSM", z, tris(dense)))
    return vegetation, ground_tints, water_mesh, dict(zones), rejected


def palette(ground, land):
    colors = {"farmland": (.25, .20, .09), "meadow": (.19, .25, .085), "grass": (.15, .235, .085),
              "forest": (.105, .135, .049), "wood": (.092, .124, .044), "orchard": (.16, .205, .082),
              "residential": (.19, .215, .105), "industrial": (.23, .216, .155),
              "retail": (.22, .21, .144), "scrub": (.14, .18, .066), "pitch": (.17, .24, .085)}
    x, y = np.meshgrid(ground.x, ground.y)
    tint = np.empty((*x.shape, 3), dtype=np.float32)
    tint[:] = (.16, .205, .08)
    for kind, (outer, *holes) in sorted(land, key=lambda a: -Polygon(a[1][0]).area):
        if kind in colors:
            tint[contains_xy(make_valid(Polygon(outer, holes)), x, y)] = colors[kind]
    multiplier = .94 + .067 * np.sin(.022 * x + .008 * y) + .05 * np.cos(.04 * y - .021 * x)
    return tint * multiplier[..., None]


def vehicle_layout(ground):
    lines, _ = roads.lines_for(ground.detail)
    station, _ = rail_features(ROOT, ground.detail, lines)
    selected = next(row for row in station["tracks"] if row["source_id"] == "49532513")
    best = LineString(selected["xy"])
    along = best.project(Point(928, 862))
    p = best.interpolate(along)
    prev, nxt = best.interpolate(along - 1), best.interpolate(along + 1)
    train = (p.x, p.y, math.atan2(prev.y - nxt.y, nxt.x - prev.x))
    drive = Point(914, 952)
    usable = [a["line"] for a in lines if a["kind"] == "roads" and
              a["osm"]["osm_id"] in roads.ROUTE and a["line"].length > 15]
    street = min(usable, key=lambda a: a.distance(drive))
    along = min(street.length - 4, max(4, street.project(drive)))
    p = street.interpolate(along)
    prev, nxt = sorted((street.interpolate(along - 2), street.interpolate(along + 2)), key=lambda a: -a.y)
    car = (p.x, p.y, math.atan2(prev.y - nxt.y, nxt.x - prev.x))
    return train, car


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ground = Ground()
    assets, footprints, overlaps, input_count = buildings(ground)
    surfaces, layers, roads_size, closed = road_layers(ground, footprints, args.out)
    plants, land, water, zones, rejected = landcover(ground, footprints, surfaces)
    np.savez_compressed(args.out / "terrain.npz", x=ground.x, y=ground.y, z=ground.heights, colors=palette(ground, land))
    train, car = vehicle_layout(ground)
    dump(args.out / "plan.json", {"geo": {"origin_en_bpv_m": ORIGIN, "horizontal_epsg": 25833, "vertical_epsg": 8357,
                                         "world_m": WORLD_SIZE, "detail_ue_m": DETAIL},
                                 "buildings": assets, "vegetation": plants, "landcover": land, "water": water,
                                 "road_materials": ROAD_MATERIALS, "train": train, "car": car})
    output_ids = {a["ruian_id"] for a in assets}
    assert input_count == len(output_ids) == 959, (input_count, len(output_ids))
    report = {"input_ruian_ids": input_count, "output_ruian_ids": len(output_ids),
              "detailed_footprint_parts": sum(a["detail_asset"] for a in assets),
              "proxy_footprint_parts": sum(not a["detail_asset"] for a in assets),
              "footprint_intersections_above_0_04m2": overlaps, "road_tiles": layers, "road_faces": roads_size,
              "closed_osm_geometry_keys": closed, "vegetation_instances": len(plants),
              "vegetation_by_osm_area": zones, "rejected_conflicting_plant_points": rejected,
              "terrain_shape": ground.heights.shape, "terrain_min_z_m": float(ground.heights.min()),
              "terrain_max_z_m": float(ground.heights.max())}
    dump(args.out / "geo_audit.json", report)
    print(f"PASS {len(output_ids)} RÚIAN ids, {roads_size} road faces, {len(plants)} plants")


if __name__ == "__main__":
    main()
