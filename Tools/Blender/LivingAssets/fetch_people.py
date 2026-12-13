"""Fetch the pinned CC0 MakeHuman mesh, skeleton, weights and target inputs."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


def folder(name):
    if name.endswith(".obj"):
        return "3dobjs"
    if name.endswith(".target"):
        return "targets/macrodetails"
    return "rigs"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True,exist_ok=True)
    root = Path(__file__).resolve().parents[3]
    manifest = root/"Assets/Source/LivingWorld/People/source.json"
    spec = json.loads(manifest.read_text())
    source = "https://raw.githubusercontent.com/makehumancommunity/makehuman"
    for name,digest in spec["files_sha256"].items():
        path = args.destination / name
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            print("Verified",name)
            continue
        url = f"{source}/{spec['revision']}/makehuman/data/{folder(name)}/{name}"
        with urlopen(url,timeout=35) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        path.write_bytes(data)
        print("Verified",name)


if __name__ == "__main__":
    main()
