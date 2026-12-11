"""Download the source exports. Existing files are kept as a frozen snapshot."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "Geo/config/aoi.json").read_text(encoding="utf-8"))
ARCGIS = "https://ags.cuzk.gov.cz"
USER_AGENT = "Strancice Open World / local research geodata"


def raster_url(name, bounds, spread, samples):
    west, south, east, north = bounds
    params = {
        "bbox": f"{west-spread},{south-spread},{east+spread},{north+spread}",
        "bboxSR": 25833, "imageSR": 25833, "size": f"{samples},{samples}",
        "format": "tiff", "pixelType": "F32",
        "interpolation": "RSP_BilinearInterpolation", "f": "image",
    }
    return f"{ARCGIS}/arcgis2/rest/services/{name}/ImageServer/exportImage?{urlencode(params)}"


def sources():
    world = CONFIG["world_bounds_en_m"]
    detail = CONFIG["detail_bounds_en_m"]
    edition = CONFIG["ruian_snapshot"]
    code = CONFIG["municipality_code"]
    ortho = {
        "bbox": ",".join(map(str, detail)), "bboxSR": 25833, "imageSR": 25833,
        "size": "2000,2000", "format": "jpg", "f": "image",
    }
    return {
        "dmr5g.tif": (raster_url("dmr5g", world, 2, 1010), (b"II*\x00", b"MM\x00*")),
        "dmp1g.tif": (raster_url("dmp1g", detail, 4, 1016), (b"II*\x00", b"MM\x00*")),
        "ortofoto.jpg": (
            f"{ARCGIS}/arcgis1/rest/services/ORTOFOTO/MapServer/export?{urlencode(ortho)}",
            (b"\xff\xd8",),
        ),
        "ruian.zip": (
            f"https://vdp.cuzk.gov.cz/vymenny_format/soucasna/{edition}_OB_{code}_UKSH.xml.zip",
            (b"PK\x03\x04",),
        ),
        "strancice.osm": (
            "https://api.openstreetmap.org/api/0.6/map?"
            + urlencode({"bbox": ",".join(map(str, CONFIG["osm_bbox_wgs84"]))}),
            (b"<?xml",),
        ),
    }


def download(directory, name, url, magic):
    target = directory / name
    if target.exists():
        with target.open("rb") as stream:
            if not stream.read(8).startswith(magic):
                raise ValueError(f"Existing source has a wrong format: {target}")
        return target
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=90) as response:
        prefix = response.read(8)
        if not prefix.startswith(magic):
            raise ValueError(f"Unexpected response for {name}: {prefix!r}")
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(prefix)
                shutil.copyfileobj(response, output)
                output.close()
                temporary.replace(target)
            finally:
                temporary.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "Geo/Raw")
    args = parser.parse_args()
    args.raw.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        jobs = [executor.submit(download, args.raw, name, *source) for name, source in sources().items()]
        for job in jobs:
            print(job.result())


if __name__ == "__main__":
    main()
