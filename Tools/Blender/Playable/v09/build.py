"""Build the offline V0.9 RC from the merged development branches."""
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")
sys.path.insert(0, str(HERE.parent / "v084-architecture"))
from build import build as architecture

def build():
    source = REVIEW / "Strancice_V083.html"
    if not source.is_file():
        subprocess.run([sys.executable, "-X", "utf8", "-B", str(HERE.parent / "v083/build.py")], check=True)
    with tempfile.TemporaryDirectory(dir=REVIEW) as work:
        stage = Path(work) / "architecture.html"
        architecture(source, stage, stage=True, edition=HERE)
        visual = Path(work) / "visual.html"
        subprocess.run([
            sys.executable, "-X", "utf8", "-B", str(HERE.parent / "v084/build.py"),
            "--source", str(stage), "--output", str(visual),
            "--version", "0.9 RC",
        ], check=True)
        verified = Path(work) / "Strancice_V09_RC.html"
        subprocess.run([
            sys.executable, "-X", "utf8", "-B", str(HERE.parent / "v085/build.py"),
            "--source", str(visual), "--output", str(verified),
        ], check=True)
        verified.replace(REVIEW / "Strancice_V09_RC.html")

if __name__ == "__main__":
    build()
