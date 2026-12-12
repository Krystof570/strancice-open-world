#!/usr/bin/env python3
"""Kontrola databáze míst: ID, souřadnice, transformace, budovy, herní mapa, zdroje, kotvy."""
import json
import math
import sys

from shapely.geometry import Point

import geo

OUT = geo.ROOT / "Geo/RealLocations"
errors, checks = [], 0


def check(ok, message):
    global checks
    checks += 1
    if not ok:
        errors.append(message)


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    data = load("locations.json")
    places = data["locations"]
    by_id = {p["id"]: p for p in places}
    sources = {s["id"] for s in load("location_sources.json")["sources"]}
    buildings = geo.Buildings()
    conf = {"high", "medium", "low", "unverified"}
    check(len(by_id) == len(places), "duplicitní ID míst")
    check(len(sources) == len(load("location_sources.json")["sources"]), "duplicitní ID zdrojů")
    for p in places:
        i = p["id"]
        e, n = p["epsg25833"]["e"], p["epsg25833"]["n"]
        te, tn = geo.to_metric(p["wgs84"]["lat"], p["wgs84"]["lon"])
        check(math.hypot(te - e, tn - n) < 0.2, f"{i}: WGS84 a EPSG:25833 se neshodují")
        check(49.9 < p["wgs84"]["lat"] < 50.0 and 14.6 < p["wgs84"]["lon"] < 14.72, f"{i}: mimo okolí Strančic")
        check(p["in_game_map"] == geo.in_game_map(e, n), f"{i}: špatný příznak herní mapy")
        check(p["sources"] and set(p["sources"]) <= sources, f"{i}: chybí zdroj")
        for c in (p["address"], p["wgs84"], p["elevation"], p["building"], p["opening_hours"]):
            check(c["confidence"] in conf, f"{i}: neplatná míra jistoty")
        rid = p["building"]["ruian_id"]
        if rid:
            check(rid in buildings.by_id, f"{i}: neznámá budova {rid}")
            if rid in buildings.by_id:
                d = buildings.by_id[rid].distance(Point(e, n))
                check(abs(d - p["building"]["distance_m"]) < 0.1 and d <= 30, f"{i}: budova vzdálená {d:.1f} m")
        if p["in_game_map"]:
            x, y, z = p["blender_m"]
            check(abs(x - (e - geo.ORIGIN[0])) < 0.02 and abs(y - (n - geo.ORIGIN[1])) < 0.02, f"{i}: Blender XY")
            check(all(abs(a - b) <= 0.6 for a, b in zip(p["ue_cm"], (100 * x, -100 * y, 100 * z))), f"{i}: UE cm")
            check(-60 < z < 60, f"{i}: výška mimo rozsah terénu")
        week = p["opening_hours"]["weekly"]
        if week:
            check(set(week) == {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}, f"{i}: neúplný týden")
            for day, spans in week.items():
                check(all(a < b <= "24:00" for a, b in spans), f"{i}: neplatný čas {day}")
                check(all(spans[k][1] <= spans[k + 1][0] for k in range(len(spans) - 1)), f"{i}: překryv {day}")
    for name in ("businesses.json", "public_services.json"):
        for p in load(name)["locations"]:
            check(by_id.get(p["id"]) == p, f"{name}: {p['id']} se liší od locations.json")
    features = load("locations.geojson")["features"]
    check({f["id"] for f in features} == set(by_id), "GeoJSON neobsahuje stejná ID")
    for f in features:
        lon, lat = f["geometry"]["coordinates"]
        check(14.6 < lon < 14.72 and 49.9 < lat < 50.0, f"GeoJSON {f['id']}: pořadí lon/lat")
    anchors = load("anchors.json")["anchors"]
    check(len({a["id"] for a in anchors}) == len(anchors), "duplicitní ID kotev")
    for a in anchors:
        check(a["location_id"] in by_id, f"{a['id']}: neznámé místo")
        check(a["h_bpv_m"] is not None and geo.in_game_map(a["e"], a["n"]), f"{a['id']}: mimo mapu")
        check(a["status"] in ("navrh", "osm"), f"{a['id']}: neplatný stav")
    print(f"{checks} kontrol, {len(errors)} chyb")
    for message in errors[:40]:
        print(" -", message)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
