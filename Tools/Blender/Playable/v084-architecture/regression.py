"""Run the same V083 browser checks with V084A input and a separate output."""
import subprocess
import sys
from pathlib import Path

here = Path(__file__).parent
for test in (sys.argv[1:] or ['walk','through','ride','clearance']):
    ext = '.py' if test == 'clearance' else '.cjs'
    code = (here.parent/'v083'/(test+ext)).read_text('utf8')
    code = code.replace('V083','V084A').replace('qa83','qa84').replace('test083','test084A')
    cmd = [sys.executable,'-X','utf8','-'] if ext == '.py' else ['node','-']
    if test == 'through':
        cmd += ['Saved/Review/Strancice_V084A.html','Saved/Review/through84.json']
    print(test, flush=True)
    subprocess.run(cmd, input=code.encode('utf8'), check=True)
