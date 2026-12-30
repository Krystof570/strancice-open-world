"""Broad phase of the standing train vs. indexed station geometry at both LODs.
Generated scenery, platforms, moving meshes and catenary require separate checks.
"""
from pathlib import Path
import numpy as np
import gzip, json, base64

page = Path('Saved/Review/Strancice_V083.html').read_text('utf8')
spec = json.loads(page.split('const spec=')[1].split(';')[0])
xx, zz, yy = np.asarray(spec['rail83']['line']).T
for lod in [0, 1]:
    hits = total = 0
    for key, pair in spec['chunks'].items():
        off, stride, count, parts = spec['batches'][key][lod]
        if all(abs(a-958) > 42+r or abs(b-879) > 4+r for a,h,b,r,*_ in parts):
            continue
        data = gzip.decompress(base64.b64decode(pair[lod]))
        vertices = np.frombuffer(data[:off//10*10], '<u2').reshape(-1,5)
        faces = np.frombuffer(data[off:], '<u'+str(stride)).reshape(-1,3)
        pts = vertices[:,:3]/[128,512,128]+[600,-45,spec['bias']]
        x,y,z = pts[faces].transpose(2,0,1)
        lateral = z-np.interp(x,xx,zz)
        dy = y-np.interp(x,xx,yy)
        candidate = ((lateral.min(1)<1.55)&(lateral.max(1)>-1.55)&
                     (x.max(1)>918)&(x.min(1)<998)&(dy.min(1)<4.69)&(dy.max(1)>.05))
        hits += int(candidate.sum())
        total += len(faces)
    print('LOD',lod,'station area facets',total,'possible intersections',hits)
    assert total>0 and hits==0
