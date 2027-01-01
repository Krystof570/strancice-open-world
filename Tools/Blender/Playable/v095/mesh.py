"""Remove exact coincident baked faces introduced when cuts snap to the vertex grid."""
from base64 import b64decode,b64encode
import gzip
import json
from pathlib import Path
import sys

import numpy as np

def clean(spec):
    removed=[0,0]
    for key,pair in spec["chunks"].items():
        for lod,packed in enumerate(pair):
            meta=spec["batches"][key][lod]
            offset,stride,count,groups=meta
            if count==0:
                continue
            raw=gzip.decompress(b64decode(packed))
            v=np.frombuffer(raw[:offset//10*10],"<u2").reshape(-1,5)
            idx=np.frombuffer(raw,dtype="<u"+str(stride),count=count,offset=offset).reshape(-1,3)
            xyz=v[idx,:3]
            order=np.lexsort(xyz.transpose(2,0,1),axis=1)
            canonical=np.take_along_axis(xyz,order[:,:,None],axis=1).reshape(-1,9)
            # Use coordinates independently of normals, face winding or material.
            _,pos=np.unique(canonical,axis=0,return_index=True)
            if len(pos)==len(idx):
                continue
            kept=np.zeros(len(idx),bool)
            kept[pos]=True
            end=0
            next_groups=[]
            for g in groups:
                first,n=g[4:]
                run=int(kept[first//3:(first+n)//3].sum())*3
                if run:
                    next_groups.append([*g[:4],end,run])
                    end+=run
            new=idx[kept].tobytes()
            assert len(new)==end*stride
            pair[lod]=b64encode(gzip.compress(raw[:offset]+new,6,mtime=0)).decode()
            meta[:]=[offset,stride,end,next_groups]
            removed[lod]+=len(idx)-len(pos)
    return removed

if __name__=="__main__":
    path,report_path=map(Path,sys.argv[1:])
    a,b=path.read_text("utf8").split("const spec=",1)
    spec,end=json.JSONDecoder().raw_decode(b)
    report=json.loads(report_path.read_text("utf8"))
    results=clean(spec)
    if any(results):
        tmp=path.with_suffix(".partial")
        tmp.write_text(a+"const spec="+json.dumps(spec,ensure_ascii=False,separators=(",",":"))+b[end:],"utf8")
        tmp.replace(path)
    report["duplicate_baked_faces_removed"]=results
    report_path.write_text(json.dumps(report,ensure_ascii=False,separators=(",",":")),"utf8")
    print("Baked duplicates removed",results)
