from route import *
from shapely.ops import linemerge
walk=here.parent/'Walk'
folder=root/'Saved/Walk'
encode=lambda b:base64.b64encode(gzip.compress(b,3,mtime=0)).decode()
spec=json.loads(source.split('const spec=')[1].split(';',1)[0])
spec['route']=track
spec['streets']=[np.array(g.coords).round(1).tolist() for g,m in roads.values() if g.intersects(axis.envelope.buffer(250))]
paths={int(m['osm_id']):g.geoms[0] for g,m in features(GEO/'strancice_osm.gpkg','paths')}
cross=next(g for g,m in features(GEO/'strancice_osm.gpkg','public_features') if int(m['osm_id'])==13902349864)
line=LineString(list(paths[1525239651].coords)+list(cross.coords)+list(paths[1525239652].coords))
# Select continuous walking space on both sides of the crossing.
pivot=line.project(cross)
sidewalk=[]
for d in np.arange(-65,31):
    p=line.interpolate(pivot+d)
    a,b=np.rint((np.array(p.coords[0])-[630,732])*8).astype(int)
    if blocked[b,a]:print('blocked foot',d)
    sidewalk.append([round(p.x,3),round(p.y,3)])
spec['pavement']=sidewalk
geo=np.fromfile(folder/'geometry.bin','u1').reshape(-1,3,10)
spec['chunks']={}
for a,h,b,r,k,n in spec['tiles']:
    part=geo[k//3:(k+n)//3]
    v=np.ascontiguousarray(part[:,:,:6]).view('<u2').astype(float)/[128,512,128]
    mag=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    spec['chunks'][k]=[encode(part.tobytes()),encode(part[mag>.055].tobytes())]
person=[]
def box(center,size,color,kind):
    for axis0 in range(3):
        for sign in (-1,1):
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
                q=center+np.roll([sign,i,j],axis0)*np.array(size)/2
                person.append(np.rint((q+3)*4096).astype('<u2').tobytes()+bytes([*color,kind]))
for side in [-1,1]:
    box([0,.11*side,.44],[.19,.17,.88],[42,56,74],11+side)
    box([0,.26*side,1.14],[.14,.14,.59],[181,92,42],11-side)
box([0,0,1.14],[.33,.43,.69],[195,100,47],0)
box([0,0,1.62],[.25,.25,.3],[193,145,111],0)
box([0,0,1.76],[.26,.27,.12],[55,41,33],0)
spec['models']={'car':encode((folder/'lipa.bin').read_bytes()),'person':encode(b''.join(person))}
from compose import compose
html=compose(spec,grid)
out=root/'Saved/Review/Strancice_V0771.html'
out.write_text(html,encoding='utf8')
print(out.stat().st_size)
