"""Small additions in the ortho's eastern strip outside the baked centre."""
from base64 import b64decode
import gzip
import numpy as np
import shapely as sh
from plan import unpack,pack,encode,subgrade_cells,tile_origin,node_partition,union,subtract,intersection,material
# Local metres. Driveway edges interpreted from 25 cm orthophotography.
APRON=[
 ('garaz-jih',11,[(1104.32,1060.74),(1109.92,1060.58),(1110.24,1065.61),(1104.5,1065.8)]),
 ('garaz-sever',13,[(1118.36,1051.91),(1122.56,1051.54),(1123.32,1059.45),(1118.55,1059.8)]),
 ('kratka',11,[(1073.4,1092.24),(1077.5,1092.24),(1081.8,1108.82),(1081.29,1113.78),
                (1064.11,1118.42),(1059.42,1100.98),(1062.5,1100.03),(1065.75,1111.25),(1076.36,1108.7),(1072.18,1093.18)]),
 ('ke-skale',13,[(1131.45,1118.1),(1135.29,1118.2),(1135.61,1127.5),(1135.5,1133.47),(1131.8,1133.62)]),
 ('revolucni',14,[(1058.42,918.5),(1064.6,919.47),(1062.17,933.51),(1059.08,932.98)]),
 ('brezova',11,[(1127.1,1215.68),(1133.41,1212.39),(1134.95,1215.36),(1128.57,1218.56)]),
]
def improve(spec, additions=APRON, protected=None):
    source=unpack(spec['paving'])
    shapes=[sh.Polygon(h[0]) for h in spec['region']['homes']]
    barriers=[]
    for x,z,u,v,w,d,*_ in spec['gardens']:
        if x>1054 and x<1158 and 910<z<1250:
            barriers.append(sh.Polygon([(x+a*u-b*v,z+a*v+b*u) for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]]))
    mask=sh.union_all([g for g in shapes if g.bounds[2]>1054 and g.bounds[0]<1158]+barriers).buffer(.04)
    changes={}
    areas={}
    for name,k,ring in additions:
        shape=sh.Polygon(ring)
        assert shape.is_valid and (protected is not None or shape.bounds[0]>1056)
        shape=subtract(shape,mask if protected is None else protected)
        if shape.is_empty:continue
        areas[name]=0.
        x,z,r,b=shape.bounds
        for i in range(int(x//32),int(r//32)+1):
            for j in range(int(z//32),int(b//32)+1):
                key=i+128*j
                part=intersection(shape,sh.box(i*32,j*32,i*32+32,j*32+32))
                if not part.is_empty:changes.setdefault(key,[]).append((name,k,part))
    cells=np.frombuffer(gzip.decompress(b64decode(spec['surface86']['cells'])),np.uint8).reshape(2016,2016).copy()
    altered={}
    for key,parts in changes.items():
        origin=tile_origin(key)
        arr=source.get(key,np.empty((0,7),dtype=int))
        triangles=sh.polygons(arr[:,1:].reshape(-1,3,2)/500+origin)
        sections={int(k):list(triangles[arr[:,0]==k]) for k in sorted(set(arr[:,0]))}
        owned=union(g for k,v in sections.items() if material(k) for g in v)
        before=owned
        for name,k,part in parts:
            extra=subtract(part,owned)
            if extra.area<.001:continue
            areas[name]+=extra.area
            sections.setdefault(k,[]).append(extra)
            owned=union([owned,extra])
        planes=node_partition(sections)
        altered[key]=union(g for k,g in planes.items() if material(k))
        assert before.difference(altered[key]).area<.01
        faces=[]
        for k,g in planes.items():
            tri=sh.get_parts(sh.constrained_delaunay_triangles(g))
            coords=sh.get_coordinates(tri).reshape(-1,4,2)[:,:3]
            xy=np.rint((coords-origin)*500).astype(int).reshape(-1,6)
            if len(xy):faces.append(np.column_stack([np.full(len(xy),k),xy]))
        source[key]=np.vstack(faces)
    cells |= subgrade_cells(altered)
    spec['surface86']['cells']=encode(cells.tobytes())
    spec['paving']=pack(source)
    key='aprons92' if protected is None else 'public93'
    spec[key]={k:round(v,3) for k,v in areas.items()}
    print(spec[key])
