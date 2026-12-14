"""Rebuild V0.7.5 from a clean checkout, or package the checked-in comparison alone."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / "Saved/Review"


def run(*args):
    print(">", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def restore(manifest, script):
    spec = json.loads((ROOT / manifest).read_text(encoding="utf-8"))
    output = (ROOT / manifest).parent / spec["file"]
    if spec["file"] == "Strancice_Complete_World.blend":
        output = output.parent.parent / output.name
    if output.exists():
        if sha256(output.read_bytes()).hexdigest() != spec["sha256"]:
            raise RuntimeError(f"Local source differs. Save your changes elsewhere before restoring {output}")
        return
    run(sys.executable, script, *([] if script.endswith("package_scene.py") else [manifest]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--gallery-only", action="store_true")
    args = parser.parse_args()
    REVIEW.mkdir(exist_ok=True, parents=True)
    dt = "Tools/Blender/DigitalTwin"
    rw = "Tools/Blender/RealisticWorld"
    run(sys.executable, f"{dt}/gallery.py", REVIEW / "Strancice_porovnani.html")
    if args.gallery_only:
        return
    blender = shutil.which(args.blender)
    if not blender:
        parser.error("Provide the Blender executable with --blender")
    def execute(script, scene=None, *options):
        run(blender, "-b", *([scene] if scene else []), "--python-exit-code", "1",
            "-P", script, *(["--", *options] if options else []))
    restore("Geo/CompleteWorld/Scene/manifest.json", "Tools/Blender/CompleteWorld/package_scene.py")
    restore("Assets/Source/RealisticWorld/Facades/Streetscape.blend.parts.json", f"{rw}/restore_sources.py")
    restore("Assets/Source/DigitalTwin/Strancice_Details.blend.parts.json", f"{rw}/restore_sources.py")
    for path in ["Assets/Source/LivingWorld/Architecture/Facade_Overrides.blend",
                 "Assets/Source/RealisticWorld/Public/PublicRealm.blend"]:
        if (ROOT / path).stat().st_size < 200:
            raise RuntimeError(f"Fetch the Git LFS content of {path}")
    if not (ROOT / "Assets/Source/RealisticWorld/Materials/surfaces.json").exists():
        run(sys.executable, f"{rw}/make_surfaces.py")
    run(sys.executable, f"{dt}/coverage.py")
    run(sys.executable, f"{dt}/prepare.py")
    execute(f"{rw}/save_world.py")
    execute(f"{dt}/build.py", "Saved/V07/Strancice_V07.blend")
    execute(f"{dt}/check_scene.py")
    execute(f"{dt}/check_exports.py")
    run(sys.executable, "Tools/Unreal/digital_twin_preview.py")
    execute(f"{dt}/portable.py", "Saved/V075/Strancice_V075.blend", REVIEW / "Strancice_V075.blend")


if __name__ == "__main__":
    main()
