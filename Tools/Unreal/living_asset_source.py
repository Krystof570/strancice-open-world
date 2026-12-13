"""Verify the pinned Work handoff before editor or Blender import."""

import hashlib
import json
from pathlib import Path
import wave

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets/Source/LivingWorld"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    catalog = read(SOURCE / "catalog.json")
    require(catalog["target"] == "UE 5.9.0" and catalog["length_unit"] == "m", "Unexpected export contract")

    def paths(value):
        if isinstance(value, dict):
            for item in value.values():
                yield from paths(item)
        elif isinstance(value, list):
            for item in value:
                yield from paths(item)
        elif isinstance(value, str) and Path(value).suffix in {".fbx", ".blend", ".glb", ".json", ".png", ".jpg", ".wav"}:
            yield value

    references = set(paths(catalog))
    for path in sorted(references):
        require((SOURCE / path).is_file() and (SOURCE / path).stat().st_size > 128, f"Missing export {path}")
    expected = {"vehicles": 6, "people": 11, "transit": 3, "props": 5}
    for kind, count in expected.items():
        require(len({record["id"] for record in catalog[kind]}) == count, f"Unexpected {kind} count")
    damage = read(ROOT / "Assets/StranciceLife/Damage/damage.json")
    morphs = {morph for part in damage["parts"].values() for morph in part.get("morph_targets", [])}
    require(len(morphs) == 12, "Invalid Claude damage contract")
    for row in catalog["vehicles"]:
        data = read(SOURCE / row["manifest"])
        checked = read(SOURCE / row["reimport"])
        require(len(data["bones"]) == 13 and set(data["morph_targets"]) == morphs, row["id"])
        require([entry["lod"] for entry in data["lods"]] == [0, 1, 2], row["id"])
        for lod in checked["lods"]:
            require(set(lod["morph_delta_m"]) == morphs and min(lod["morph_delta_m"].values()) > 0, lod["file"])
    for row in catalog["people"]:
        data = read(SOURCE / row["manifest"])
        require(len(data["rig_bones"]) == 23 and len(data["lod"]) == 3 and .8 < data["actor_scale"] < 1.15, row["id"])
    animation = read(SOURCE / catalog["animations"]["manifest"])
    require(len(animation["clips"]) == 9 and animation["fps"] == 30, "Animation bank")
    facade = read(SOURCE / catalog["architecture"]["manifest"])
    require(facade["geo_reference"]["origin_en_bpv_m"] == [475997, 5533933, 425], "Changed geographic origin")
    require(len(facade["overlays"]) == 6 and len(facade["kit"]["modules"]) == 10, "Facade bank")
    audio = read(SOURCE / catalog["audio"]["manifest"])["files"]
    require(len(audio) == 27 and sum(x["playback"] == "loop" for x in audio) == 7, "Audio bank")
    for row in audio:
        path = SOURCE / "Audio" / row["file"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], f"Changed sound {path.name}")
        with wave.open(str(path), "rb") as sound:
            require((sound.getnchannels(), sound.getsampwidth(), sound.getframerate()) ==
                    (row["channels"], 2, 48000), f"Invalid WAV format {path.name}")
    print(f"PASS Work {catalog['version']}: {len(references)} references, 6 cars x 3 LOD x 12 morphs, "
          "11 characters, 9 animations, 6 facades, 10 modules, 27 sounds")
    return catalog


if __name__ == "__main__":
    verify()
