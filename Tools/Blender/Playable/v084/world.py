"""Generate masks from already licensed geometry. No photos or external requests."""
import numpy as np, base64, gzip, json, io
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,gaussian_filter

def world(data):
    spec=json.loads(data)
    region=spec['region']
    def raster(polygons):
        im=Image.new("L",(2048,2048));pen=ImageDraw.Draw(im)
        for ring in polygons:
            if len(ring)>2:pen.polygon([tuple(q[:2]) for q in ring],fill=1)
        return np.asarray(im,dtype='f')
    lake=raster(region['ponds'])
    houses=raster([h[0] for h in region['homes']])
    field=raster([r for r,k in region['cover'] if k=='farmland'])
    layers=[distance_transform_edt(lake)/12,gaussian_filter(houses,3),gaussian_filter(field,1)]
    im=Image.fromarray(np.uint8(np.clip(np.stack(layers,axis=2)*255,0,255)))
    buf=io.BytesIO();im.save(buf,format="PNG")
    # Anchor foliage only to existing crown vertices. One twig per occupied voxel.
    pts=[]
    for n,ch in spec['chunks'].items():
        raw=gzip.decompress(base64.b64decode(ch[0]))
        offset=spec['batches'][n][0][0]
        a=np.frombuffer(raw[:offset//10*10],dtype='u1').reshape(-1,10)
        v=a[a[:,9]==6]
        if len(v):pts.append(v[:,:6].copy().view('<u2')/[128,512,128]+[600,-45,spec['bias']])
    p=np.concatenate(pts)
    _,indices=np.unique(np.floor(p/.86).astype('i'),axis=0,return_index=True)
    twigs=p[indices].round(2).tolist()
    print(len(twigs),'crown samples',len(region['homes']),'regional plans',len(region['ponds']),'water polygons')
    return base64.b64encode(buf.getvalue()).decode(),json.dumps(twigs,separators=(',',':'))
