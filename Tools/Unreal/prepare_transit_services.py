"""Reproduce the two in-game services from checked OSM ways and stop records."""
import argparse
import json

from shapely.geometry import LineString, Point
from shapely.ops import substring

from prepare_living_world import xyz
from prepare_world import REPO, Terrain, footprints, lines_for, surfaces

TARGET = REPO / "Unreal/Content/LivingWorld/TransitServices.json"


def generate():
    terrain = Terrain()
    safe, unsafe = lines_for(terrain)
    ways = {row["key"]: row["line"] for row in safe}
    locations = {row["id"]: row for row in json.loads(
        (REPO / "Geo/RealLocations/locations.json").read_text(encoding="utf-8"))["locations"]}
    physical = surfaces(terrain, safe, unsafe, footprints())

    def stop(identifier):
        record = locations[identifier]
        x, y, _ = record["ue_cm"]
        return Point(x / 100, y / 100)

    bus_ids = ["str-bus-strancice-zeleznicni-stanice-2", "str-bus-strancice-zeleznicni-stanice-3"]
    bus_ways = ["roads:1516078124:0", "roads:1518976250:0"]
    route = [ways[key] for key in bus_ways]
    junction = route[0].coords[-1]
    if Point(route[1].coords[-1]).distance(Point(junction)) > .075:
        raise ValueError("Transit roads no longer meet at the mapped junction")
    a, b = [line.project(stop(ident)) for line, ident in zip(route, bus_ids)]
    if any(line.distance(stop(ident)) > 8 for line, ident in zip(route, bus_ids)):
        raise ValueError("Mapped bus stop is too far from the service road")
    first, second = substring(route[0], a, route[0].length), substring(route[1], route[1].length, b)
    bus = LineString(list(first.coords) + list(second.coords)[1:])
    paved = physical["Asphalt"].union(physical["Setts"])
    if not paved.buffer(.025).covers(bus.buffer(1.3)) or bus.buffer(1.3).intersects(physical["Barrier"]):
        raise ValueError("Bus corridor is outside the checked paving or crosses a barrier")

    rail_way = "rail:49532513:0"
    rail = ways[rail_way]
    station_id = "str-nadrazi"
    station = stop(station_id)
    if rail.distance(station) > 4:
        raise ValueError("Station reference is not near the mapped track")
    station_at = rail.project(station)
    if min(station_at, rail.length - station_at) < 70:
        raise ValueError("Insufficient line on each side of the station reference")

    def points(line, lift):
        return [xyz(terrain, Point(p), lift) for p in line.segmentize(2).coords]

    def make_stop(identifier, label):
        return dict(id=identifier, name=label, ue_m=xyz(terrain, stop(identifier), .21))

    return dict(schema=1, fictional_schedule=True, services=[
        dict(id="bus", title="Pomezí · nádražní spoj", source_ways=bus_ways,
             stops=[make_stop(bus_ids[0], "Nádraží · Hrdinů"), make_stop(bus_ids[1], "Nádraží · Průmyslová")],
             points=points(bus, .13), intermediate=0., first_minute=360, last_minute=1320,
             headway=24., travel=16., dwell=4., ride_enabled=True,
             elevation="sampled-road-surface"),
        dict(id="train", title="Vltava · průjezd Strančicemi", source_ways=[rail_way],
             stops=[make_stop(station_id, "Strančice · nádraží")], points=points(rail, .32),
             intermediate=round(station_at / rail.length, 6), first_minute=390, last_minute=1320,
             headway=58., travel=49., dwell=5., ride_enabled=False,
             elevation="visual-proxy-only", clearance_verified=False),
    ], provenance="ČÚZK CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = generate()
    content = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    if args.verify:
        if TARGET.read_text(encoding="utf-8").replace("\r\n", "\n") != content:
            raise SystemExit("Transit service snapshot is stale")
    else:
        TARGET.write_text(content, encoding="utf-8")
    print("PASS mapped bus connector and visual-only Strančice rail alignment")


if __name__ == "__main__":
    main()
