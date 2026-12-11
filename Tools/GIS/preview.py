"""Render a side-by-side geographic alignment check."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from osgeo import gdal, ogr
import numpy as np

from download import ROOT
from prepare import DETAIL, WORLD, parts

STATION = (476899, 5533067)
SQUARE = (476934, 5532965)


def draw_geometry(ax, geom, kind, color, width, fill=False, alpha=1):
    for part in parts(geom, kind):
        if kind == ogr.wkbLineString:
            p = np.array(part.GetPoints())
            ax.plot(*p.T[:2], color=color, lw=width, alpha=alpha, solid_capstyle="round")
        elif fill:
            ax.add_patch(Polygon(part.GetGeometryRef(0).GetPoints(), closed=True, facecolor=color,
                                 edgecolor="none", alpha=alpha))
        else:
            for ring in part:
                p = np.array(ring.GetPoints())
                ax.plot(*p.T[:2], color=color, lw=width, alpha=alpha)


def draw_layer(ax, dataset, name, kind, color, width, detail=False, fill=False, alpha=1):
    layer = dataset.GetLayerByName(name)
    if detail:
        layer.SetAttributeFilter("detail=1")
    for feat in layer:
        draw_geometry(ax, feat.GetGeometryRef(), kind, color, width, fill, alpha)
    layer.SetAttributeFilter(None)
    layer.ResetReading()


def draw_dem(ax, path):
    ds = gdal.Open(str(path))
    data = ds.ReadAsArray()
    x, dx, _, y, _, dy = ds.GetGeoTransform()
    bounds = [x, x + dx * ds.RasterXSize, y + dy * ds.RasterYSize, y]
    ax.imshow(data, extent=bounds, cmap="terrain", interpolation="bilinear", alpha=0.9)
    levels = range(int(data.min() // 10 + 1) * 10, int(data.max()), 10)
    east = x + (np.arange(ds.RasterXSize) + 0.5) * dx
    north = y + (np.arange(ds.RasterYSize) + 0.5) * dy
    contours = ax.contour(east, north, data, levels=levels, colors="#243f3d", linewidths=.45, alpha=.36)
    ax.clabel(contours, fontsize=5, inline=True, fmt="%d m")


def scale(ax, bounds, length, color):
    x = bounds[0] + (bounds[2]-bounds[0])*0.055
    y = bounds[1] + (bounds[3]-bounds[1])*0.06
    ax.plot([x, x+length], [y, y], color=color, lw=2.5, solid_capstyle="butt")
    ax.text(x + length/2, y + (bounds[3]-bounds[1])*.012, f"{length} m",
            ha="center", va="bottom", color=color, fontsize=8, fontweight="bold")
    x = bounds[2] - (bounds[2]-bounds[0]) * .075
    y = bounds[3] - (bounds[3]-bounds[1]) * .13
    ax.annotate("S", (x, y + (bounds[3]-bounds[1])*.069), (x, y), ha="center",
                color=color, fontweight="bold", arrowprops={"arrowstyle": "->", "color": color})


def render(directory, output):
    ruian = ogr.Open(str(directory / "strancice_ruian.gpkg"))
    osm = ogr.Open(str(directory / "strancice_osm.gpkg"))
    paper, ink = "#f3f1e8", "#172b28"
    road, rail, outline = "#ffe4ab", "#ff754e", "#8df4ed"
    fig, (left, right) = plt.subplots(1, 2, figsize=(14.5, 8), facecolor=paper)
    fig.subplots_adjust(left=.044, right=.956, bottom=.16, top=.827, wspace=.055)
    fig.text(.045, .931, "Strančice 1:1", fontsize=36, color=ink, fontweight="semibold")
    fig.text(.045, .893, "Kontrola zarovnání podkladů pro otevřený svět", fontsize=13, color=ink)
    draw_dem(left, directory / "Strancice_2016m_Bpv.tif")
    draw_layer(left, ruian, "municipality", ogr.wkbPolygon, "#665ea1", .85, alpha=.9)
    draw_layer(left, osm, "roads", ogr.wkbLineString, "#f7e9bc", .65, alpha=.92)
    draw_layer(left, ruian, "buildings_ruian", ogr.wkbPolygon, "#102e2a", .28, fill=True, alpha=.7)
    draw_layer(left, osm, "rail", ogr.wkbLineString, "#933f33", 1.15)
    left.add_patch(Rectangle((DETAIL[0], DETAIL[1]), 500, 500, fill=False, ec="#eef6ed", lw=1.6))
    left.annotate("Centrum", xy=(DETAIL[2], DETAIL[1]), xytext=(477229, 5532485),
                  color=ink, fontsize=10, arrowprops={"arrowstyle": "-", "color": ink})
    ortho = gdal.Open(str(directory / "Centrum_ortofoto_CUZK.tif"))
    right.imshow(np.moveaxis(ortho.ReadAsArray(), 0, -1), extent=[DETAIL[0], DETAIL[2], DETAIL[1], DETAIL[3]])
    draw_layer(right, osm, "roads", ogr.wkbLineString, road, 1.15, detail=True)
    draw_layer(right, osm, "paths", ogr.wkbLineString, road, .65, detail=True, alpha=.75)
    draw_layer(right, osm, "rail", ogr.wkbLineString, rail, 1.08, detail=True)
    draw_layer(right, ruian, "buildings_ruian", ogr.wkbPolygon, outline, .68, detail=True, alpha=.84)
    for label, point, offset in (("Nádraží", STATION, (-72, 21)), ("Náměstí Emila Kolbena", SQUARE, (76, -30))):
        right.plot(*point, "o", ms=3, color="white")
        right.annotate(label, point, xytext=offset, textcoords="offset points", color="white", fontsize=9,
                       ha="right" if offset[0] < 0 else "left",
                       bbox={"facecolor": "#182f29", "edgecolor": "none", "pad": 3, "alpha": .88},
                       arrowprops={"arrowstyle": "-", "color": "white", "lw": .75})
    for ax, title, bounds in ((left, "Území 2 016 × 2 016 m", WORLD),
                              (right, "Centrum 500 × 500 m", DETAIL)):
        ax.set_title(title, fontsize=13, color=ink, loc="left", pad=10)
        ax.set_xlim(bounds[0], bounds[2])
        ax.set_ylim(bounds[1], bounds[3])
        ax.set_aspect("equal")
        ax.set_axis_off()
    scale(left, WORLD, 250, ink)
    scale(right, DETAIL, 50, "white")
    handles = [
        Line2D([], [], color="#a28c57", lw=2, label="Ulice a cesty · OSM"),
        Line2D([], [], color="#c3543c", lw=2, label="Železnice · OSM"),
        Line2D([], [], color="#198980", lw=2, label="Půdorysy · RÚIAN"),
        Line2D([], [], color="#665ea1", lw=2, label="Hranice obce · RÚIAN"),
    ]
    fig.legend(handles=handles, ncol=4, loc="lower left", bbox_to_anchor=(.044, .07),
               frameon=False, labelcolor=ink, fontsize=10)
    fig.text(.045, .04, "Terén DMR 5G a Ortofoto ČR © Zeměměřický úřad | RÚIAN © ČÚZK · CC BY 4.0 | © OpenStreetMap contributors · ODbL",
             color=ink, fontsize=9)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=154, facecolor=paper)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "Geo/Processed")
    parser.add_argument("--output", type=Path, default=ROOT / "Geo/References/Strancice_kontrola_mapy.png")
    args = parser.parse_args()
    render(args.data, args.output)
