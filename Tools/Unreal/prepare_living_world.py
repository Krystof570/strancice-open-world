"""Compile the V0.5 pilot routes from the existing OSM and terrain snapshot."""
import argparse
import json
import math
from pathlib import Path
import re

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

from prepare_world import REPO, ROUTE, Terrain, areas, footprints, lines_for, network, parts, route_check, surfaces

TARGET = REPO / "Unreal/Content/LivingWorld/Routes.json"


def xyz(terrain, point, lift):
    return [round(point.x, 3), round(point.y, 3), round(terrain.z(point.x, point.y) + lift, 3)]


def speed(tags):
    value = str(tags.get("maxspeed", ""))
    match = re.fullmatch(r"(\d+(?:\.\d+)?)(?:\s*km/h)?", value.strip())
    return min(30, float(match[1])) if match else 30


def lanes(terrain, ways, driving, barrier):
    by_id = {way["osm"]["osm_id"]: way for way in ways if way["kind"] == "roads" and way["osm"]["osm_id"] in ROUTE}
    result = []
    for identifier in ROUTE:
        row = by_id[identifier]
        if row["oneway"] == "-1":
            raise ValueError(f"{identifier} runs against the pilot loop direction")
        points = [(p[0] / 100, p[1] / 100) for p in row["points_cm"]]
        line = LineString(points)
        width = row["width_cm"] / 100
        offset = 0 if row["oneway"] in {"yes", "1", "true"} else min(1.25, width / 4)
        if identifier == "375928035":
            # Keep the pilot lane clear of the existing station barrier.
            offset = -.65
        aligned = []
        for i in range(math.ceil(line.length / 1.5) + 1):
            d = min(i * 1.5, line.length)
            point = line.interpolate(d)
            a, b = [line.interpolate(min(line.length, max(0, d + s))) for s in (-.6, .6)]
            norm = math.hypot(b.x - a.x, b.y - a.y)
            taper = min(d, line.length - d, 4) / 4
            side = offset * taper
            candidate = Point(point.x - (b.y - a.y) / norm * side, point.y + (b.x - a.x) / norm * side)
            aligned.append(candidate)
        envelope = LineString(aligned).buffer(.90)
        if not driving.buffer(.02).covers(envelope) or envelope.intersects(barrier):
            raise ValueError(f"Pilot lane leaves the certified road surface: {identifier}")
        result.append(dict(id=identifier, name=row["name"], width=round(width, 3),
                           oneway=bool(row["oneway"]), speed_kmh=speed(row["osm"]),
                           speed_source="pilot_cap_30" if not row["osm"].get("maxspeed") else "osm_with_pilot_cap",
                           points=[xyz(terrain, p, .13) for p in aligned]))
    return result


def footways(terrain, walk, driving, barriers, geofeatures):
    # The playable pilot stays near the station, square and test loop.
    walk = walk.intersection(box(740, 885, 980, 1035)).difference(barriers.buffer(.25)).buffer(-.20).simplify(.025)
    triangles = sorted(parts(constrained_delaunay_triangles(walk), Polygon),
                       key=lambda p: (p.centroid.x, p.centroid.y))
    nodes = [p.centroid for p in triangles]
    edges = []
    borders = {}
    for i, triangle in enumerate(triangles):
        ring = list(triangle.exterior.coords)
        for a, b in zip(ring, ring[1:]):
            key = tuple(sorted((a, b)))
            if key in borders:
                edges.append([borders[key], i, xyz(terrain, LineString(key).interpolate(.5, normalized=True), .21), ""])
            else:
                borders[key] = i

    excluded = []
    crossings = []
    for feature in geofeatures:
        properties = feature["properties"]
        if properties["kind"] != "crossing":
            continue
        e, n = feature["geometry"]["coordinates"]
        center = Point(e - 475997, 5533933 - n)
        yaw = math.radians(properties["axis_ue_yaw_deg"])
        dx, dy = -math.sin(yaw), math.cos(yaw)
        sides = []
        for sign in (-1, 1):
            side = LineString((center, (center.x + sign * 13 * dx, center.y + sign * 13 * dy)))
            candidates = list(parts(walk.intersection(side), LineString))
            if not candidates:
                break
            first = min(candidates, key=lambda p: p.distance(center))
            p = first.interpolate(min(.35, first.length / 2))
            match = next((i for i, triangle in enumerate(triangles) if triangle.buffer(1e-7).covers(p)), None)
            if match is None:
                break
            sides.append((match, p))
        identifier = properties["osm_id"]
        if len(sides) != 2 or sides[0][0] == sides[1][0]:
            excluded.append([identifier, "missing sidewalk connection"])
            continue
        (a, pa), (b, pb) = sides
        segment = LineString((pa, pb))
        if segment.intersects(barriers) or segment.intersection(driving).length < 2:
            excluded.append([identifier, "barrier or insufficient road intersection"])
            continue
        # Dedicated curb nodes keep the crossing segment distinct from normal walking.
        a_curb, b_curb = len(nodes), len(nodes) + 1
        nodes.extend((pa, pb))
        edges.extend([[a, a_curb, None, ""], [a_curb, b_curb, None, identifier], [b_curb, b, None, ""]])
        crossings.append(dict(id=identifier, nodes=[a_curb, b_curb], point=xyz(terrain, segment.centroid, .13)))
    if not crossings:
        raise ValueError("No accessible mapped crossing for the pedestrian pilot")
    return nodes, edges, crossings, excluded


def site_nodes(terrain, nodes, lane, anchors, barrier):
    line = LineString([p[:2] for row in lane for p in row["points"]])
    sites = []
    for identifier, label, coords in anchors:
        point = Point(coords)
        node = min(range(len(nodes)), key=lambda i: nodes[i].distance(point))
        node_point = nodes[node]
        if node_point.distance(point) > 18 or LineString([node_point, point]).intersects(barrier):
            raise ValueError(f"{identifier}: no safe waiting place")
        along = line.project(node_point)
        sites.append(dict(id=identifier, title=label, walk_node=node,
                          bus_m=round(along, 3), nearest_walk=xyz(terrain, node_point, .21)))
    return sites


def parking(terrain, lane, driving, barrier):
    route = LineString([p[:2] for row in lane for p in row["points"]])
    results = []
    for area in areas("parking"):
        stalls = driving.intersection(area).buffer(-1.35).difference(barrier.buffer(1.25))
        if stalls.is_empty or stalls.distance(route) > 18:
            continue
        entry, stall = nearest_points(route, stalls)
        segment = LineString([entry, stall])
        if segment.length < 2 or not driving.buffer(.025).covers(segment.buffer(.9)) or segment.intersects(barrier):
            continue
        results.append(dict(id=f"bay_{len(results)}", at_m=round(route.project(entry), 3),
                            points=[xyz(terrain, entry, .13), xyz(terrain, stall, .13)]))
    if not results:
        raise ValueError("No parking connector stays on the validated driving surfaces")
    return results


def generate():
    terrain = Terrain()
    buildings = footprints()
    safe, unsafe = lines_for(terrain)
    _, audit = route_check(terrain, safe, buildings)
    physical = surfaces(terrain, safe, unsafe, buildings)
    driving = physical["Asphalt"].union(physical["Setts"])
    barrier = physical["Barrier"]
    lane = lanes(terrain, network(terrain, safe), driving, barrier)
    features = json.loads((REPO / "Geo/Environment/placements.geojson").read_text(encoding="utf-8"))["features"]
    nodes, edges, crossings, excluded = footways(terrain, physical["Walk"], driving, barrier, features)

    tracks = next(f for f in features if f["properties"]["kind"] == "track_axis"
                  and f["properties"]["osm_id"] == "49532513")
    rail = LineString([(e - 475997, 5533933 - n) for e, n in tracks["geometry"]["coordinates"]])
    samples = [rail.interpolate(i / 48, normalized=True) for i in range(49)]
    # Display-only rail grade follows the prepared platform-area terrain reference.
    rail_points = [xyz(terrain, point, .32) for point in samples]
    anchors = [("square", "Náměstí", (918, 962)), ("station", "Nádraží", (908, 890)),
               ("hall", "Sokolovna", (846, 913)), ("market", "Tržiště", (914, 959))]
    sites = site_nodes(terrain, nodes, lane, anchors, barrier)
    return dict(schema=1, origin_en_bpv=[475997, 5533933, 425], route_m=audit["length_m"],
                provenance="ČÚZK CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0",
                lanes=lane, parking=parking(terrain, lane, driving, barrier),
                walk_nodes=[xyz(terrain, p, .21) for p in nodes], walk_edges=edges,
                crossings=crossings, excluded_crossings=excluded, sites=sites,
                transit=[
                    dict(id="bus", title="Okružní autobus", first=360, last=1379, every=18, travel=5, return_minutes=9, dwell=1,
                         from_site="square", to_site="station"),
                    dict(id="rail", title="Vltava", first=340, last=1390, every=20, travel=3, return_minutes=3, dwell=1,
                         from_site="station", to_site="station", points=rail_points, status="visual_only")],
                residents=[
                    dict(home="hall", work="station", depart=430, return_at=1020, mode="walk"),
                    dict(home="market", work="square", depart=500, return_at=1010, mode="walk"),
                    dict(home="square", work="station", depart=470, return_at=1005, mode="bus"),
                    dict(home="station", work="station", depart=455, return_at=1050, mode="rail")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=TARGET)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = generate()
    encoded = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    if args.verify:
        if args.output.read_text(encoding="utf-8") != encoded:
            raise ValueError("The committed Living World routes differ from the regenerated topology")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8", newline="\n")
    print(f"PASS {data['route_m']} m loop, {len(data['lanes'])} lanes, {len(data['walk_nodes'])} walk nodes, "
          f"{len(data['crossings'])} connected crossings, {len(data['parking'])} parking entries")


if __name__ == "__main__":
    main()
