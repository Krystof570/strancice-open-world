#!/usr/bin/env python3
"""Sestaví locations.json/.geojson, businesses.json, public_services.json, location_sources.json a anchors.json."""
import json
import re
from collections import Counter

from shapely.geometry import Point

import geo
from seed import ACCESSED, WEB, Z

OUT = geo.ROOT / "Geo/RealLocations"


def dump(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")


def slug(text):
    table = str.maketrans("áčďéěíňóřšťúůýž", "acdeeinorstuuyz")
    return re.sub(r"[^a-z0-9]+", "-", text.lower().translate(table)).strip("-")


class Sources:
    def __init__(self):
        self.items = {}

    def add(self, url, publisher, kind, license_note, accessed=ACCESSED):
        for key, item in self.items.items():
            if item["url"] == url:
                return key
        key = f"src-{len(self.items) + 1:03d}"
        self.items[key] = {"id": key, "url": url, "publisher": publisher, "type": kind,
                           "accessed": accessed, "license_note": license_note}
        return key

    def web(self, url, accessed=ACCESSED):
        publisher = "firmy.cz (Seznam.cz)" if "firmy.cz/" in url and "zivefirmy" not in url else "zivefirmy.cz"
        return self.add(url, publisher, "business_directory",
                        "Bez otevřené licence. Převzata jen základní fakta pro interní vývoj; před distribucí hry "
                        "ověřit na místě nebo nahradit otevřeným zdrojem a posoudit užití obchodních značek.", accessed)

    def osm(self):
        return self.add("https://www.openstreetmap.org/copyright", "OpenStreetMap contributors",
                        "open_data", "ODbL 1.0; snímek Geo/Processed/strancice_osm.gpkg")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    buildings, streets, terrain, sources = geo.Buildings(), geo.Streets(), geo.Terrain(), Sources()
    osm_buildings = geo.layer(geo.OSM, "buildings_osm")
    points = geo.layer(geo.OSM, "public_features")
    locations = []

    def record(key, name, category, e, n, *, coord_conf, coord_source, sources_ids, address=None,
               address_conf="unverified", hours=None, hours_conf="unverified", services=(), interactions=(),
               jobs=(), osm=None, ruian=None, match_buildings=True, flags=(), note=None, website=None,
               verified_on=ACCESSED):
        lat, lon = geo.to_wgs(e, n)
        h = terrain.height(e, n)
        inside = geo.in_game_map(e, n)
        match = {"ruian_id": None, "method": None, "distance_m": None, "confidence": "unverified"}
        if ruian:
            match = {"ruian_id": ruian, "method": "manual_landmark",
                     "distance_m": round(buildings.by_id[ruian].distance(Point(e, n)), 2), "confidence": "high"}
        elif match_buildings and inside:
            rid, method, d = buildings.match(e, n)
            if rid:
                conf = "medium" if d == 0 else ("low" if d > 8 else "medium")
                match = {"ruian_id": rid, "method": method, "distance_m": d, "confidence": conf}
        entrance = {"status": "neznamy"}
        if match["ruian_id"] and inside:
            entrance = geo.entrance_proposal(buildings.by_id[match["ruian_id"]], streets, terrain)
        item = {
            "id": f"str-{key}", "name": name, "category": category,
            "address": {"value": address and f"{address}, 251 63 Strančice", "confidence": address_conf},
            "wgs84": {"lat": round(lat, 6), "lon": round(lon, 6), "confidence": coord_conf, "source": coord_source},
            "epsg25833": {"e": round(e, 2), "n": round(n, 2)},
            "elevation": {"bpv_m": h, "method": "DMR 5G, bilineárně" if h is not None else None,
                          "confidence": "medium" if h is not None else "unverified"},
            "blender_m": geo.blender(e, n, h) if inside else None,
            "ue_cm": geo.ue_cm(e, n, h) if inside else None,
            "building": match,
            "osm": {"type": osm[0], "id": osm[1]} if osm else None,
            "entrance": entrance,
            "opening_hours": {"weekly": hours, "confidence": hours_conf if hours else "unverified"},
            "services": list(services),
            "game_interactions": {"status": "herni_navrh", "values": list(interactions)},
            "game_employment": {"status": "herni_navrh", "values": list(jobs)},
            "website": website, "note": note,
            "sources": sources_ids, "verified_on": verified_on,
            "field_check": False,
            "in_game_map": inside, "in_detail_area": geo.in_detail(e, n),
            "flags": sorted(flags),
        }
        locations.append(item)
        return item

    # 1) rešeršní záznamy
    for key, name, category, street, lat, lon, url, extra in WEB:
        e, n = geo.to_metric(lat, lon)
        accessed = extra.get("accessed", "2026-12-13" if url.startswith(Z) else ACCESSED)
        src = [sources.web(extra.get("src", url), accessed)] + [sources.web(u) for u in extra.get("extra_src", [])]
        coord_conf, coord_source, osm = extra.get("cconf", "medium"), "mapový odkaz v katalogu", extra.get("osm")
        note = extra.get("note")
        if osm:
            src.append(sources.osm())
            # kontrola shody s pojmenovaným/označeným OSM prvkem (nezávislý zdroj)
            if osm[0] == "node":
                other = points[points.osm_id == osm[1]].geometry.iloc[0]
            else:
                other = osm_buildings[osm_buildings.osm_way_id == osm[1]].geometry.iloc[0]
            distance = other.distance(Point(e, n))
            if distance <= 25:
                coord_conf, coord_source = "high", ("katalog, bod leží v prvku OSM" if distance == 0 else f"katalog + OSM (odchylka {distance:.1f} m)")
            else:
                note = f"{note or ''} Odchylka od OSM prvku {distance:.0f} m.".strip()
        record(key, name, category, e, n, coord_conf=coord_conf, coord_source=coord_source, sources_ids=src,
               address=street, address_conf=extra.get("addr_conf", "medium"), hours=extra.get("hours"),
               hours_conf=extra.get("hconf", "medium"), services=extra.get("services", ()),
               interactions=extra.get("inter", ()), jobs=extra.get("jobs", ()), osm=osm, ruian=extra.get("ruian"),
               flags=extra.get("flags", ()), note=note, website=extra.get("web"), verified_on=accessed)

    # 2) nádraží (OSM uzel + budova z Geo/References/Facade/footprints.json)
    station = points[points.osm_id == "24589182"].geometry.iloc[0]
    record("nadrazi", "Železniční stanice Strančice", "transit_rail", station.x, station.y, coord_conf="high",
           coord_source="OSM uzel railway=station", sources_ids=[sources.osm()], osm=("node", "24589182"),
           ruian="14544679", services=["vlaky"], interactions=["koupit jízdenku", "počkat na vlak", "odjet vlakem"],
           jobs=["pokladní (herní návrh)"], flags=["public_service"],
           note="Budova dle footprints.json. Provoz pokladny a čekárny neověřen.")

    # 3) autobusové zastávky z OSM (každé stanoviště zvlášť)
    stops = points[points.highway == "bus_stop"].sort_values("osm_id")
    seen = Counter()
    for row in stops.itertuples():
        seen[row.name] += 1
        record(f"bus-{slug(row.name)}-{seen[row.name]}", f"Zastávka {row.name}", "transit_bus", row.geometry.x,
               row.geometry.y, coord_conf="high", coord_source="OSM uzel highway=bus_stop",
               sources_ids=[sources.osm()], osm=("node", row.osm_id), match_buildings=False,
               interactions=["počkat na autobus", "nastoupit"], flags=["public_service"],
               note="Linky a jízdní řády nebyly ověřeny.")

    # 4) parkoviště, hřiště, hřbitovy, hřbitovní a sakrální místa z OSM ploch
    parking = geo.layer(geo.OSM, "parking").sort_values("osm_way_id")
    for index, row in enumerate(parking.itertuples(), 1):
        c = row.geometry.representative_point()
        item = record(f"parkoviste-{row.osm_way_id}", f"Parkoviště č. {index} (bez názvu)", "parking", c.x, c.y,
                      coord_conf="high", coord_source="plocha OSM amenity=parking", sources_ids=[sources.osm()],
                      osm=("way", row.osm_way_id), match_buildings=False, interactions=["zaparkovat"])
        item["area_m2"] = round(row.geometry.area)
    land = geo.layer(geo.OSM, "landcover")
    kinds = {"pitch": ("sport", "Sportovní hřiště", ["hrát fotbal / sportovat"]),
             "playground": ("public_space", "Dětské hřiště", ["posedět s přáteli"])}
    for row in land[land.leisure.isin(kinds)].sort_values("osm_way_id").itertuples():
        category, label, inter = kinds[row.leisure]
        c = row.geometry.representative_point()
        item = record(f"{row.leisure}-{row.osm_way_id}", f"{label} (bez názvu)", category, c.x, c.y,
                      coord_conf="high", coord_source=f"plocha OSM leisure={row.leisure}", sources_ids=[sources.osm()],
                      osm=("way", row.osm_way_id), match_buildings=False, interactions=inter,
                      note="Veřejná přístupnost neověřena.")
        item["area_m2"] = round(row.geometry.area)
    for row in land[land.landuse == "cemetery"].itertuples():
        c = row.geometry.representative_point()
        record(slug(row.name), row.name, "public_space", c.x, c.y, coord_conf="high",
               coord_source="plocha OSM landuse=cemetery", sources_ids=[sources.osm()], osm=("way", row.osm_way_id),
               match_buildings=False, flags=["public_service"],
               note="Pietní místo: ve hře bez akčních interakcí a bez jmen z náhrobků.")
    chapel = osm_buildings[osm_buildings.name == "sv. Anna"].iloc[0]
    c = chapel.geometry.representative_point()
    record("kaple-sv-anny", "Kaple sv. Anny", "sacral", c.x, c.y, coord_conf="high", coord_source="OSM budova",
           sources_ids=[sources.osm()], osm=("way", chapel.osm_way_id), match_buildings=False,
           note="Bez napojení na půdorys RÚIAN (kategorie se nepřipojuje k budově).")

    # 5) čerpací stanice zakreslená v OSM uvnitř herní mapy (bez názvu)
    for row in osm_buildings[osm_buildings.amenity == "fuel"].itertuples():
        c = row.geometry.representative_point()
        record(f"cerpaci-stanice-{row.osm_way_id}", "Čerpací stanice (bez názvu v OSM)", "fuel", c.x, c.y,
               coord_conf="high", coord_source="OSM budova amenity=fuel", sources_ids=[sources.osm()],
               osm=("way", row.osm_way_id), interactions=["natankovat"], jobs=["obsluha čerpací stanice"],
               flags=["business"], note="Provozovatel a otevírací doba neověřeny.")

    locations.sort(key=lambda x: x["id"])
    meta = {"schema_version": 1, "generated_from": "Tools/RealLocations/build_locations.py",
            "crs": "EPSG:25833 (E, N), výšky Bpv EPSG:8357", "origin_e_n_h": list(geo.ORIGIN),
            "accessed": ACCESSED, "accessed_latest": "2026-12-13",
            "attribution": ["© OpenStreetMap contributors (ODbL 1.0)", "© ČÚZK (CC BY 4.0)",
                            "údaje o podnicích: firmy.cz, zivefirmy.cz (viz location_sources.json)"],
            "confidence_scale": {"high": "otevřená autoritativní data nebo dva shodné zdroje",
                                 "medium": "jeden veřejný zdroj", "low": "odvozený nebo rozporný údaj",
                                 "unverified": "neověřeno"}}
    dump("locations.json", {**meta, "locations": locations})
    dump("businesses.json", {**meta, "locations": [x for x in locations if "business" in x["flags"]]})
    dump("public_services.json", {**meta, "locations": [x for x in locations if "public_service" in x["flags"]]})
    dump("location_sources.json", {"accessed": ACCESSED, "sources": list(sources.items.values()),
         "not_obtained": [
             "Adresní místa RÚIAN (adresy pocházejí z katalogů).",
             "Oficiální web strancice.cz a data ze školy (z prostředí nedostupné / nenačtené).",
             "Jízdní řády a služby stanice (ČD/PID).",
             "Další stránky výpisu firmy.cz (robots), seznam podniků proto není úplný.",
             "Vynechány: e-shopy, sídla firem bez provozovny pro veřejnost a živnostníci podnikající zjevně z bydliště "
             "(ochrana soukromí), pojízdné provozy a záznamy bez GPS mimo herní čtverec.",
             "Terénní ověření a fotografie vstupů."]})
    dump("locations.geojson", {"type": "FeatureCollection", "name": "strancice_locations", "features": [
        {"type": "Feature", "id": x["id"],
         "geometry": {"type": "Point", "coordinates": [x["wgs84"]["lon"], x["wgs84"]["lat"]]},
         "properties": {"id": x["id"], "name": x["name"], "category": x["category"],
                        "ruian_id": x["building"]["ruian_id"], "coord_confidence": x["wgs84"]["confidence"],
                        "in_game_map": x["in_game_map"], "sources": x["sources"]}} for x in locations]})

    # herní kotvy
    anchors = []

    def anchor(loc, kind, e, n, h, yaw, status, note):
        anchors.append({"id": f"anchor-{loc['id'][4:]}-{kind}", "location_id": loc["id"], "kind": kind,
                        "e": round(e, 2), "n": round(n, 2), "h_bpv_m": h, "ue_cm": geo.ue_cm(e, n, h),
                        "yaw_ue_deg": yaw, "status": status, "note": note})

    parkings = [x for x in locations if x["category"] == "parking"]
    for loc in locations:
        if not loc["in_game_map"]:
            continue
        e, n, h = loc["epsg25833"]["e"], loc["epsg25833"]["n"], loc["elevation"]["bpv_m"]
        cat = loc["category"]
        if cat == "transit_bus":
            anchor(loc, "bus_stop", e, n, h, None, "osm", "poloha stanoviště z OSM; směr čekání neověřen")
            continue
        if cat == "parking":
            anchor(loc, "parking", e, n, h, None, "osm", "střed plochy; jednotlivá stání nejsou známa")
            continue
        if cat in ("public_space", "sport") and not loc["building"]["ruian_id"]:
            anchor(loc, "public_activity", e, n, h, None, "navrh", "bod uvnitř plochy OSM")
            continue
        ent = loc["entrance"]
        if ent["status"] != "navrh":
            continue
        ux, uy = ent["outward_normal_en"]
        yaw_in = ent["facing_ue_yaw_deg"]
        anchor(loc, "entrance", ent["e"], ent["n"], ent["h_bpv_m"], yaw_in, "navrh", ent["method"])
        inner = {"grocery": ["checkout", "work", "shopfront"], "bakery": ["checkout", "work", "shopfront"],
                 "tobacco": ["checkout", "shopfront"], "drugstore": ["checkout", "work", "shopfront"],
                 "fuel": ["checkout", "work", "parking"], "restaurant": ["checkout", "work", "public_activity"],
                 "cafe": ["checkout", "work", "public_activity"], "fast_food": ["checkout", "work"],
                 "pharmacy": ["checkout", "work"], "post": ["checkout", "work"], "townhall": ["checkout", "work"],
                 "school": ["school_attendance", "work"], "kindergarten": ["work"],
                 "auto_service": ["work", "parking"], "tyre_service": ["work", "parking"],
                 "industry": ["work"], "retail_other": ["checkout", "work"], "services": ["work"],
                 "transit_rail": ["checkout", "public_activity"], "library": ["public_activity"],
                 "health": ["public_activity"], "sport": ["public_activity"]}.get(cat, [])
        # posun od vstupu (kladné = dovnitř budovy)
        depth = {"checkout": 3.0, "work": 4.5, "school_attendance": 5.0, "public_activity": 4.0,
                 "shopfront": -0.3, "parking": -6.0}
        for kind in inner:
            d = depth[kind]
            pe, pn = ent["e"] - ux * d, ent["n"] - uy * d
            footprint = buildings.by_id[loc["building"]["ruian_id"]]
            note = "návrh vnitřního bodu; dispozice interiéru neověřena"
            if d > 0 and not footprint.contains(Point(pe, pn)):
                p = footprint.representative_point()
                pe, pn = p.x, p.y
                note = "návrh: reprezentativní bod půdorysu (hloubkový posun by vyšel mimo budovu)"
            if kind == "parking":
                near = min(parkings, key=lambda q: (q["epsg25833"]["e"] - e) ** 2 + (q["epsg25833"]["n"] - n) ** 2)
                if Point(near["epsg25833"]["e"], near["epsg25833"]["n"]).distance(Point(e, n)) < 80:
                    pe, pn = near["epsg25833"]["e"], near["epsg25833"]["n"]
                    note = f"nejbližší parkoviště OSM ({near['id']})"
                else:
                    note = "návrh stání před vstupem; kolize neověřeny"
            anchor(loc, kind, pe, pn, terrain.height(pe, pn), yaw_in, "navrh", note)
    dump("anchors.json", {**meta, "height_note": "výška = terén DMR; podlaha budovy a kolize čekají na kontrolu v enginu",
                          "anchors": anchors})

    print(len(locations), "míst;", sum(x["in_game_map"] for x in locations), "v herní mapě;", len(anchors), "kotev;",
          len(sources.items), "zdrojů")
    print(Counter(x["category"] for x in locations))


if __name__ == "__main__":
    main()
