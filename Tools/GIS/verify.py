"""Check the real snapshot against its coordinates, formats and source geometry."""
import argparse
import json
from pathlib import Path
import sqlite3

import numpy as np
from osgeo import gdal, ogr, osr
from PIL import Image

from download import ROOT
from prepare import DETAIL, WORLD, Z_REF, Z_SCALE, CRS, srs

# Explicit raises are intentional so that python -O does not turn off validation.
def check(ok, message):
    if not ok:
        raise AssertionError(message)


def verify_raster(directory, basename, extent, expected_size):
    tif = gdal.Open(str(directory / (basename + "_Bpv.tif")))
    arr = tif.ReadAsArray()
    png_path = directory / (basename + "_UE16.png")
    with png_path.open("rb") as stream:
        png_header = stream.read(26)
    check(png_header[24:26] == b"\x10\x00", f"{basename} must be 16-bit single-channel grayscale")
    png = gdal.Open(str(png_path))
    r16 = np.fromfile(directory / (basename + "_UE16.r16"), dtype="<u2").reshape(arr.shape)
    check(tif.GetSpatialRef().GetAuthorityCode(None) == str(CRS), "DEM EPSG mismatch")
    check(arr.shape == (expected_size, expected_size), "Unexpected axes length")
    check(np.isfinite(arr).all() and (arr > 375).all() and (arr < 480).all(), "DEM elevations invalid")
    x, dx, _, y, _, dy = tif.GetGeoTransform()
    actual = [x+dx/2, y+(expected_size-.5)*dy, x+(expected_size-.5)*dx, y+dy/2]
    check(np.allclose(actual, extent, rtol=0, atol=1e-8), "DEM uses wrong vertex bounds")
    check(np.array_equal(r16, png.ReadAsArray()), "PNG and R16 differ")
    err = np.abs((r16.astype(float)-32768) * Z_SCALE / 12800 + Z_REF - arr).max()
    check(err <= Z_SCALE / 25600 + 1e-7, "UE quantization or encoding error")
    print(f"PASS {basename}: {expected_size}², {arr.min():.3f}–{arr.max():.3f} m Bpv, Z chyba kvantizace {err*1000:.3f} mm")
    return tif


def verify_vectors(directory):
    loaded = {}
    for source in ("ruian", "osm"):
        path = directory / f"strancice_{source}.gpkg"
        with sqlite3.connect(path) as con:
            check(con.execute("PRAGMA integrity_check").fetchone()[0] == "ok", f"SQLite integrity: {source}")
        ds = ogr.Open(str(path))
        for layer in ds:
            for feat in layer:
                geom = feat.GetGeometryRef()
                check(geom.IsValid() and not geom.IsEmpty(), f"Invalid {layer.GetName()}/{feat.GetFID()}")
            layer.ResetReading()
            check(layer.GetSpatialRef().GetAuthorityCode(None) == str(CRS), f"CRS: {layer.GetName()}")
        loaded[source] = ds
    names = {feat["name"] for feat in loaded["osm"].GetLayerByName("roads")}
    check({"Revoluční", "Sokolská", "Náměstí Emila Kolbena"}.issubset(names), "Named streets missing")
    rail = loaded["osm"].GetLayerByName("rail")
    rail.SetAttributeFilter("detail=1")
    check(rail.GetFeatureCount() > 0, "No rail in the detailed area")
    bldg = loaded["ruian"].GetLayerByName("buildings_ruian")
    bldg.SetAttributeFilter("detail=1")
    check(bldg.GetFeatureCount() > 100, "RÚIAN detail count too low")
    points = loaded["osm"].GetLayerByName("public_features")
    points.SetAttributeFilter("osm_id='24589182'")
    station = points.GetNextFeature()
    check(station is not None, "Strančice station point missing")
    point = station.GetGeometryRef()
    check(DETAIL[0] < point.GetX() < DETAIL[2] and DETAIL[1] < point.GetY() < DETAIL[3],
          "Strančice station point outside detailed area")
    print(f"PASS 2× GeoPackage, validní geometrie a EPSG:{CRS}; 3 cílové ulice, stanice a kolejové prvky")
    return loaded


def verify_alignment(directory, world_tif, detail_tif, vector):
    ortho = gdal.Open(str(directory / "Centrum_ortofoto_CUZK.tif"))
    check(ortho.GetSpatialRef().GetAuthorityCode(None) == str(CRS), "Ortho CRS")
    check(ortho.GetGeoTransform() == (DETAIL[0], .25, 0., DETAIL[3], 0., -.25), "Orthophoto extent")
    references = {
        "žst. Strančice": (476898.9, 5533067.2),
        "náměstí Emila Kolbena": (476934.0, 5532965.0),
    }
    profiles = json.loads((directory / "surface_alignment_ue_cm.json").read_text(encoding="utf-8"))
    seen = set()
    for profile in profiles:
        key = profile["feature_key"]
        check(key not in seen, f"Duplicate profile key: {key}")
        seen.add(key)
        coords = np.array(profile["points_cm"])
        check(np.isfinite(coords).all(), f"Invalid profile points: {key}")
        check((coords[:, :2].min() >= 0) and (coords[:, :2].max() <= 201600.02), "Unclipped spline")
        check(np.linalg.norm(np.diff(coords[:, :2], axis=0), axis=1).max() < 400.03, "Spline undersampled")
    values = {}
    for name, (x, y) in references.items():
        a = world_tif.GetGeoTransform()
        c = detail_tif.GetGeoTransform()
        z1 = world_tif.ReadAsArray(int((x-a[0])/a[1]), int((y-a[3])/a[5]), 1, 1)
        z2 = detail_tif.ReadAsArray(int((x-c[0])/c[1]), int((y-c[3])/c[5]), 1, 1)
        check(abs(float(z1[0, 0])-float(z2[0, 0])) < 1.0, f"Misalignment near {name}")
        values[name] = round(float(z2[0, 0]), 3)
    ogr_wgs = osr.CoordinateTransformation(srs(CRS), srs(4326))
    lon, lat, _ = ogr_wgs.TransformPoint(*references["žst. Strančice"])
    check(abs(lat-49.94925) < .001 and abs(lon-14.678) < .001, "Station E/N axis or CRS swapped")
    print(f"PASS ortofoto 0,25 m/px, {len(profiles)} profilů, Bpv v kontrolních bodech {values}")
    boundaries = vector["ruian"].GetLayerByName("street_names_ruian")
    for name in sorted({"Revoluční", "Sokolská", "Náměstí Emila Kolbena"}):
        boundaries.SetAttributeFilter("name='" + name + "'")
        check(boundaries.GetFeatureCount() > 0, f"Official street label missing: {name}")


def verify_materials(directory):
    for asset in ("Asphalt012", "Plaster001"):
        for channel in ("Color", "Roughness", "NormalDX"):
            path = directory / asset / f"{asset}_1K-JPG_{channel}.jpg"
            with Image.open(path) as img:
                check(img.size == (1024, 1024), f"Unexpected texture resolution: {path}")
                img.verify()
    print("PASS 6× PBR JPEG 1024², dva licencované povrchy")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "Geo/Processed")
    parser.add_argument("--materials", type=Path, default=ROOT / "Assets/Materials")
    args = parser.parse_args()
    world = verify_raster(args.data, "Strancice_2016m", WORLD, 1009)
    detail = verify_raster(args.data, "Centrum_500m", DETAIL, 505)
    vectors = verify_vectors(args.data)
    verify_alignment(args.data, world, detail, vectors)
    verify_materials(args.materials)
