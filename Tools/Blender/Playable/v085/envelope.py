"""Generate the minimum south-side reach of the actual unit around the platform."""
import numpy as np

def platform_limit(path, half_width, half_length):
    coords=np.asarray(path,dtype=float)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(coords[:,:2],axis=0),axis=1))]
    cols=np.arange(808.,1036.01,.5)
    encroachment=np.full_like(cols,np.inf)
    begin=np.interp(790,coords[:,0],arc)
    end=np.interp(1058,coords[:,0],arc)
    t=np.arange(begin,end,.125)
    points=lambda d:np.stack([np.interp(t+d,arc,coords[:,i]) for i in [0,1]],axis=1)
    a,b=points(-9.5),points(9.5)
    center=(a+b)/2
    tangent=(b-a)/np.linalg.norm(b-a,axis=1)[:,None]
    normal=tangent[:,::-1]*[-1,1]
    quad=np.stack([center+s*half_length*tangent+r*half_width*normal
                    for s,r in [(-1,-1),(1,-1),(1,1),(-1,1)]],axis=1)
    for p,q in zip(quad.transpose(1,0,2),np.roll(quad,-1,axis=1).transpose(1,0,2)):
        # Min of intersections of the vertical plane X with the convex footprint.
        left=np.minimum(p[:,0],q[:,0])[:,None]
        right=np.maximum(p[:,0],q[:,0])[:,None]
        relevant=(left<=cols)&(right>=cols)
        dx=q[:,0]-p[:,0]
        u=(cols[None,:]-p[:,0,None])/np.where(abs(dx)>1e-8,dx,1)[:,None]
        values=p[:,1,None]+(q[:,1]-p[:,1])[:,None]*u
        encroachment=np.minimum(encroachment,np.where(relevant,values,np.inf).min(axis=0))
    assert np.isfinite(encroachment).all()
    return np.round(encroachment-.037,4).tolist()

def stock_size(unit):
    import base64,gzip
    values=np.frombuffer(gzip.decompress(base64.b64decode(unit['raw'])),'<i2').reshape(-1,5)[:,:3]*.0005
    shells=[]
    for i in range(3):
        start,count=unit['ranges']['body'+str(i)]
        shells.append(values[start:start+count])
    xyz=np.concatenate(shells)
    return float(np.abs(xyz[:,2]).max()),float(np.abs(xyz[:,0]).max())
