"""Read back every image and record exact coverage and comparable camera pairs."""
from pathlib import Path
import csv
import hashlib
import json
import sys
import numpy as np
from PIL import Image
from handoff import TITLES

docs=Path('docs/v085')
root=Path(sys.argv[1])
aerial=sorted((root/'aerial-low').glob('a-*.jpg'))
ground=sorted((root/'ground').glob('*.jpg'))
foot=[p for p in ground if p.name.startswith('p-')]
data=json.loads((docs/'testy/validator-po.json').read_text())
assert len(aerial)==100 and len(foot)==441,(len(aerial),len(foot))
counts=dict(aerial=len(aerial),foot=len(foot),road=0)
for i,s in enumerate(data['sectors']):
    if s['roads']==0:
        continue
    path=root/'ground'/f'r-{i%21:02d}-{i//21:02d}.jpg'
    assert path.is_file(),path
    counts['road']+=1
outliers=[]
for image in [*aerial,*ground]:
    with Image.open(image) as f:
        f.load()
        gray=np.asarray(f.convert('L'))
        if np.std(gray)<4.:
            outliers.append(image.name)
            print('Low contrast preview',image.name)
with (docs/'testy/dvojice.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['id','mean_abs_rgb_change','before_sha256','after_sha256'])
    for key in TITLES:
        a,b=[docs/folder/(key+'.jpg') for folder in ('pred','po')]
        with Image.open(a) as x,Image.open(b) as y:
            assert x.size==y.size==(880,510),(key,x.size,y.size)
            change=np.abs(np.asarray(x,dtype=float)-np.asarray(y,dtype=float)).mean()
        writer.writerow([key,round(float(change),3),*(hashlib.sha256(p.read_bytes()).hexdigest() for p in (a,b))])
print('PASS',counts,'pairs',len(TITLES),'low contrast',len(outliers))
