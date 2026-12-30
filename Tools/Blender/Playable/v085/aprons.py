"""Infill the surveyed crossing approaches in the same paved mesh used by height()."""
import gzip
from base64 import b64encode,b64decode
import numpy as np
from shapely import constrained_delaunay_triangles, union_all, box
from shapely.geometry import Polygon

def fill_approaches(pave, crossings):
    cells=pave['tiles']
    old=np.frombuffer(gzip.decompress(b64decode(pave['raw'])),dtype='<u2')
    new=old.tolist()
    totals={}
    for c,extent in zip(crossings[:3],[4.15,4.92,4.13]):
        x,z=c['x'],c['z']
        u,v=np.cos(c['yaw']),np.sin(c['yaw'])
        h=c['length']/2+.08
        apron=Polygon([(x+a*u-d*v,z+a*v+d*u) for a,d in
                       [(-h,-extent),(-h,extent),(h,extent),(h,-extent)]])
        area=0
        for i in range(int((x-8)//32),int((x+8)//32)+1):
            for j in range(int((z-8)//32),int((z+8)//32)+1):
                key=str(i+128*j)
                cell=apron.intersection(box(32*i,32*j,32*(i+1),32*(j+1)))
                if cell.is_empty:
                    continue
                start,count=cells.get(key,(0,0))
                row=np.asarray(new[start:start+7*count],dtype='<u2').reshape(count,7)
                origin=np.array([i*32,j*32])
                surfaces=[Polygon(t[1:].reshape(3,2)/500+origin) for t in row if t[0]<8]
                cell=cell.difference(union_all(surfaces))
                if cell.is_empty or cell.area<1e-4:
                    continue
                area+=cell.area
                triangles=[]
                for face in constrained_delaunay_triangles(cell).geoms:
                    points=np.rint((np.asarray(face.exterior.coords)[:3]-origin)*500).astype(int).clip(0,16000)
                    if len({tuple(q) for q in points})==3:
                        triangles.extend([7,*points.reshape(-1)])
                if triangles:
                    cells[key]=[len(new),count+len(triangles)//7]
                    new.extend(row.flatten().tolist())
                    new.extend(triangles)
        totals[c['id']]=round(area,3)
    pave['raw']=b64encode(gzip.compress(np.asarray(new,dtype='<u2').tobytes(),6,mtime=0)).decode()
    return totals
