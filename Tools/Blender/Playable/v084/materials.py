"""Generate periodic, world-scaled material fields from a fixed seed. No photo inputs."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image

def generate(folder,size=2048):
    folder.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(471071971)
    z,x=np.mgrid[:size,:size].astype('f')/size
    def noise(n,m=None):
        m=m or n
        a=rng.standard_normal((n,m),dtype='f')
        return map_coordinates(a,[z*n,x*m],order=1,mode='grid-wrap')
    def bake(name,*channels):
        def normalize(a):return np.clip(128+(a-a.mean())*43/a.std(),1,254).astype('u1')
        Image.fromarray(np.stack([normalize(a) for a in channels],axis=-1)).save(folder/(name+'.jpg'),quality=92,subsampling=0)
    # Large weather patterns, roughness detail and grass fibres.
    cloud=sum(noise(n)*(.62**j) for j,n in enumerate([8,16,32,64,128,256,512]))
    cloud=gaussian_filter(cloud,2,mode='wrap')
    grain=noise(2048)*.72+noise(470)*.68+noise(154)*.4+noise(41)*.28+noise(14)*.23
    grass=noise(350,1600)+.65*noise(830,610)+.5*noise(126)+.4*noise(32)
    bake('terrain',cloud,grain,grass)
    # Toroidal Voronoi, two closest sites per texel for joints between stones.
    count=93
    sites=rng.uniform(.09,.91,(count,count,3)).astype('f')
    u=x*count+.075*noise(341);v=z*count+.075*noise(341)
    i=np.floor(u).astype('i');j=np.floor(v).astype('i')
    d1=np.full_like(x,20);d2=d1.copy();shade=x*0
    for a in [-1,0,1]:
        for b in [-1,0,1]:
            q,r,c=sites[(j+a)%count,(i+b)%count].transpose(2,0,1)
            dist=(u-i-b-q)**2+(v-j-a-r)**2
            shade=np.where(dist<d1,c,shade)
            d2=np.minimum(d2,np.maximum(dist,d1));d1=np.minimum(d1,dist)
    groove=np.exp(-17*(d2-d1))
    gravel=shade-.67*groove-.32*d1+.11*grain
    Y=(z*16+.002*grain)%1;X=(x*14+.5*np.floor(16*z))%1
    tile=.23*np.cos(X*6.283)-.65*Y-.95*np.exp(-np.minimum(1-Y,Y)*30)-.52*np.exp(-np.minimum(X,1-X)*40)+.038*grain
    water=sum(noise(n,2*n)*.69**j for j,n in enumerate([22,47,83,151,247]))
    bake('stone',gravel,tile,gaussian_filter(water,2.4,mode='wrap'))
if __name__=='__main__':generate(Path('Saved/Review/materials84'))
