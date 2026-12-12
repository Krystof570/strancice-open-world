#!/usr/bin/env python3
"""Vygeneruje samostatnou offline HTML mapu (bez externích knihoven) ze stávajících geodat."""
import json

import geo

OUT = geo.ROOT / "Geo/RealLocations"


def local(coords):
    return [[round(x - geo.WEST, 1), round(y - geo.NORTH, 1)] for x, y, *_ in coords]


def lines(name):
    out = []
    for g in geo.layer(geo.OSM, name).geometry.simplify(0.8):
        out += [local(part.coords) for part in getattr(g, "geoms", [g])]
    return out


def main():
    data = json.loads((OUT / "locations.json").read_text(encoding="utf-8"))
    sources = json.loads((OUT / "location_sources.json").read_text(encoding="utf-8"))["sources"]
    buildings = []
    for row in geo.Buildings().frame.itertuples():
        for part in getattr(row.geometry, "geoms", [row.geometry]):
            buildings.append([row.ruian_id, local(part.simplify(0.4).exterior.coords)])
    payload = {"places": data["locations"], "sources": {s["id"]: s for s in sources}, "buildings": buildings,
               "roads": lines("roads"), "paths": lines("paths"), "rail": lines("rail")}
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (geo.ROOT / "Tools/RealLocations/map_template.html").read_text(encoding="utf-8")
    target = OUT / "Strancice_mapa_mist.html"
    target.write_text(html.replace("__DATE__", data["accessed"]).replace("__DATA__", text), encoding="utf-8")
    print(target.name, target.stat().st_size, "B")


if __name__ == "__main__":
    main()
