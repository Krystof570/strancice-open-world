"""Prepare the centre road geometry, route metadata and map textures outside Unreal."""

import argparse
import json
import math
from pathlib import Path
import sqlite3

from PIL import Image, ImageDraw
from shapely import constrained_delaunay_triangles, from_wkb
from shapely.affinity import affine_transform, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[2]
GEO = REPO / "Geo/Processed"
DEFAULT_OUTPUT = REPO / "Unreal/Saved/Strancice/Geo"
ROUTE = (
    "122861819", "375925637", "1525239669", "171880192",
    "706995357", "375928033", "375928035", "129004600",
)
ROAD_WIDTH = {"secondary": 7.0, "tertiary": 6.2, "residential": 5.2, "unclassified": 5.0, "service": 3.6}
ACCESS_CLOSED = {"no", "private"}
PAVED = {"asphalt", "concrete", "paved", "paving_stones", "sett", ""}
STONE = {"paving_stones", "sett"}
COLORS = {
    "Asphalt": "#6a7278", "Setts": "#8f9697", "Walk": "#929d9e", "Curb": "#9da8aa",
    "Ballast": "#4b4d51", "Track": "#72828d", "Marking": "#a7e7d5", "Barrier": "#d2ab67",
}
LIFT = {"Asphalt": .13, "Setts": .13, "Walk": .21, "Curb": .25, "Ballast": .22, "Track": .32, "Marking": .16, "Barrier": 1.08}
NON_COLLIDING = {"Marking", "Ballast", "Track"}


class Terrain:
    def __init__(self):
        cfg = json.loads((GEO / "geodata_manifest.json").read_text(encoding="utf-8"))["detail"]
        self.west, self.north = (v / 100 for v in cfg["northwest_vertex_cm"][:2])
        self.step, self.size = cfg["sample_spacing_m"], cfg["samples"]
        span = self.step * (self.size - 1)
        self.east, self.south = self.west + span, self.north + span
        self.bounds = box(self.west, self.north, self.east, self.south)
        self.image = Image.open(GEO / "Centrum_500m_UE16.png")
        if self.image.size != (self.size, self.size):
            raise ValueError("Unexpected centre heightmap dimensions")
        self.heights = self.image.load()
        self.zscale = cfg["z_scale"] / 12800

    def grid(self, x, y):
        return ((x - self.west) / self.step, (y - self.north) / self.step)

    def z(self, x, y):
        u, v = self.grid(x, y)
        i = min(max(math.floor(u), 0), self.size - 2)
        j = min(max(math.floor(v), 0), self.size - 2)
        a, b = u - i, v - j
        nw, ne = self.heights[i, j], self.heights[i + 1, j]
        sw, se = self.heights[i, j + 1], self.heights[i + 1, j + 1]
        height = (1 - b) * ((1 - a) * nw + a * ne) + b * ((1 - a) * sw + a * se)
        return (height - 32768) * self.zscale

    def raster_cell(self, i, j):
        x, y = self.west + i * self.step, self.north + j * self.step
        return box(x, y, x + self.step, y + self.step)


def parts(geometry, kind):
    if geometry.is_empty:
        return
    if isinstance(geometry, kind):
        yield geometry
    elif hasattr(geometry, "geoms"):
        for member in geometry.geoms:
            yield from parts(member, kind)


def areas(table):
    envelope_size = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
    # These are the two fixed, independently licensed OSM area layers used here.
    sql = {
        "parking": "SELECT geom FROM parking WHERE detail=1 ORDER BY fid",
        "platforms": "SELECT geom FROM platforms WHERE detail=1 ORDER BY fid",
    }[table]
    with sqlite3.connect(f"{(GEO / 'strancice_osm.gpkg').as_uri()}?mode=ro", uri=True) as db:
        return [affine_transform(from_wkb(blob[8 + envelope_size[(blob[3] >> 1) & 7]:]),
                                 [1, 0, 0, -1, -475997, 5533933]) for (blob,) in db.execute(sql)]


def footprints():
    buildings = json.loads((GEO / "building_shells.json").read_text(encoding="utf-8"))
    polys = []
    for record in buildings:
        outer, *holes = [
            [(x, -y) for x, y in ring] for ring in record["rings_blender_m"]
        ]
        polys.append(Polygon(outer, holes))
    return unary_union(polys)


def width(tags):
    # OSM widths are metres unless explicitly expressed in another unit.
    tagged = str(tags.get("width", "")).strip().removesuffix(" m").replace(",", ".")
    try:
        metres = float(tagged)
        if 1 <= metres <= 16:
            return metres
    except ValueError:
        pass
    if tags.get("highway") in {"pedestrian", "living_street"}:
        return 3.0
    if tags.get("highway") in {"footway", "cycleway", "path"}:
        return 1.65
    if tags.get("oneway") in {"yes", "-1"} or str(tags.get("lanes")) == "1":
        return 3.7
    return ROAD_WIDTH.get(tags.get("highway"), 2.8)


def unsafe(record):
    tags = record["osm"]
    return (any(tags.get(k) not in (None, "", "no", "0") for k in ("bridge", "tunnel", "layer"))
            or tags.get("highway") == "steps" or tags.get("access") in ACCESS_CLOSED)


def lines_for(terrain):
    records = json.loads((GEO / "surface_alignment_ue_cm.json").read_text(encoding="utf-8"))
    safe, closed = [], []
    for record in records:
        if record["kind"] not in {"roads", "paths", "rail"}:
            continue
        coords = [(x / 100, y / 100) for x, y, _ in record["points_cm"]]
        for i, line in enumerate(parts(LineString(coords).intersection(terrain.bounds), LineString)):
            if line.length >= 1:
                entry = {**record, "line": line, "key": record["feature_key"] + (f":{i}" if i else "")}
                (closed if unsafe(record) else safe).append(entry)
    return safe, closed


def network(terrain, lines):
    # Match endpoints to a known path, including a junction lying inside its OSM way.
    edges = [r for r in lines if r["kind"] in {"roads", "paths"}]
    result = []
    for record in edges:
        line, tags = record["line"], record["osm"]
        links = []
        for point in (Point(line.coords[0]), Point(line.coords[-1])):
            links.append(sorted(other["key"] for other in edges if other is not record
                                and other["kind"] == record["kind"] and other["line"].distance(point) <= .075))
        result.append({
            "key": record["key"], "name": tags.get("name", ""), "kind": record["kind"],
            "oneway": tags.get("oneway", ""), "width_cm": width(tags) * 100,
            "osm": tags, "reference": record["reference"], "connections": links,
            "points_cm": [[round(100 * x, 3), round(100 * y, 3), round(100 * (terrain.z(x, y) + (LIFT["Asphalt"] if record["kind"] == "roads" else LIFT["Walk"])), 3)]
                          for x, y in line.segmentize(1.0).coords],
        })
    return result


def route_check(terrain, lines, buildings):
    by_key = {r["key"]: r for r in lines}
    route = [by_key[f"roads:{osm_id}:0"]["line"] for osm_id in ROUTE]
    for first, following in zip(route, route[1:] + route[:1]):
        if Point(first.coords[-1]).distance(Point(following.coords[0])) > .075:
            raise ValueError("The test route is not a continuous directed loop")
    joined = LineString([xy for line in route for xy in list(line.coords)[:-1]] + [route[0].coords[0]])
    clearance = joined.distance(buildings)
    if clearance < 1.3:
        raise ValueError(f"Building in the route envelope: {clearance:.2f} m")
    samples = list(joined.segmentize(2).coords)
    grades = [abs(terrain.z(*a) - terrain.z(*b)) / math.dist(a, b)
              for a, b in zip(samples, samples[1:]) if math.dist(a, b) > .3]
    if max(grades) > .23:
        raise ValueError("Test route exceeds 23% sampled grade")
    return joined, {"length_m": round(joined.length, 2), "max_grade_percent": round(100 * max(grades), 2),
                    "min_centerline_building_clearance_m": round(clearance, 2)}


def end_barrier(line, at_start, span):
    a, b = line.coords[0:2] if at_start else list(line.coords)[-1:-3:-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    x, y = a[0] + dx / length * .35, a[1] + dy / length * .35
    px, py = dy / length * span / 2, -dx / length * span / 2
    return LineString([(x - px, y - py), (x + px, y + py)]).buffer(.12, cap_style="flat")


def surfaces(terrain, lines, closed, buildings):
    asphalt, setts, paths, kerbs, ballast, track, markings, barriers = ([] for _ in range(8))
    # Station platforms and railway lines remain visible reference surfaces.
    # Exclude paths touching the platform or crossing an active track.
    platforms = unary_union(areas("platforms"))
    railways = unary_union([r["line"] for r in lines if r["kind"] == "rail"
                            and r["osm"].get("railway") != "disused"])
    off_limits = platforms.buffer(.45).union(railways.buffer(2.0))
    parking = unary_union(areas("parking"))
    for record in lines:
        line, tags, kind = record["line"], record["osm"], record["kind"]
        metres = width(tags)
        if kind == "rail":
            ballast.append(line.buffer(1.60))
            for offset in (-.7175, .7175):
                track.append(line.offset_curve(offset).buffer(.037))
            continue
        surface = tags.get("surface") or ""
        shape = line.buffer(metres / 2, quad_segs=5)
        if kind == "paths" or surface not in PAVED:
            paths.append(shape.difference(off_limits))
            continue
        (setts if surface in STONE else asphalt).append(shape)
        if tags.get("sidewalk") in {"both", "left", "right", "yes"}:
            sides = {"left": (-1,), "right": (1,)}.get(tags["sidewalk"], (-1, 1))
            for side in sides:
                curb = line.offset_curve(side * metres / 2)
                kerbs.append(curb.buffer(.10, cap_style="flat"))
                paths.append(line.offset_curve(side * (metres / 2 + .75)).buffer(.67, cap_style="flat"))
        # Restrained guidance along the main two-way section, clear of junctions.
        if tags.get("highway") == "tertiary" and tags.get("oneway") not in {"yes", "-1"} and tags["osm_id"] in ROUTE:
            for d in range(9, int(line.length) - 8, 8):
                piece = LineString([line.interpolate(d), line.interpolate(d + 2.4)])
                markings.append(piece.buffer(.052, cap_style="flat"))
    for record in closed:
        line, tags = record["line"], record["osm"]
        if tags.get("bridge") not in (None, "", "no") or tags.get("tunnel") not in (None, "", "no"):
            for start in (True, False):
                barriers.append(end_barrier(line, start, width(tags) + .5))

    # A continuous barrier behind the prototype station forecourt keeps rail access out of the route.
    south_edge = LineString([(862, 881.9), (893, 883.3), (909, 884.1), (933, 884.8), (953, 885.9)])
    barriers.append(south_edge.buffer(.12, cap_style="flat"))
    # Cover the end of the modelled detail terrain without extending the two landscapes into one another.
    barriers.append(terrain.bounds.buffer(-1.5).boundary.buffer(.16, join_style="mitre"))

    clear = terrain.bounds.difference(buildings.buffer(.04))
    asphalt = unary_union([parking, *asphalt]).difference(off_limits)
    setts = unary_union(setts).difference(asphalt).difference(off_limits)
    driving = asphalt.union(setts)
    # Paved OSM paths plus small surface curb strips where a sidewalk is tagged.
    paths = unary_union(paths).difference(driving).difference(off_limits)
    kerbs = unary_union(kerbs).intersection(paths.buffer(.03))
    paint = unary_union(markings).intersection(asphalt.buffer(-.15))
    physical = {
        "Asphalt": asphalt, "Setts": setts, "Walk": paths, "Curb": kerbs, "Marking": paint,
        "Barrier": unary_union(barriers), "Ballast": unary_union(ballast), "Track": unary_union(track),
    }
    return {key: geometry.intersection(clear) for key, geometry in physical.items()}


def mesh_tiles(terrain, surfaces):
    """Triangulate at the Landscape grid to keep visible and collision heights together."""
    for kind, geometry in surfaces.items():
        tile_size = 126
        for row in range(4):
            for col in range(4):
                first_i, first_j = col * tile_size, row * tile_size
                x0 = terrain.west + first_i * terrain.step
                y0 = terrain.north + first_j * terrain.step
                x1, y1 = x0 + tile_size * terrain.step, y0 + tile_size * terrain.step
                tile = geometry.intersection(box(x0, y0, x1, y1))
                if tile.is_empty:
                    continue
                vertices, faces, indices = [], [], {}

                def vertex(x, y, lift):
                    point = (round(x - x0, 5), round(y - y0, 5), round(terrain.z(x, y) + lift, 5))
                    if point not in indices:
                        indices[point] = len(vertices)
                        vertices.append(point)
                    return indices[point]

                def add_face(coords, lift):
                    face = [vertex(x, y, lift) for x, y in coords]
                    if len(set(face)) == len(face):
                        faces.append(face)

                # Iterating populated polygon bounds avoids sweeping the whole landscape for narrow strips.
                cells = {}
                for polygon in parts(tile, Polygon):
                    xmin, ymin, xmax, ymax = polygon.bounds
                    g0, h0 = terrain.grid(xmin, ymin)
                    g1, h1 = terrain.grid(xmax, ymax)
                    for j in range(max(first_j, math.floor(h0)), min(first_j + tile_size, math.ceil(h1))):
                        for i in range(max(first_i, math.floor(g0)), min(first_i + tile_size, math.ceil(g1))):
                            cut = polygon.intersection(terrain.raster_cell(i, j))
                            for fragment in parts(cut, Polygon):
                                if fragment.area >= .00008:
                                    cells.setdefault((i, j), []).append(fragment)
                for fragments in cells.values():
                    for fragment in fragments:
                        for triangle in parts(constrained_delaunay_triangles(fragment), Polygon):
                            if triangle.area >= .00008:
                                add_face(list(orient(triangle, sign=1).exterior.coords)[:3], LIFT[kind])
                if kind in {"Barrier", "Curb"}:
                    edges = geometry.boundary.intersection(box(x0, y0, x1, y1))
                    for edge in parts(edges, LineString):
                        coords = list(edge.segmentize(terrain.step).coords)
                        for a, b in zip(coords, coords[1:]):
                            face = [vertex(*a, -.12), vertex(*b, -.12),
                                    vertex(*b, LIFT[kind]), vertex(*a, LIFT[kind])]
                            if len(set(face)) == 4:
                                faces.append(face)
                if faces:
                    yield {"name": f"SM_{kind}_{col:02}_{row:02}", "kind": kind, "origin_cm": [x0 * 100, y0 * 100, 0],
                           "collision": kind not in NON_COLLIDING, "vertices": vertices, "faces": faces}


def texture_maps(output, terrain, physical, buildings, route):
    with Image.open(GEO / "Centrum_ortofoto_CUZK.tif") as ortho:
        if ortho.size != (2000, 2000):
            raise ValueError(f"Unexpected orthophoto dimensions: {ortho.size}")
        ortho.convert("RGB").resize((2048, 2048), Image.Resampling.BICUBIC).save(output / "Ortho.png")
    size = 1024
    image = Image.new("RGB", (size, size), "#212e34")
    draw = ImageDraw.Draw(image)

    def xy(x, y):
        return ((x - terrain.west) / (terrain.east - terrain.west) * size,
                (y - terrain.north) / (terrain.south - terrain.north) * size)

    def filled(geometry, color):
        mask = Image.new("L", image.size)
        brush = ImageDraw.Draw(mask)
        for polygon in parts(geometry, Polygon):
            brush.polygon([xy(x, y) for x, y in polygon.exterior.coords], fill=255)
            for hole in polygon.interiors:
                brush.polygon([xy(x, y) for x, y in hole.coords], fill=0)
        image.paste(color, mask=mask)

    for layer in ("Ballast", "Track", "Asphalt", "Setts", "Walk"):
        filled(physical[layer], COLORS[layer])
    filled(buildings, "#495a61")
    draw.line([xy(x, y) for x, y in route.coords], fill="#77c8b3", width=4, joint="curve")
    image.save(output / "T_StranciceMinimap.png")


def placements(terrain, buildings, physical):
    # The car is inside OSM parking way 1205963457 and players start in public space.
    records = [
        ("Car", "vehicle", 912.7, 972.6, 143, .20, None),
        ("PlayerStart_Namesti", "start", 916.5, 974.0, 203, 1.15, None),
        ("PlayerStart_Sokolovna", "start", 828.0, 913.8, 35, 1.15, None),
        ("PlayerStart_Nadrazi", "start", 900.0, 894.0, 285, 1.15, None),
        ("Info_Namesti", "info", 937, 968, 0, .28, ["Náměstí Emila Kolbena", "Centrum obce a výchozí bod místního okruhu. Na mapě hry je okruh vyznačen tyrkysově."]),
        ("Info_Nadrazi", "info", 910, 891.5, 0, .28, ["Nádraží Strančice", "Veřejný přístup od Sokolské. Kolejiště a výškově neověřené trasy zůstávají uzavřené."]),
    ]
    result = []
    for name, kind, x, y, yaw, clearance, content in records:
        point = Point(x, y)
        if buildings.distance(point) < (2.5 if kind == "vehicle" else 1.2):
            raise ValueError(f"{name} intersects a building clearance envelope")
        surface = max((LIFT[layer] for layer in ("Asphalt", "Setts", "Walk") if physical[layer].covers(point)),
                      default=0)
        if kind == "vehicle" and not surface:
            raise ValueError("Vehicle spawn must have a paved surface")
        result.append({"name": name, "kind": kind, "location_cm": [x * 100, y * 100, (terrain.z(x, y) + surface + clearance) * 100],
                       "yaw": yaw, "text": content})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    terrain = Terrain()
    buildings = footprints()
    lines, closed = lines_for(terrain)
    route, report = route_check(terrain, lines, buildings)
    physical = surfaces(terrain, lines, closed, buildings)
    driving = physical["Asphalt"].union(physical["Setts"])
    if route.difference(driving).length > .01 or route.intersection(physical["Barrier"]).length > .01:
        raise ValueError("The test route intersects a closure or leaves the generated road surface")
    texture_maps(args.output, terrain, physical, buildings, route)
    placements_data = placements(terrain, buildings, physical)
    mesh_manifest = []
    source = args.output / "road_meshes.jsonl"
    with source.open("w", encoding="utf-8") as file:
        for mesh in mesh_tiles(terrain, physical):
            vertices, faces = mesh.pop("vertices"), mesh.pop("faces")
            mesh["bounds_cm"] = [[round(100 * bound(axis), 2) for axis in zip(*vertices)]
                                 for bound in (min, max)]
            print(json.dumps({"name": mesh["name"], "vertices": vertices, "faces": faces},
                             separators=(",", ":")), file=file)
            mesh_manifest.append(mesh)
    network_data = network(terrain, lines)
    manifest = {
        "meshes": mesh_manifest, "splines": network_data, "placements": placements_data,
        "ordered_route_osm_ids": ROUTE, "route_qa": report,
        "closed": [{"key": r["key"], "osm": r["osm"]} for r in closed],
    }
    (args.output / "world_import.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PASS route {report}, {len(mesh_manifest)} mesh tiles, {len(network_data)} splines, "
          f"{len(placements_data)} placements, {len(closed)} excluded ways")


if __name__ == "__main__":
    main()
