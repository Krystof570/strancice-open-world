"""Remove obsolete baked ground inside the rebuilt Pivovarská carriageway."""
from base64 import b64decode, b64encode
import gzip
import numpy as np
from shapely import constrained_delaunay_triangles, union_all
from shapely.geometry import Polygon, box

LO, HI = (714.3, 1095.7), (781.8, 1143.8)
CENTRE = 853
PIXELS = np.array([128,512,128], dtype=float)

def dynamic_road(spec):
    pave=spec["paving"]
    x,z=LO
    X,Z=HI
    triangles=np.frombuffer(gzip.decompress(b64decode(pave["raw"])),dtype="<u2").reshape(-1,7)
    road=[]
    for i in range(int(x//32),int(X//32)+1):
        for j in range(int(z//32),int(Z//32)+1):
            start,count=pave["tiles"].get(str(i+128*j),(0,0))
            for row in triangles[start//7:start//7+count]:
                if row[0]<5:
                    road.append(Polygon(row[1:].reshape(3,2)/500+[i*32,j*32]))
    # Protect the kerb and the crossing beyond the surveyed stretch.
    return union_all(road).buffer(-.014).intersection(box(*LO,*HI))

def erase_lane(spec, grid):
    road = dynamic_road(spec)
    assert road.is_valid and road.area > 250
    h=np.frombuffer(gzip.decompress(b64decode(grid)),dtype="<i2",
                    count=CENTRE*((1216-spec["north"])*2+1)).reshape(-1,CENTRE)
    datum=np.array([600,-45,spec["bias"]])
    edited=[0,0]
    for key,pair in spec["chunks"].items():
        for lod,encoded in enumerate(pair):
            meta=spec["batches"][key][lod]
            offset,stride,count,groups=meta
            if count==0 or all(a+r<LO[0] or a-r>HI[0] or z+r<LO[1] or z-r>HI[1] for a,_,z,r,*_ in groups):
                continue
            raw=gzip.decompress(b64decode(encoded))
            original=np.frombuffer(raw[:offset//10*10],"<u2").reshape(-1,5)
            idx=np.frombuffer(raw,dtype="<u"+str(stride),count=count,offset=offset).reshape(-1,3)
            world=original[:,:3]/PIXELS+datum
            tri=world[idx]
            cx,cy,cz=tri.mean(axis=1).T
            normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            on_site=(tri[:,:,0].max(axis=1)>LO[0])&(tri[:,:,0].min(axis=1)<HI[0])&(
                tri[:,:,2].max(axis=1)>LO[1])&(tri[:,:,2].min(axis=1)<HI[1])
            floor=np.zeros_like(on_site)
            rows=np.where(on_site)[0]
            ix=np.rint((cx[rows]-630)*2).astype(int).clip(0,h.shape[1]-1)
            iz=np.rint((cz[rows]-spec["north"])*2).astype(int).clip(0,h.shape[0]-1)
            floor[rows]=np.abs(cy[rows]-h[iz,ix]*.001)<.5
            work=np.where(floor&(np.abs(normal[:,1])>1.3*np.maximum(abs(normal[:,0]),abs(normal[:,2]))))[0]
            repl={}
            vertices=original.tolist()
            added={}
            for n in work:
                ring=tri[n][:,[0,2]]
                face=Polygon(ring)
                if face.area<1e-8 or not face.intersects(road):
                    continue
                cutting=face.intersection(road)
                if cutting.area<.00005:
                    continue
                matrix=(ring[1:]-ring[0]).T
                orientation=np.linalg.det(matrix)
                parts=constrained_delaunay_triangles(face.difference(road,grid_size=.002))
                replacement=[]
                colors=original[idx[n],3:].copy().view("u1").reshape(-1,4)
                for f in parts.geoms:
                    points=np.asarray(f.exterior.coords)[:3]
                    if np.linalg.det(points[1:]-points[0])*orientation<0:
                        points=points[[0,2,1]]
                    uv=np.linalg.solve(matrix,(points-ring[0]).T).T
                    w=np.column_stack((1-uv.sum(axis=1),uv))
                    xyz=np.rint(((w@tri[n])-datum)*PIXELS).clip(0,65535).astype(int)
                    if len({tuple(p) for p in xyz})<3 or not np.any(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])):
                        continue
                    rgb=np.rint(w@colors[:,:3]).clip(0,255).astype(int)
                    ids=[]
                    for (x,y,z),(r,g,b) in zip(xyz,rgb):
                        data=(x,y,z,r+256*g,b+256*int(colors[0,3]))
                        if data not in added:
                            added[data]=len(vertices)
                            vertices.append(data)
                        ids.append(added[data])
                    replacement.extend(ids)
                repl[n]=replacement
            if not repl:
                continue
            indices=[]
            new_groups=[]
            for g in groups:
                first,n=g[4:]
                start=len(indices)
                for i in range(first//3,(first+n)//3):
                    indices.extend(repl[i] if i in repl else idx[i].tolist())
                amount=len(indices)-start
                if amount:
                    new_groups.append([*g[:4],start,amount])
            vertex_bytes=np.asarray(vertices,dtype="<u2").tobytes()
            stride=2 if len(vertices)<=65536 else 4
            face_bytes=np.asarray(indices,dtype="<u"+str(stride)).tobytes()
            pair[lod]=b64encode(gzip.compress(vertex_bytes+face_bytes,6,mtime=0)).decode()
            meta[:]=[len(vertex_bytes),stride,len(indices),new_groups]
            edited[lod]+=len(repl)
    print("Baked Pivovarská faces clipped",edited)
