"""Pack or reconstruct the versioned Blender snapshot with verified SHA-256."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "Geo/CompleteWorld"
SCENE = "Strancice_Complete_World.blend"
PART_SIZE = 3_120_000


def pack(scene, folder):
    folder.mkdir(parents=True, exist_ok=True)
    total = hashlib.sha256()
    parts = []
    with scene.open("rb") as source:
        for index, chunk in enumerate(iter(lambda: source.read(PART_SIZE), b"")):
            name = f"World_{index + 1:02d}.bin"
            (folder / name).write_bytes(chunk)
            parts.append({"file": name, "bytes": len(chunk), "sha256": hashlib.sha256(chunk).hexdigest()})
            total.update(chunk)
    manifest = {"file": SCENE, "bytes": scene.stat().st_size, "sha256": total.hexdigest(), "parts": parts}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Packaged {manifest['bytes']} bytes in {len(parts)} verified parts")


def extract(folder, output):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256()
    size = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as staged:
            temp = Path(staged.name)
            for entry in manifest["parts"]:
                part = (folder / entry["file"]).read_bytes()
                if len(part) != entry["bytes"] or hashlib.sha256(part).hexdigest() != entry["sha256"]:
                    raise ValueError(f"Corrupt part: {entry['file']}")
                size += len(part)
                digest.update(part)
                staged.write(part)
        if size != manifest["bytes"] or digest.hexdigest() != manifest["sha256"]:
            raise ValueError("Reconstructed Blender file does not match the manifest")
        temp.replace(output)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    print(f"Verified {size} bytes · {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=BASE / "Scene")
    parser.add_argument("--file", type=Path, default=BASE / SCENE)
    parser.add_argument("--pack", action="store_true")
    args = parser.parse_args()
    if args.pack:
        pack(args.file, args.folder)
    else:
        extract(args.folder, args.file)


if __name__ == "__main__":
    main()
