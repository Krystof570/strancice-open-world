"""Measure as-rendered contact wire versus the modelled pantograph head."""
from pathlib import Path
import base64
import csv
import gzip
import json
import sys
import numpy as np
from validator import specification

def measure(page,probe,output):
    html=page.read_text()
    spec=specification(html)
    unit=json.JSONDecoder().raw_decode(html[html.rindex('})({"doors"')+3:])[0]
    start,count=unit['ranges']['body0']
    values=np.frombuffer(gzip.decompress(base64.b64decode(unit['raw'])),'<i2').reshape(-1,5)[start:start+count,:3]*.0005
    head=values[np.isclose(values[:,1],values[:,1].max())]
    u,y,v=(head.min(axis=0)+head.max(axis=0))/2
    half_width=np.ptp(head[:,2])/2
    # The passenger alignment follows track 0 and, through the station,
    # track 2. Verify that every edge actually has a rendered wire.
    edges={(tuple(a[:3]),tuple(b[:3])) for way in spec['railways'][:8]
           for a,b in zip(way,way[1:])}
    line=spec['rail83']['line']
    assert all((tuple(a),tuple(b)) in edges for a,b in zip(line,line[1:]))
    track=np.asarray(line)
    starts=track[:-1]
    delta=np.diff(track,axis=0)
    axis=delta[:,:2]
    norms=np.maximum(np.einsum('ij,ij->i',axis,axis),1.e-10)
    rows=[]
    for st,forward,*_ in json.loads(probe.read_text())['railSamples']:
        xx,h,zz,a,grade=forward
        co,si=np.cos(a),np.sin(a)
        x,z=xx+u*co-v*si,zz+u*si+v*co
        offset=[x,z]-starts[:,:2]
        t=np.clip(np.einsum('ij,ij->i',offset,axis)/norms,0,1)
        p=starts+t[:,None]*delta
        dist=np.hypot(p[:,0]-x,p[:,1]-z)
        i=int(np.argmin(dist))
        nominal=p[i,2]+5.817
        rendered_head=h+u*grade+y
        rows.append((round(st,3),round(x,3),round(z,3),round(float(dist[i]),5),round(float(nominal-rendered_head),5)))
    with output.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['stationing_m','x','z','horizontal_offset_m','wire_minus_head_m'])
        writer.writerows(rows)
    vals=np.asarray(rows)
    print('samples',len(rows),'pantograph half-width (m)',half_width)
    print('wire horizontal p95 / max (m)',np.quantile(vals[:,3],.95),vals[:,3].max())
    print('wire vertical p95 / max absolute (m)',np.quantile(abs(vals[:,4]),.95),abs(vals[:,4]).max())
    assert np.isfinite(vals).all()
    assert vals[:,3].max()<half_width
if __name__=='__main__':measure(*map(Path,sys.argv[1:]))
