"""Audit the part of the 471 profile above the body sweep.

The final 27 mm at the contact shoe is handled by the separate contact-wire
test. The head projection and rise come from the same packed train and profile.
"""
from base64 import b64decode
import gzip
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v085"))
from validator import baked, boxes, specification, train_sweep

def upper_profile(page, probe):
    spec=specification(page)
    stock=json.JSONDecoder().raw_decode(page[page.rindex('})({"doors"')+3:])[0]
    unit=np.frombuffer(gzip.decompress(b64decode(stock["raw"])),"<i2").reshape(-1,5)
    models=[]
    for i in range(3):
        at,n=stock["ranges"]["body"+str(i)]
        points=unit[at:at+n,:3]*.0005
        models.append(dict(car=i,xyz=np.ptp(points,axis=0).round(3).tolist(),
                           upper=points[points[:,1]>4.719]))
    fixtures=[]
    for g in probe["geometry"]:
        kind,x,z=g["tag"]
        points=np.asarray(g["values"]).reshape(-1,3,7)[:,:,:3]
        coords=np.concatenate([points,boxes(g["modules"])])
        fixtures.append((f"{kind}-{x}-{z}",coords))
    frames=probe["railSamples"]
    out={}
    for m in models:
        i=m["car"]
        points=m.pop("upper")
        if not len(points):
            continue
        left,bottom,near=points.min(axis=0)
        right,top,far=points.max(axis=0)
        center_x=(left+right)*.5
        center_z=(near+far)*.5
        band_top=min(top,5.77) if i==0 else top
        envelope=[(bottom,band_top,np.array([(right-left)*.5,(band_top-bottom)*.5,(far-near)*.5]))]
        adjusted=[]
        for dist,*poses in frames:
            x,y,z,yaw,grade=poses[i]
            co,si=np.cos(yaw),np.sin(yaw)
            adjusted.append([dist,[x+center_x*co-center_z*si,y+center_x*grade,z+center_x*si+center_z*co,yaw,grade],
                             poses[1],poses[2]])
        for lod in (0,1):
            mesh=[(f"baked-{key}",tri) for key,tri,_ in baked(spec,lod)]
            hits,witness,tests=train_sweep(fixtures+mesh,adjusted,envelope)
            out[f"{i}-{lod}"]=dict(checks=tests,clusters=len(hits),
                                  witnesses=[dict(group=k[0],x=v[0],y=v[1],z=v[2],s=v[3],count=hits[k])
                                             for k,v in witness.items()])
    return {"body_dimensions":models,"motion_frames":len(frames),"upper":out,"head_contact":"see V093 contact test"}

if __name__=="__main__":
    page,probe,out=map(Path,sys.argv[1:])
    report=upper_profile(page.read_text("utf8"),json.loads(probe.read_text("utf8")))
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")
    print(json.dumps(report,ensure_ascii=False))
