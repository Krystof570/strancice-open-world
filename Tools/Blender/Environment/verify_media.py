"""Verify shipped PNG maps, named PCM24 files and the actual preview renders."""
import argparse
import json
from pathlib import Path
import subprocess
import wave

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[3]
EXPECTED_PREVIEWS = {"Pedestrian", "Driver", "Station", "Station_Concourse", "Aerial", "cabin", "train", "flora"}


def verify(root):
    assets = root / "Assets/Source/Environment"
    media = {"png": [], "wav": [], "previews": []}
    textures = assets / "Materials"
    for name, material in json.loads((textures / "materials.json").read_text()).items():
        assert material["license"] == "CC0-1.0" and material["authors"], name
        assert set(material["channels"]) == {"Color", "NormalGL", "Roughness"}, name
        for semantic, channel in material["channels"].items():
            file = textures / channel["file"]
            with Image.open(file) as im:
                assert im.format == "PNG" and list(im.size) == material["resolution_px"], file
                assert channel["space"] == ("sRGB" if semantic == "Color" else "linear"), file
                im.verify()
            media["png"].append({"file": file.name, "bytes": file.stat().st_size})
    audio = assets / "Audio"
    for clip in json.loads((audio / "audio.json").read_text()):
        file = audio / clip["file"]
        assert clip["author"] and clip["page"] and clip["license"] == "CC0-1.0", file
        with wave.open(str(file), "rb") as inp:
            assert inp.getsampwidth() == 3 and inp.getframerate() == 48000, file
            assert inp.getnchannels() == clip["channels"], file
            assert abs(inp.getnframes() / 48000 - clip["seconds"]) < 1 / 48000, file
        stream = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                            "-select_streams", "a:0", "-of", "json", str(file)]))["streams"][0]
        assert stream["codec_name"] == "pcm_s24le", file
        assert 0.02 < clip["peak"] < 0.99 and clip["boundary_jump"] < .01, file
        media["wav"].append({"file": file.name, "bytes": file.stat().st_size,
                             "seconds": clip["seconds"], "channels": clip["channels"]})
    previews = root / "Geo/Environment/Previews"
    assert {f.stem for f in previews.glob("*.jpg")} == EXPECTED_PREVIEWS
    for file in sorted(previews.glob("*.jpg")):
        with Image.open(file) as im:
            assert im.format == "JPEG" and im.size == (1140, 720), file
            stat = ImageStat.Stat(im.convert("L"))
            assert stat.mean[0] > 28 and stat.stddev[0] > 13, file
        media["previews"].append(file.name)
    for directory, pattern, key in ((textures, "*.png", "png"), (audio, "*.wav", "wav")):
        assert {file.name for file in directory.glob(pattern)} == {f["file"] for f in media[key]}, directory
    return media


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=ROOT)
    cli.add_argument("--report", type=Path)
    args = cli.parse_args()
    result = verify(args.root)
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {len(result['png'])} PNG, {len(result['wav'])} PCM24 WAV, {len(result['previews'])} previews")
