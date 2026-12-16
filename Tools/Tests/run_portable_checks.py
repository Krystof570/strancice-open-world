#!/usr/bin/env python3
"""Reproduce the native rules and data checks without an Unreal installation."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / "Unreal/Source/StranciceOpenWorld/Private"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gis", action="store_true", help="also check routes with the project's GIS dependencies")
    parser.add_argument("--staged", type=Path, help="optionally include the exported Life interior manifest")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="strancice-checks-") as directory:
        for folder, source, check in (
            ("Life", "LifeRules.cpp", "life_rules_test.cpp"),
            ("Life", "PoliceSystem.cpp", "police_system_test.cpp"),
            ("LivingWorld", "LivingSimulation.cpp", "living_simulation_test.cpp"),
        ):
            location = PRIVATE / folder
            binary = Path(directory) / Path(check).stem
            run(os.environ.get("CXX", "g++"), "-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic",
                "-fsanitize=undefined", "-fno-sanitize-recover=all", "-I", location,
                ROOT / "Tools/Tests" / check, location / source, "-o", binary)
            run(binary)
    run(sys.executable, "Tools/Unreal/living_asset_source.py")
    run(sys.executable, "Tools/LifeSim/run_scenarios.py")
    run(sys.executable, "Tools/Tests/test_police_data.py")
    stage = ["--staged", str(args.staged.resolve())] if args.staged else []
    run(sys.executable, "Tools/Tests/test_life_content.py", *stage)
    if args.gis:
        run(sys.executable, "Tools/Unreal/prepare_living_world.py", "--verify")
        run(sys.executable, "Tools/Tests/test_living_world_routes.py")
        run(sys.executable, "Tools/Tests/test_road_network.py")
        run(sys.executable, "Tools/Unreal/prepare_transit_services.py", "--verify")


if __name__ == "__main__":
    main()
