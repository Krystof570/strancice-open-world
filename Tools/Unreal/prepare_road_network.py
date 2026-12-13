"""Compile directed, collision-surface-checked traffic routes from the local OSM snapshot."""
import argparse
from collections import Counter, defaultdict
import heapq
import json
import math

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

from prepare_living_world import TARGET as PILOT, speed, xyz
from prepare_world import PAVED, REPO, Terrain, footprints, lines_for, surfaces, width

TARGET = REPO / "Unreal/Content/LivingWorld/RoadNetwork.json"
GOALS = {
    "square": (931, 953),
    "station": (917, 914),
    "hall": (834, 940),
    "village": (898, 1031),
    "school": (766, 982),
    "east": (983, 1065),
}


def allowed(row):
    tags = row["osm"]
    return (row["kind"] == "roads" and tags.get("highway") in {"tertiary", "unclassified", "residential", "living_street"}
            and (tags.get("surface") or "") in PAVED and width(tags) >= 3.
            and not any(tags.get(key) in {"no", "private", "destination", "customers"}
                        for key in ("access", "vehicle", "motor_vehicle", "motorcar")))


def build_lanes(terrain, lines, driving, exclusion):
    sources = []
    counts = Counter()
    for row in lines:
        if not allowed(row):
            continue
        coords = list(dict.fromkeys((round(x, 3), round(y, 3)) for x, y in row["line"].coords))
        if len(coords) < 2:
            continue
        sources.append((row, coords))
        counts.update(set(coords))
    lanes = []
    nodes = set()
    for row, coords in sources:
        tags = row["osm"]
        both = tags.get("oneway") not in {"yes", "1", "true", "-1"} and tags.get("junction") != "roundabout"
        cut = [0] + [i for i in range(1, len(coords) - 1) if counts[coords[i]] > 1] + [len(coords) - 1]
        for i, j in zip(cut, cut[1:]):
            chunk = coords[i:j+1]
            if LineString(chunk).length < 1:
                continue
            directions = [(1, chunk), (-1, chunk[::-1])] if both else (
                [(-1, chunk[::-1])] if tags.get("oneway") == "-1" else [(1, chunk)])
            for direction, points in directions:
                center = LineString(points)
                offset = min(1.40, width(tags) / 4) if both else 0
                result = []
                for k in range(math.ceil(center.length / 1.5) + 1):
                    distance = min(k * 1.5, center.length)
                    p = center.interpolate(distance)
                    a, b = [center.interpolate(min(center.length, max(0, distance + value))) for value in (-.7, .7)]
                    span = math.hypot(b.x - a.x, b.y - a.y)
                    side = offset * min(distance, center.length - distance, 4.) / 4.
                    result.append(Point(p.x - (b.y - a.y) / span * side, p.y + (b.x - a.x) / span * side))
                envelope = LineString(result).buffer(.90)
                grade = max(abs(terrain.z(a.x, a.y) - terrain.z(b.x, b.y)) / a.distance(b)
                            for a, b in zip(result, result[1:]))
                if grade > .25 or not driving.covers(envelope) or exclusion.intersects(envelope):
                    continue
                ident = f"{row['key']}:{i}:{direction}"
                lanes.append(dict(id=ident, way=row["key"], name=tags.get("name", ""),
                                  start=points[0], end=points[-1], both=both, length=LineString(result).length,
                                  priority=2 if tags.get("highway") == "tertiary" else 1, speed_kmh=speed(tags),
                                  points=[xyz(terrain, p, .13) for p in result]))
                nodes.update((points[0], points[-1]))
    return lanes, nodes


def shortest(graph, start, end, previous=None, following=None):
    """Include approach identity so a return or joining itinerary cannot make an immediate U-turn."""
    origin = (start, previous["start"] if previous else None)
    work, costs, parents = [(0., 0, origin)], {origin: 0.}, {}
    serial = 0
    while work:
        cost, _, key = heapq.heappop(work)
        if costs[key] != cost:
            continue
        node, came_from = key
        if node == end and (following is None or came_from != following["end"]):
            result = []
            while key != origin:
                key, lane = parents[key]
                result.append(lane)
            return result[::-1]
        for lane in graph.get(node, ()):
            if lane["end"] == came_from:
                continue
            target = (lane["end"], node)
            next_cost = cost + lane["length"] / lane["speed_kmh"]
            if next_cost >= costs.get(target, math.inf):
                continue
            costs[target] = next_cost
            parents[target] = key, lane
            serial += 1
            heapq.heappush(work, (next_cost, serial, target))
    return []


def waypoints(path, junctions):
    result = []
    for lane in path:
        points = lane["points"]
        last = points[-1]
        for i, point in enumerate(points[:-1]):
            # The approach and exit share a reservation zone, even when two lanes converge.
            entry = junctions.get(lane["start"], 0) if math.dist(point[:2], points[0][:2]) <= 4. else 0
            if math.dist(points[i + 1][:2], last[:2]) <= 4.:
                entry = junctions.get(lane["end"], 0) or entry
            result.append([*point, lane["speed_kmh"], entry, lane["priority"]])
    return result + [result[0]]


def generate():
    terrain = Terrain()
    safe, unsafe = lines_for(terrain)
    physical = surfaces(terrain, safe, unsafe, footprints())
    paved = physical["Asphalt"].union(physical["Setts"]).buffer(.025)
    rail = unary_union([row["line"] for row in safe if row["kind"] == "rail"]).buffer(1.25)
    lanes, nodes = build_lanes(terrain, safe, paved, physical["Barrier"].union(rail))
    graph = defaultdict(list)
    connections = defaultdict(set)
    for lane in lanes:
        graph[lane["start"]].append(lane)
        connections[lane["start"]].add(lane["end"])
        connections[lane["end"]].add(lane["start"])
    junctions = {node: i + 1 for i, node in enumerate(sorted(node for node in nodes if len(connections[node]) >= 3))}

    output = []
    for name in sorted(GOALS):
        for other in sorted(GOALS):
            if name >= other:
                continue
            targets = []
            for key in (name, other):
                candidates = sorted((node for node in nodes if len(connections[node]) >= 2),
                                    key=lambda node: (math.dist(node, GOALS[key]), node))
                targets.append([node for node in candidates if math.dist(node, GOALS[key]) <= 55.][:3])
            best = None
            for start in targets[0]:
                for end in targets[1]:
                    if start == end:
                        continue
                    outward = shortest(graph, start, end)
                    if not outward:
                        continue
                    home = shortest(graph, end, start, previous=outward[-1], following=outward[0])
                    if not home:
                        continue
                    path = outward + home
                    distance = sum(lane["length"] for lane in path)
                    score = math.dist(start, GOALS[name]) + math.dist(end, GOALS[other]) + distance * .05
                    if distance >= 100. and (best is None or score < best[0]):
                        best = score, distance, path
            if best:
                _, length, path = best
                output.append(dict(id=f"{name}-{other}", destinations=[name, other], length_m=round(length, 2),
                                   lanes=[lane["id"] for lane in path], points=waypoints(path, junctions)))
    if len(output) < 3:
        raise ValueError("Insufficient verified through routes")
    used = {key for route in output for key in route["lanes"]}
    pilot = []
    for lane in json.loads(PILOT.read_text(encoding="utf-8"))["lanes"]:
        for point in lane["points"][:-1]:
            nearest = min(junctions, key=lambda node: math.dist(point[:2], node))
            junction = junctions[nearest] if math.dist(point[:2], nearest) <= 5. else 0
            pilot.append([*point, lane["speed_kmh"], junction, 1])
    return dict(schema=1, origin_en_bpv=[475997, 5533933, 425], routes=output, pilot=pilot + [pilot[0]],
                lanes=[lane for lane in lanes if lane["id"] in used],
                junctions=[dict(id=i, point=list(p)) for p, i in junctions.items()],
                provenance="ČÚZK CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = generate()
    content = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    if args.verify:
        if TARGET.read_text(encoding="utf-8").replace("\r\n", "\n") != content:
            raise SystemExit("Road network snapshot is stale")
    else:
        TARGET.write_text(content, encoding="utf-8")
    print(f"PASS {len(data['routes'])} through routes, {len(data['lanes'])} directed lanes")


if __name__ == "__main__":
    main()
