"""Install 2K PBR textures and create a two-sided leaf atlas from original artwork."""
import argparse
from hashlib import sha256
from pathlib import Path
import tempfile
from urllib.request import urlretrieve
import json
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
MATERIALS = {"Plaster001": ["Plaster", 2.0], "RoofingTiles008": ["RoofTile", 3.2],
             "PavingStones129": ["Paving", 2.05]}


def leaf_atlas(root):
    count = 1024
    rng = np.random.default_rng(897)
    leaves = Image.new("RGBA", (count, count))
    for j in range(4):
        for i in range(4):
            dim = 256
            mask = Image.new("L", (dim, dim))
            draw = ImageDraw.Draw(mask)
            width = 63 + i * 7
            left, right = [], []
            for k in range(1, 21):
                u = k / 21
                span = width * np.sin(np.pi * u) ** .88 * (1 + .055 * (-1) ** k)
                left.append((127 - span, 235 - 205 * u))
                right.append((127 + span * (0.90 + .04 * j), 235 - 205 * u))
            draw.polygon([(127, 235), *left, (130, 23), *right[::-1]], fill=255)
            py, px = np.mgrid[0:dim, 0:dim]
            noise = rng.normal(0, 1.4, (dim, dim))
            shade = np.sin(px / 31 + py / 52.3) * 5 + noise + (100 - py) * .065
            palette = np.array([53 + i * 3, 83 + i * 6 + j * 3, 31 + j * 4])
            pixels = np.clip(palette[None, None, :] + shade[..., None], 0, 255).astype(np.uint8)
            tile = Image.fromarray(pixels, "RGB")
            brush = ImageDraw.Draw(tile)
            vein = tuple(int(v) for v in palette + [23, 18, 11])
            brush.line([(127, 235), (127, 143), (130, 23)], fill=vein, width=2)
            for k in range(3, 18, 2):
                u = k/21
                y = int(235 - 205 * u)
                w = int(width * np.sin(np.pi*u)**.88)
                brush.line([(127, y + 9), (127-w+8, y-15)], fill=vein, width=1)
                brush.line([(127, y + 9), (127+w-14, y-15)], fill=vein, width=1)
            tile.putalpha(mask)
            leaves.paste(tile, (i*dim, j*dim))
    leaves.save(root / "LeafAtlas_ColorAlpha.png", compress_level=8)


def automobile_paint(root):
    # A subtle fine-scale flake finish. The constant metal and coat settings
    # are kept in material data for fidelity across engines.
    size = 1024
    rng = np.random.default_rng(5760)
    flake = rng.normal(0, .35, (size, size))
    flake += np.where(rng.random((size, size)) < .044, rng.uniform(.0, 6., (size, size)), 0.)
    pixels = np.clip(np.array([46, 86, 102])[None, None, :] + flake[..., None], 0, 255)
    Image.fromarray(pixels.astype(np.uint8), "RGB").save(root/"VehiclePaint_Color.png", optimize=True)
    rough = np.clip(67. + flake*.50, 0, 255)
    Image.fromarray(rough.astype(np.uint8), "L").save(root/"VehiclePaint_Roughness.png", optimize=True)


def prepare(cache, output):
    output.mkdir(parents=True, exist_ok=True)
    records = {}
    for asset, (label, meters) in MATERIALS.items():
        url = f"https://ambientcg.com/get?file={asset}_2K-JPG.zip"
        path = cache / f"{asset}.zip"
        if not path.exists():
            urlretrieve(url, path)
        files = {}
        with ZipFile(path) as archive:
            for src, dst in (("Color", "Color"), ("NormalGL", "NormalGL"), ("Roughness", "Roughness")):
                with archive.open(f"{asset}_2K-JPG_{src}.jpg") as stream:
                    image = Image.open(stream)
                    if image.size != (2048, 2048):
                        raise ValueError(f"{asset}: wrong source texture resolution")
                    if src == "Roughness":
                        image = image.convert("L")
                    elif src == "Color":
                        image = image.convert("RGB").quantize(colors=256, dither=Image.Dither.NONE)
                    else:
                        # Keep full RGB and sample resolution, with at most 1/255 difference
                        # per channel from the decoded source JPEG.
                        a = np.asarray(image.convert("RGB"))
                        image = Image.fromarray(a & 254, "RGB")
                    name = f"{label}_{dst}.png"
                    image.save(output / name, compress_level=7, optimize=True)
                    files[dst] = name
        records[label] = {"asset": asset, "meters_per_repeat": meters, "source_url": url,
                          "zip_sha256": sha256(path.read_bytes()).hexdigest(),
                          "page": f"https://ambientcg.com/view?id={asset}",
                          "license": "CC0-1.0", "creator": "ambientCG", "files": files,
                          "changes": "2K JPEG decoded to PNG. Color palette reduced to 256 entries. "
                                     "NormalGL RGB rounded down by at most 1 code value. Linear roughness.",
                          "retrieved_date": "2026-12-11", "source_version": "2K-JPG"}
    leaf_atlas(output)
    automobile_paint(output)
    records["Leaves"] = {"asset": "LeafAtlas_ColorAlpha.png", "license": "original project artwork",
                          "creator": "Strancice Open World", "source_version": "v1",
                          "retrieved_date": "2026-12-11", "resolution": 1024}
    records["VehiclePaint"] = {"asset": "VehiclePaint_Color.png", "license": "original project artwork",
        "creator": "Strancice Open World", "source_version": "v1", "retrieved_date": "2026-12-11",
        "resolution": 1024, "metallic": .54, "clear_coat": .70, "clear_coat_roughness": .16,
        "files": {"Color":"VehiclePaint_Color.png","Roughness":"VehiclePaint_Roughness.png"}}
    (output / "materials.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--output", type=Path, default=ROOT / "Assets/Source/Materials")
    args = p.parse_args()
    if args.cache:
        args.cache.mkdir(parents=True, exist_ok=True)
        prepare(args.cache, args.output)
    else:
        with tempfile.TemporaryDirectory() as d:
            prepare(Path(d), args.output)
