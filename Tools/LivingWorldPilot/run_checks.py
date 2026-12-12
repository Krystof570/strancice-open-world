"""Build and run the same C++ core used by the Unreal pilot actor."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
MODULE = HERE.parents[1] / "Unreal/Plugins/StranciceLivingPilot/Source/StranciceLivingPilot"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    subprocess.run([os.sys.executable, str(HERE / "generate_routes.py"), "--verify"], check=True)
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / ("pilot.exe" if os.name == "nt" else "pilot")
        subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic",
                        "-Werror", "-I", str(MODULE / "Public"), str(HERE / "pilot_test.cpp"),
                        str(MODULE / "Private/PilotSimulation.cpp"), "-o", str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
        if args.preview:
            trace = subprocess.check_output([str(binary), "--trace"], text=True, encoding="utf-8")
            template = (HERE / "preview.html.in").read_text(encoding="utf-8")
            args.preview.parent.mkdir(parents=True, exist_ok=True)
            args.preview.write_text(template.replace("/* PILOT_TRACE */", trace.strip()), encoding="utf-8")


if __name__ == "__main__":
    main()
