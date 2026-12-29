"""Recompute both LOD trees after moving or removing indexed geometry."""
import numpy as np
from grade import encode
import gzip,base64

def refresh(spec,filter_triangles=None):
    for tile in spec['tiles']:
        key=str(tile[4])
        for i,b in enumerate(spec['chunks'][key]):
            off,width,n,groups=meta=spec['batches'][key][i]
            if not n:continue
            data=gzip.decompress(base64.b64decode(b))
            v=np.frombuffer(data,'<u2',off//10*5).reshape(-1,5)
            p=v[:,:3]/[128,512,128]+[600,-45,spec['bias']]
            ids=np.frombuffer(data,'<u'+str(width),n,off)
            keep=None
            if filter_triangles:
                t=ids.reshape(-1,3)
                keep=filter_triangles(p[t],v[t[:,0],3:].copy().view('uint8').reshape(-1,4),i)
                ids=ids[keep.repeat(3)]
                spec['chunks'][key][i]=encode(data[:off]+ids.tobytes())
                meta[2]=len(ids)
            start=0
            meta[3]=[]
            for g in groups:
                a,count=g[4:]
                if keep is not None:count=int(keep[a//3:(a+count)//3].sum())*3
                if count:
                    q=p[ids[start:start+count]]
                    g[3:]=[round(float(np.linalg.norm(q-g[:3],axis=1).max())+.025,4),start,count]
                    tile[3]=max(tile[3],round(float(np.linalg.norm(q-tile[:3],axis=1).max())+.025,4))
                    meta[3].append(g)
                    start+=count
            assert start==len(ids)
