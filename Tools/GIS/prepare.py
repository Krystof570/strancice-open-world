"""Produce gis rasters, vectors and Unreal-ready engineering data from a local snapshot."""
import argparse
from datetime import datetime, timezone
from hashlib import file_digest
import json
import math
from pathlib import Path
from statistics import median
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from osgeo import gdal, ogr, osr
from scipy.ndimage import map_coordinates

from download import ROOT, CONFIG, sources

gdal.UseExceptions()
ogr.UseExceptions()
osr.UseExceptions()
CRS = CONFIG["horizontal_epsg"]
WORLD = CONFIG["world_bounds_en_m"]
DETAIL = CONFIG["detail_bounds_en_m"]
Z_REF = CONFIG["landscape_z_reference_bpv_m"]
Z_SCALE = CONFIG["landscape_z_scale"]
SIDEWALKS = {"footway", "pedestrian", "path", "steps", "cycleway", "bridleway", "corridor"}
TERRAIN_NODATA = -9999


def json_file(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                    encoding="utf-8")


def srs(epsg):
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(epsg)
    crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return crs


def rectangle(bounds):
    west, south, east, north = bounds
    return ogr.CreateGeometryFromWkt(
        f"POLYGON (({west} {south}, {east} {south}, {east} {north}, {west} {north}, {west} {south}))"
    )


def parts(geometry, kind):
    if geometry is None or geometry.IsEmpty():
        return
    if ogr.GT_Flatten(geometry.GetGeometryType()) == kind:
        yield geometry
    elif geometry.GetGeometryName().startswith(("MULTI", "GEOMETRYCOLLECTION")):
        for index in range(geometry.GetGeometryCount()):
            yield from parts(geometry.GetGeometryRef(index), kind)


def multi(geometry, kind):
    multi_type = {ogr.wkbLineString: ogr.wkbMultiLineString, ogr.wkbPolygon: ogr.wkbMultiPolygon}[kind]
    result = ogr.Geometry(multi_type)
    for part in parts(geometry, kind):
        result.AddGeometry(part)
    return result


def scope(geometry, detail):
    return int(geometry.Intersects(detail))


def transformed(geometry, transform):
    shape = geometry.Clone()
    shape.FlattenTo2D()
    if shape.Transform(transform):
        raise ValueError(f"Unable to transform {shape.GetGeometryName()}")
    if not shape.IsValid():
        shape = shape.MakeValid()
    return shape


def add_layer(dataset, name, geometry_type, definition):
    layer = dataset.CreateLayer(name, srs(CRS), geometry_type)
    for name, kind in definition.items():
        layer.CreateField(ogr.FieldDefn(name, kind))
    return layer


def insert(layer, geometry, /, **fields):
    feature = ogr.Feature(layer.GetLayerDefn())
    feature.SetGeometry(geometry)
    for key, value in fields.items():
        if value not in (None, ""):
            feature.SetField(key, value)
    layer.CreateFeature(feature)


def field_text(element, name):
    return element.findtext(f"./{{*}}{name}")


def ruian_geometry(element, target, transform):
    shape = element.find(f"./{{*}}Geometrie/{{*}}{target}/*")
    if shape is None:
        return None
    if shape.attrib.get("srsName") != "urn:ogc:def:crs:EPSG::5514":
        raise ValueError(f"Unexpected RÚIAN CRS: {shape.attrib}")
    return transformed(ogr.CreateGeometryFromGML(ET.tostring(shape, encoding="unicode")), transform)


def load_ruian(path, output, area, detail):
    with ZipFile(path) as archive:
        members = [name for name in archive.namelist() if name.endswith(".xml")]
        if len(members) != 1:
            raise ValueError("Expected one RÚIAN XML document")
        with archive.open(members[0]) as source:
            root = ET.parse(source).getroot()
    tx = osr.CoordinateTransformation(srs(5514), srs(CRS))
    buildings = add_layer(output, "buildings_ruian", ogr.wkbMultiPolygon, {
        "ruian_id": ogr.OFTString, "storeys": ogr.OFTInteger, "use_code": ogr.OFTInteger,
        "detail": ogr.OFTInteger,
    })
    boundary = add_layer(output, "municipality", ogr.wkbMultiPolygon, {
        "name": ogr.OFTString, "code": ogr.OFTString,
    })
    municipality = next(e for e in root.findall(".//{*}Obec") if field_text(e, "Nazev") == "Strančice")
    geo = ruian_geometry(municipality, "OriginalniHranice", tx)
    if geo is None:
        raise ValueError("Missing official boundary")
    insert(boundary, multi(geo, ogr.wkbPolygon), name="Strančice", code=field_text(municipality, "Kod"))
    streets = add_layer(output, "street_names_ruian", ogr.wkbMultiLineString, {
        "name": ogr.OFTString, "ruian_id": ogr.OFTString, "detail": ogr.OFTInteger,
    })
    for obj in root.findall(".//{*}Ulice"):
        geom = ruian_geometry(obj, "DefinicniCara", tx)
        if geom is None or not geom.Intersects(area):
            continue
        shape = multi(geom.Intersection(area), ogr.wkbLineString)
        if not shape.IsEmpty():
            insert(streets, shape, name=field_text(obj, "Nazev"), ruian_id=field_text(obj, "Kod"),
                   detail=scope(shape, detail))
    for obj in root.findall(".//{*}StavebniObjekt"):
        geom = ruian_geometry(obj, "OriginalniHranice", tx)
        if geom is None or not geom.Intersects(area):
            continue
        shape = multi(geom, ogr.wkbPolygon)
        if not shape.IsEmpty():
            insert(buildings, shape, ruian_id=field_text(obj, "Kod"),
                   storeys=field_text(obj, "PocetPodlazi"), use_code=field_text(obj, "ZpusobVyuzitiKod"),
                   detail=scope(shape, detail))
    return buildings


def load_osm(path, output, area, detail):
    with tempfile.TemporaryDirectory() as temporary:
        retained = gdal.VectorTranslate(
            str(Path(temporary) / "osm_source.gpkg"),
            gdal.OpenEx(str(path), gdal.OF_VECTOR,
                        open_options=[f"CONFIG_FILE={ROOT / 'Geo/config/osmconf.ini'}"]),
            format="GPKG")
        tx = osr.CoordinateTransformation(srs(4326), srs(CRS))
        line_fields = {key: ogr.OFTString for key in (
            "osm_id", "name", "highway", "railway", "waterway", "bridge", "tunnel", "layer",
            "oneway", "surface", "width", "lanes", "maxspeed", "access", "sidewalk", "service",
        )}
        line_fields["detail"] = ogr.OFTInteger
        line_names = ("roads", "paths", "rail", "water_lines")
        line_layers = {name: add_layer(output, name, ogr.wkbMultiLineString, line_fields) for name in line_names}
        for feature in retained.GetLayerByName("lines"):
            tags = {key: feature.GetField(key) for key in line_fields if key != "detail"}
            categories = []
            if tags["highway"]:
                categories.append("paths" if tags["highway"] in SIDEWALKS else "roads")
            if tags["railway"] in {"rail", "light_rail", "narrow_gauge", "tram", "disused"}:
                categories.append("rail")
            if tags["waterway"]:
                categories.append("water_lines")
            if not categories:
                continue
            geom = transformed(feature.GetGeometryRef(), tx)
            if geom.Intersects(area):
                shape = multi(geom.Intersection(area), ogr.wkbLineString)
                if not shape.IsEmpty():
                    for category in categories:
                        insert(line_layers[category], shape, **tags, detail=scope(shape, detail))
        poly_fields = {key: ogr.OFTString for key in (
            "osm_id", "osm_way_id", "name", "building", "landuse", "natural", "amenity", "leisure",
            "railway", "surface", "public_transport", "water", "waterway",
        )}
        poly_fields["detail"] = ogr.OFTInteger
        layers = {name: add_layer(output, name, ogr.wkbMultiPolygon, poly_fields)
                  for name in ("buildings_osm", "landcover", "water_areas", "parking", "platforms")}
        for feature in retained.GetLayerByName("multipolygons"):
            tags = {key: feature.GetField(key) for key in poly_fields if key != "detail"}
            categories = []
            if tags["building"]:
                categories.append("buildings_osm")
            if tags["landuse"] or tags["natural"] or tags["leisure"]:
                categories.append("landcover")
            if tags["water"] or tags["natural"] in {"water", "wetland"} or tags["waterway"] == "riverbank":
                categories.append("water_areas")
            if tags["amenity"] == "parking":
                categories.append("parking")
            if tags["railway"] == "platform" or tags["public_transport"] == "platform":
                categories.append("platforms")
            if not categories:
                continue
            geom = transformed(feature.GetGeometryRef(), tx)
            if geom.Intersects(area):
                for category in categories:
                    clipped = geom if category == "buildings_osm" else geom.Intersection(area)
                    shape = multi(clipped, ogr.wkbPolygon)
                    if not shape.IsEmpty():
                        insert(layers[category], shape, **tags, detail=scope(shape, detail))
        point_fields = {key: ogr.OFTString for key in (
            "osm_id", "name", "railway", "natural", "amenity", "public_transport", "highway",
        )}
        point_fields["detail"] = ogr.OFTInteger
        points = add_layer(output, "public_features", ogr.wkbPoint, point_fields)
        for feature in retained.GetLayerByName("points"):
            info = {key: feature.GetField(key) for key in point_fields if key != "detail"}
            if not (info["natural"] == "tree" or info["railway"] in {"station", "halt", "level_crossing"}
                    or info["amenity"] in {"library", "townhall", "post_office", "bicycle_parking", "bench"}
                    or info["highway"] in {"bus_stop", "crossing", "street_lamp"}):
                continue
            geom = transformed(feature.GetGeometryRef(), tx)
            if area.Intersects(geom):
                insert(points, geom, **info, detail=scope(geom, detail))
        retained = None
    return line_layers


class HeightRaster:
    def __init__(self, path):
        dataset = gdal.Open(str(path))
        projection = dataset.GetSpatialRef()
        if dataset.RasterCount != 1 or int(projection.GetAuthorityCode(None)) != CRS:
            raise ValueError(f"Expected single-band EPSG:{CRS}: {path}")
        self.geotransform = dataset.GetGeoTransform()
        x0, dx, rx, y0, ry, dy = self.geotransform
        if dx <= 0 or dy >= 0 or rx or ry:
            raise ValueError(f"Unsupported raster axes: {path}")
        self.pixel_transform = x0, dx, y0, dy
        self.values = dataset.ReadAsArray().astype(np.float32)
        nodata = dataset.GetRasterBand(1).GetNoDataValue()
        self.values[(self.values < 300) | (self.values > 600)] = np.nan
        if nodata is not None:
            self.values[self.values == nodata] = np.nan

    def sample(self, east, north):
        x0, dx, y0, dy = self.pixel_transform
        pixels = [(np.atleast_1d(north) - y0) / dy - 0.5,
                  (np.atleast_1d(east) - x0) / dx - 0.5]
        return map_coordinates(self.values, pixels, order=1, mode="constant", cval=np.nan)


def write_landscape(output, terrain, name, extent, samples):
    west, south, east, north = extent
    cell = (east - west) / (samples - 1)
    if abs((north - south) / (samples - 1) - cell) > 1e-10:
        raise ValueError(f"Landscape requires square sample spacing: {name}")
    eastings, northings = np.meshgrid(np.linspace(west, east, samples), np.linspace(north, south, samples))
    elevation = terrain.sample(eastings, northings)
    if not np.isfinite(elevation).all():
        raise ValueError(f"Missing terrain heights: {name}")
    raw = np.rint(32768 + (elevation - Z_REF) * 100 * 128 / Z_SCALE)
    if raw.min() < 0 or raw.max() > 65535:
        raise ValueError("Landscape Z Scale lacks sufficient headroom")
    tif = gdal.GetDriverByName("GTiff").Create(
        str(output / f"{name}_Bpv.tif"), samples, samples, 1, gdal.GDT_Float32,
        options=["COMPRESS=DEFLATE", "PREDICTOR=3", "TILED=YES"])
    tif.SetGeoTransform((west - cell / 2, cell, 0, north + cell / 2, 0, -cell))
    tif.SetSpatialRef(srs(CRS))
    tif.SetMetadataItem("HEIGHT_VERTICAL_CRS", f"EPSG:{CONFIG['vertical_epsg']}")
    tif.SetMetadataItem("SOURCE", "Zememericky urad (CUZK), DMR 5G")
    band = tif.GetRasterBand(1)
    band.SetUnitType("m")
    band.WriteArray(elevation)
    band = None
    tif = None
    raster = gdal.GetDriverByName("MEM").Create("", samples, samples, 1, gdal.GDT_UInt16)
    raster.GetRasterBand(1).WriteArray(raw.astype(np.uint16))
    gdal.GetDriverByName("PNG").CreateCopy(str(output / f"{name}_UE16.png"), raster, options=["ZLEVEL=9"])
    (output / f"{name}_UE16.r16").write_bytes(raw.astype("<u2").tobytes())
    return {
        "bounds_en_m": extent, "samples": samples, "sample_spacing_m": cell,
        "elevation_bpv_m": [float(elevation.min()), float(elevation.max())],
        "xy_scale_cm": 100 * cell, "z_scale": Z_SCALE,
        "actor_location_for_centered_import_cm": [
            100 * ((east + west) / 2 - WORLD[0]),
            100 * (WORLD[3] - (north + south) / 2), 0,
        ],
        "northwest_vertex_cm": [100 * (west - WORLD[0]), 100 * (WORLD[3] - north), 0],
        "component_count_xy": (samples - 1) // 126,
        "section_quads": 63, "sections_per_component": 4,
    }


def line_profiles(layers, terrain):
    records = []
    for kind, layer in layers.items():
        if kind == "water_lines":
            continue
        layer.ResetReading()
        for row in layer:
            for index, line in enumerate(parts(row.GetGeometryRef(), ogr.wkbLineString)):
                points = []
                coordinates = line.GetPoints()
                for start, end in zip(coordinates, coordinates[1:]):
                    divisions = max(1, math.ceil(math.dist(start, end) / 4))
                    for step in range(divisions):
                        ratio = step / divisions
                        points.append(tuple(a + (b - a) * ratio for a, b in zip(start, end)))
                points.append(coordinates[-1])
                east, north = np.array(points).T
                height = terrain.sample(east, north)
                tags = {field.GetName(): row.GetField(field.GetName()) for field in layer.schema
                        if row.IsFieldSetAndNotNull(field.GetName())}
                records.append({
                    "feature_key": f"{kind}:{tags['osm_id']}:{index}", "kind": kind, "osm": tags,
                    "reference": "terrain_below_alignment",
                    "points_cm": [[round((x-WORLD[0])*100, 2), round((WORLD[3]-y)*100, 2),
                                   round((float(z)-Z_REF)*100, 2)] for x, y, z in zip(east, north, height)],
                })
    return records


def shell_footprints(layer, terrain, surface, landmarks):
    records = []
    for row in layer:
        if not row.GetField("detail"):
            continue
        code = row.GetFieldAsString("ruian_id")
        storeys = row.GetField("storeys")
        name = landmarks.get(code, {}).get("name")
        for index, polygon in enumerate(parts(row.GetGeometryRef(), ogr.wkbPolygon)):
            xmin, xmax, ymin, ymax = polygon.GetEnvelope()
            if xmin < DETAIL[0] or xmax > DETAIL[2] or ymin < DETAIL[1] or ymax > DETAIL[3]:
                continue
            rings = [ring.GetPoints()[:-1] for ring in polygon]
            if any(len(ring) < 3 for ring in rings):
                continue
            edge_x, edge_y = np.array(rings[0]).T
            ground = terrain.sample(edge_x, edge_y)
            xs, ys = np.meshgrid(np.arange(xmin + 1, xmax, 1), np.arange(ymin + 1, ymax, 1))
            window = polygon.Buffer(-0.75)
            sample_points = [(x, y) for x, y in zip(xs.ravel(), ys.ravel())
                             if not window.IsEmpty() and window.Contains(ogr.CreateGeometryFromWkt(f"POINT ({x} {y})"))]
            estimated = min(22.0, max(2.7, (storeys or 1) * 2.85 + 1.15))
            height, method, samples_used = estimated, "ruian_storeys_heuristic" if storeys else "generic_heuristic", 0
            samples_for_roof = []
            if sample_points:
                sx, sy = np.array(sample_points).T
                surface_heights = surface.sample(sx, sy)
                above_ground = surface_heights - terrain.sample(sx, sy)
                valid = np.isfinite(above_ground) & (above_ground > 2.1) & (above_ground < min(36, estimated + 9))
                samples_used = int(valid.sum())
                if samples_used >= max(6, math.ceil(len(sample_points) * 0.65)):
                    height, method = float(np.quantile(above_ground[valid], .78)), "dmp_minus_dmr_p78_estimate"
                    if name:
                        for x, y, z in zip(sx[valid], sy[valid], surface_heights[valid]):
                            samples_for_roof.append([round(x-WORLD[0], 3), round(y-WORLD[3], 3), round(float(z)-Z_REF, 3)])
            roof_plane = float(median(ground)) + height
            records.append({
                "id": f"{code}_{index}", "category": "A" if name else "B",
                "landmark": name, "ruian_storeys": storeys, "use_code": row.GetField("use_code"),
                "height_estimate_m": round(height, 3), "height_method": method, "dmp_samples": samples_used,
                "roof_z_m": round(roof_plane-Z_REF, 3),
                "roof_samples_blender_m": samples_for_roof,
                "bottom_z_m": round(float(ground.min())-Z_REF-0.18, 3),
                "rings_blender_m": [[[round(x-WORLD[0], 3), round(y-WORLD[3], 3)] for x, y in ring]
                                    for ring in rings],
            })
    return records


def run(raw, output):
    output.mkdir(parents=True, exist_ok=True)
    terrain = HeightRaster(raw / "dmr5g.tif")
    surface = HeightRaster(raw / "dmp1g.tif")
    world_meta = write_landscape(output, terrain, "Strancice_2016m", WORLD, CONFIG["world_samples"])
    detail_meta = write_landscape(output, terrain, "Centrum_500m", DETAIL, CONFIG["detail_samples"])
    area, detail = rectangle(WORLD), rectangle(DETAIL)
    for name, bounds in (("world", WORLD), ("detail", DETAIL)):
        geom = rectangle(bounds)
        geom.AssignSpatialReference(srs(CRS))
        geojson = {"type": "FeatureCollection", "features": []}
        to_wgs = osr.CoordinateTransformation(srs(CRS), srs(4326))
        geojson["features"].append({
            "type": "Feature", "properties": {"name": name, "bounds_epsg25833": bounds},
            "geometry": json.loads(transformed(geom, to_wgs).ExportToJson()),
        })
        json_file(output / f"aoi_{name}.geojson", geojson)
    target = output / "strancice_ruian.gpkg"
    target.unlink(missing_ok=True)
    ruian_ds = ogr.GetDriverByName("GPKG").CreateDataSource(str(target))
    ruian_ds.StartTransaction()
    buildings = load_ruian(raw / "ruian.zip", ruian_ds, area, detail)
    ruian_ds.CommitTransaction()
    target = output / "strancice_osm.gpkg"
    target.unlink(missing_ok=True)
    osm_ds = ogr.GetDriverByName("GPKG").CreateDataSource(str(target))
    osm_ds.StartTransaction()
    lines = load_osm(raw / "strancice.osm", osm_ds, area, detail)
    osm_ds.CommitTransaction()
    json_file(output / "surface_alignment_ue_cm.json", line_profiles(lines, terrain))
    landmarks = json.loads((ROOT / "Geo/config/landmarks.json").read_text(encoding="utf-8"))
    json_file(output / "building_shells.json", shell_footprints(buildings, terrain, surface, landmarks))
    counts = {}
    for ds in (ruian_ds, osm_ds):
        for layer in ds:
            columns = {field.GetName() for field in layer.schema}
            counts[layer.GetName()] = {"world": layer.GetFeatureCount()}
            if "detail" in columns:
                layer.SetAttributeFilter("detail=1")
                counts[layer.GetName()]["intersects_detail"] = layer.GetFeatureCount()
                layer.SetAttributeFilter(None)
    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()
    o = gdal.Open(str(raw / "ortofoto.jpg"))
    west, south, east, north = DETAIL
    if (o.RasterXSize, o.RasterYSize, o.RasterCount) != (2000, 2000, 3):
        raise ValueError("Unexpected orthophoto dimensions or bands")
    ortho = gdal.Translate(str(output / "Centrum_ortofoto_CUZK.tif"), o, outputSRS=f"EPSG:{CRS}",
                          outputBounds=[west, north, east, south], creationOptions=["COMPRESS=JPEG", "TILED=YES"])
    ortho.SetMetadataItem("SOURCE", "Zememericky urad (CUZK), Ortofoto CR")
    ortho = None
    manifest = {
        "processed_at_utc": datetime.now(timezone.utc).isoformat(),
        "horizontal_epsg": CRS, "vertical_epsg": CONFIG["vertical_epsg"],
        "ue_axis": "+X east, +Y south, +Z up; centimeters",
        "ue_origin_en_bpv_m": [WORLD[0], WORLD[3], Z_REF],
        "world": world_meta, "detail": detail_meta, "layers": counts,
        "sources": {name: {"url": url, "sha256": digest(raw/name), "bytes": (raw/name).stat().st_size}
                    for name, (url, _) in sources().items()},
    }
    json_file(output / "geodata_manifest.json", manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "Geo/Raw")
    parser.add_argument("--output", type=Path, default=ROOT / "Geo/Processed")
    args = parser.parse_args()
    run(args.raw, args.output)


if __name__ == "__main__":
    main()
