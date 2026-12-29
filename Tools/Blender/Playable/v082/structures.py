"""Street-facing entrances, registry footprints and selective baked-mesh edits."""
import numpy as np
import shapely as sh
from shapely import Point,Polygon,LineString

# Only five strong matches in docs/v081-audit/mezery.md.
additions={-86125960:(3.9,0x855140),-86126003:(2.7,0x524749),-86126471:(3.25,0x924e3c),
           -86126753:(2.95,0x774739),-367956645:(5.25,0x605e60)}

def frontages(spec,buf):
    r=spec['region']
    lots=[Polygon(p) for p,*_ in r['homes']]
    streets=[LineString([a,b]) for a,b,n,k,t in r['lines'] if k not in ('rail','motorway','track')]
    tree=sh.STRtree(streets)
    buildings=sh.STRtree(lots)
    doors=spec['doors']={}
    annex=spec['annex']=[]
    mask=np.frombuffer(buf,np.uint8,offset=853*969*2).reshape(3873,3409)
    # Single parked car baked into the centreline at Revoluční. Only its
    # mapped obstacle pixels in this otherwise empty road corridor are removed.
    window=np.s_[1717:1774,2228:2279]
    Z,X=np.mgrid[window]
    u,v=630+X/8-911.64,732+Z/8-950.1
    mask[window][(abs(.625*u-.781*v)<2.78)&(abs(.781*u+.625*v)<1.43)]=0
    for (p,i,*_),lot in zip(r['homes'],lots):
        a,b,c,d=lot.bounds
        if int(i) in additions:
            annex.append([i,p,*additions[int(i)]])
            w=np.s_[int(8*(b-733)):int(8*(d-731)),int(8*(a-631)):int(8*(c-629))]
            z,x=np.mgrid[w]
            mask[w][sh.contains_xy(lot.buffer(.08),630+x/8,732+z/8)]=1
        if 630<=(a+c)/2<1056 and 734<=(b+d)/2<1216:continue
        # Maximise useful frontage rather than taking the registry's first edge.
        candidates=[]
        for j,(A,B) in enumerate(zip(p,p[1:]),1):
            u,v=np.subtract(B,A)
            L=np.hypot(u,v)
            if L<2.1:continue
            u,v=u/L,v/L
            x,z=np.mean([A,B],axis=0)
            side=-1 if lot.exterior.is_ccw else 1
            X,Z=x-side*v,z+side*u
            shared=len(buildings.query(Point(X,Z),predicate='intersects'))>0
            centre=Point(x,z)
            line=streets[tree.nearest(centre)]
            dest=line.interpolate(line.project(centre))
            dx,dz=dest.x-x,dest.y-z
            D=np.hypot(dx,dz)
            face=side*(u*dz-v*dx)/max(.01,D)
            candidates.append((D-7*face-min(L,13)*.38+shared*150,j,side))
        _,edge,side=min(candidates)
        doors[i]=[edge,side]
    assert len(annex)==5
    print('Frontages',len(doors),'annexes',len(annex),flush=True)

def remove_old(spec):
    roofs={14545101:5.24,26715031:1.63,26715023:-.01,27498506:-1.12}
    areas={int(i):Polygon(p).buffer(.48) for p,i,*_ in spec['region']['homes'] if int(i) in roofs}
    counts=[0,0]
    def keep(tri,rgb,lod):
        x,y,z=tri.mean(axis=1).T
        col=rgb[:,:3].astype(int)@[65536,256,1]
        # The old turquoise carriage shares steel colours with the track.
        # Retain railheads, sleepers and ballast beneath the original wheels.
        inside=(x>915.47)&(x<940.55)&(abs(z-867.91-(x-928)*.017)<1.56)&(y<-10.16)&(y>-15.01)
        remove=inside&(np.isin(col,[0x37383b,0x447380,0xdddcd0,0x2b3036,0x292a29,0x983331,0xc6a743,0x575b53,
                                     0xaba299,0xf0e8cd,0xd4dfde,0x56524c])|((y>-14.96)&np.isin(col,[0x76573f,0x9b9a98])))
        counts[lod]+=int(remove.sum())
        vehicle=(x>909.56)&(x<913.75)&(z>947.8)&(z<952.4)&(y>-12.23)&(y< -10.48)
        remove|=vehicle&np.isin(col,[0x292a29,0x2c2c2b,0x2b3031,0x983331,0xc17c37,0x37383b,0x3a3c3b,
            0x9e3e3d,0x423f3d,0x56524c,0x545558,0x2d4b66,0x335969,0x76726c,0x998e79,0x989b9a,
            0xaeafae,0xd6d1bd,0xf0e8cd,0xd4dfde,0xadbec1])
        # Duplicated half of the border house belongs to a clipped centre
        # tile. The complete generated footprint supersedes it.
        old=(x>719.37)&(x<729.76)&(z>730.2)&(z<739.25)&(y>-3.34)
        remove|=old&np.isin(col,[0x545352,0x9da78c,0x566c74,0x899399,0xa1a099,0x736f6b,0xd6dad4,0x685448,0x567381,0x41535a])
        remove|=(x>886)&(x<895.6)&(z>1011)&(z<1023.2)&np.isin(col,[0x52693b,0x426035,0xb7ad9a])
        for i,area in areas.items():
            a,b,c,d=area.bounds
            near=(x>a)&(x<c)&(z>b)&(z<d)&(y>roofs[i]-.07)
            if not near.any():continue
            drop=[0xb1ac9c,0x8c7b75] if i==14545101 else [0xba6349,0x584739,0xdcd4bd,0x545558]
            remove[near]|=sh.contains_xy(area,x[near],z[near])&np.isin(col[near],drop)
        return ~remove
    from geometry import refresh
    refresh(spec,keep)
    assert min(counts)>300
    print('Replaced train triangles per LOD',counts,flush=True)
