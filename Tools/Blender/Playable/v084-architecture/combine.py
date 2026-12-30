"""Integration smoke build using the other team's unchanged v084 directory."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from build import HERE, OUT, build

graphics = (Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'v084').resolve()
if not (graphics/'build.py').is_file():
    sys.exit('Pass the v084 directory from the graphics worktree.')
with tempfile.TemporaryDirectory(dir=OUT) as work:
    review = Path(work)/'Saved/Review'
    review.mkdir(parents=True)
    build(OUT/'Strancice_V083.html', review/'Strancice_V083.html', stage=True)
    subprocess.run([sys.executable, '-X', 'utf8', '-B', str(graphics/'build.py')],
                   cwd=work, check=True)
    shutil.copyfile(review/'Strancice_V084.html', OUT/'Strancice_V084_combined.html')
