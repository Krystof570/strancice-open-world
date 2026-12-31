"""Clear stale cells on narrowly surveyed, unobstructed ground corridors."""
from base64 import b64decode, b64encode
import gzip
import numpy as np
from shapely import union_all
from shapely.geometry import LineString, Point, Polygon

# These locations are outside rail and elevated-deck routes. Existing
# hedges, walls, building footprints and the planter beside 3140 are kept.
CORRIDORS = [
    ("osa-2690",((956.49,990.77),(959.18,992.63))),
    ("osa-3066",((944.76,904.51),(945.48,903.69))),
    ("osa-3156",((943.51,1081.15),(947.08,1084.46))),
    ("osa-3157",((947.08,1084.46),(948.34,1085.63))),
]

def correct(spec,encoded):
    size=spec["barrier_grid"]
    width,height,scale=(size[k] for k in ("width","height","per_m"))
    north=spec["north"]
    raw=gzip.decompress(b64decode(encoded))
    first=len(raw)-width*height
    heights=np.frombuffer(raw,dtype="<i2",count=first//2).reshape(-1,853)
    mask=np.frombuffer(raw,dtype="u1",offset=first).copy().reshape(height,width)
    buildings=[Polygon(p).buffer(.26) for p,*_ in spec["region"]["homes"]]
    report={}
    for id,points in CORRIDORS:
        corridor=LineString(points).buffer(.255)
        x,z,X,Z=corridor.bounds
        protected=[p for p in buildings if p.intersects(corridor)]
        # Expand clipping by the player's shoulder radius when testing walls.
        reach=corridor.buffer(.27)
        for key,pair in spec["chunks"].items():
            off,stride,count,groups=spec["batches"][key][0]
            if count==0 or all(a+r<x-.4 or a-r>X+.4 or b+r<z-.4 or b-r>Z+.4 for a,_,b,r,*_ in groups):
                continue
            mesh=gzip.decompress(b64decode(pair[0]))
            v=np.frombuffer(mesh[:off//10*10],"<u2").reshape(-1,5)[:,:3]
            v=v/[128,512,128]+[600,-45,spec["bias"]]
            faces=np.frombuffer(mesh,dtype="<u"+str(stride),count=count,offset=off).reshape(-1,3)
            xyz=v[faces]
            visible=(xyz[:,:,0].max(axis=1)>x-.3)&(xyz[:,:,0].min(axis=1)<X+.3)&(
                xyz[:,:,2].max(axis=1)>z-.3)&(xyz[:,:,2].min(axis=1)<Z+.3)
            for face in xyz[visible]:
                centre=face.mean(axis=0)
                a=int(np.clip(round((centre[0]-630)*2),0,852))
                b=int(np.clip(round((centre[2]-north)*2),0,len(heights)-1))
                ground=heights[b,a]*.001
                n=np.cross(face[1]-face[0],face[2]-face[0])
                # Keep faces of walls/retaining elements and substantial
                # above-ground objects. The ground triangulation is not a wall.
                if abs(n[1])>1.3*max(abs(n[0]),abs(n[2])) and np.ptp(face[:,1])<.16 and abs(centre[1]-ground)<.26:
                    continue
                if face[:,1].max()<ground+.20 or face[:,1].min()>ground+1.78:
                    continue
                plan=Polygon(face[:,[0,2]])
                if not plan.is_valid or plan.area<.0001:
                    plan=LineString(face[:,[0,2]]).buffer(.02)
                if reach.intersects(plan):
                    protected.append(plan.buffer(.19))
        clear=corridor.difference(union_all(protected))
        changed=0
        for i in range(round((x-630)*scale),round((X-630)*scale)+1):
            for j in range(round((z-north)*scale),round((Z-north)*scale)+1):
                X1,Z1=630+i/scale,north+j/scale
                if mask[j,i] and clear.covers(Point(X1,Z1)):
                    mask[j,i]=0
                    changed+=1
        report[id]=changed
    print("Verified walkable mask cells",report)
    return b64encode(gzip.compress(raw[:first]+mask.tobytes(),6,mtime=0)).decode(),report
