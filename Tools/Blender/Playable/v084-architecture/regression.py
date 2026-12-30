"""Run the same V083 browser checks with V084A input and a separate output."""
import os
import subprocess
import sys
from pathlib import Path

here = Path(__file__).parent
version = os.environ.get('STRANCICE_VERSION','V084A')
destination = os.environ.get('STRANCICE_QA_FOLDER','qa84')
for test in (sys.argv[1:] or ['walk','through','ride','clearance']):
    ext = '.py' if test == 'clearance' else '.cjs'
    code = (here.parent/'v083'/(test+ext)).read_text('utf8')
    code = code.replace('V083',version).replace('qa83',destination).replace('test083','test'+version)
    if version != 'V084A' and ext == '.cjs':
        code = code.replace("await p.click('#resume')","await p.uncheck('#adaptive'); await p.selectOption('#preset','0'); await p.click('#resume')")
    cmd = [sys.executable,'-X','utf8','-'] if ext == '.py' else ['node','-']
    if test == 'through':
        cmd += [f'Saved/Review/Strancice_{version}.html',f'Saved/Review/through-{version}.json']
    print(test, flush=True)
    subprocess.run(cmd, input=code.encode('utf8'), check=True)
