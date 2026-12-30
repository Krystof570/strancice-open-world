"""Audit baked and generated geometry and collision sampling in local metres."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import base64
import csv
import gzip
import json
import subprocess
import numpy as np
from shapely import STRtree, box
from shapely.geometry import LineString, Polygon

HERE = Path(__file__).parent

def specification(page):
    return json.JSONDecoder().raw_decode(page.split('const spec=',1)[1])[0]

def baked(spec, lod):
    for key, pair in spec['chunks'].items():
        offset, stride, count, _ = spec['batches'][key][lod]
        if not count:
            continue
        chunk = gzip.decompress(base64.b64decode(pair[lod]))
        vertices = np.frombuffer(chunk[:offset//10*10], '<u2').reshape(-1,5)
        ids = np.frombuffer(chunk,dtype='<u'+str(stride),count=count,offset=offset).reshape(-1,3)
        coords = vertices[:,:3]/[128,512,128]+[600,-45,spec['bias']]
        yield key, coords[ids], vertices[ids[:,0],3:].copy().view('uint8').reshape(-1,4)

def boxes(values):
    if not values:
        return np.empty((0,3,3))
    mods = np.asarray(values).reshape(-1,12)
    corners = np.array([[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],
                        [-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]])
    x,y,z = (mods[:,None,4:7]*corners*.5).transpose(2,0,1)
    co,si = np.cos(mods[:,3,None]),np.sin(mods[:,3,None])
    coords = np.stack((mods[:,0,None]+co*x-si*z,
                       mods[:,1,None]+y+mods[:,8,None]*x,
                       mods[:,2,None]+si*x+co*z),axis=-1)
    faces = [[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,5,1],[0,4,5],
             [1,6,2],[1,5,6],[2,7,3],[2,6,7],[3,4,0],[3,7,4]]
    return coords[:,faces].reshape(-1,3,3)

def overlap_tri_box(tri, half):
    """13-axis separating axis test in the box's local coordinate frame."""
    edges = np.roll(tri,-1,axis=1)-tri
    normals = np.cross(edges[:,0],edges[:,1])[:,None,:]
    sides = np.cross(edges[:,:,None,:],np.eye(3)[None,None,:,:]).reshape(-1,9,3)
    axes = np.concatenate((np.broadcast_to(np.eye(3),(len(tri),3,3)),normals,sides),axis=1)
    projection = np.einsum('tva,tsa->tsv',tri,axes)
    ext = np.abs(axes)@half
    return ~np.any((projection.min(axis=2)>ext)|(projection.max(axis=2)<-ext),axis=1)

def train_sweep(meshes, frames, envelopes):
    # Filter by the continuous alignment, then use 16 m index cells.
    corridor = LineString([(frame[2][0],frame[2][2]) for frame in frames]).buffer(26)
    segments = defaultdict(list)
    arrays, labels = [], []
    for name, tri in meshes:
        avg = tri.mean(axis=1)
        if not len(avg):
            continue
        low, high = tri.min(axis=1),tri.max(axis=1)
        x0,z0,x1,z1 = corridor.bounds
        keep = (high[:,0]>x0)&(low[:,0]<x1)&(high[:,2]>z0)&(low[:,2]<z1)
        # Reject faces well outside the swept corridor, accounting for long edges.
        ax=np.array([(f[2][0],f[2][2]) for f in frames])
        reach=(high[:,2]-low[:,2])/2+19
        keep &= np.abs(avg[:,2]-np.interp(avg[:,0],ax[:,0],ax[:,1]))<reach
        if not np.any(keep):
            continue
        arrays.append(tri[keep])
        labels.extend([name]*int(keep.sum()))
    verts = np.concatenate(arrays)
    lo, hi = verts.min(axis=1), verts.max(axis=1)
    for i,(l,h) in enumerate(zip((lo[:,[0,2]]//16).astype(int),(hi[:,[0,2]]//16).astype(int))):
        for x in range(l[0],h[0]+1):
            for z in range(l[1],h[1]+1):
                segments[x,z].append(i)
    for k in segments:
        segments[k]=np.asarray(segments[k])
    hits = Counter()
    witnesses = {}
    tested = 0
    # Guard volume above the bogies, rail wheels and couplers. Dimensions
    # encompass the model body, excluding the moving pantograph head.
    for frame in frames:
        stationing,*poses=frame
        for (x,y,z,yaw,grade),(min_y,max_y,half) in zip(poses,envelopes):
            cu, su = np.cos(yaw),np.sin(yaw)
            dx = abs(cu)*half[0]+abs(su)*half[2]
            dz = abs(su)*half[0]+abs(cu)*half[2]
            parts = [segments[j,k] for j in range(int((x-dx)//16),int((x+dx)//16)+1)
                     for k in range(int((z-dz)//16),int((z+dz)//16)+1) if (j,k) in segments]
            if not parts:
                continue
            idx = np.unique(np.concatenate(parts))
            margin = abs(grade)*half[0]
            idx = idx[np.all(hi[idx] > [x-dx,y+min_y-margin,z-dz],axis=1)&
                      np.all(lo[idx] < [x+dx,y+max_y+margin,z+dz],axis=1)]
            if not len(idx):
                continue
            tri = verts[idx]-[x,y,z]
            local_x = cu*tri[:,:,0]+su*tri[:,:,2]
            local_z = -su*tri[:,:,0]+cu*tri[:,:,2]
            local = np.stack((local_x,tri[:,:,1]-local_x*grade-(min_y+max_y)/2,local_z),axis=-1)
            tested += len(idx)
            for i in idx[overlap_tri_box(local,half)]:
                label = labels[i]
                pos = verts[i].mean(axis=0)
                hit = (label,int(pos[0]//4)*4,int(pos[2]//4)*4)
                hits[hit] += 1
                witnesses[hit] = [*pos.tolist(),stationing]
    return hits,witnesses,tested

def run(page, out, raw):
    html=page.read_text()
    spec = specification(html)
    controller = json.JSONDecoder().raw_decode(html[html.rindex('})({"doors"')+3:])[0]
    unit = np.frombuffer(gzip.decompress(base64.b64decode(controller['raw'])),'<i2').reshape(-1,5)
    envelopes = []
    for i in range(3):
        start,count = controller['ranges']['body'+str(i)]
        points = unit[start:start+count,:3]*.0005
        deck = points[points[:,1]<4.72]
        low,high=deck[:,1].min(),deck[:,1].max()
        envelopes.append((low,high,np.array([max(abs(deck[:,0])),(high-low)/2,max(abs(deck[:,2]))])))
    if not raw.exists():
        subprocess.run(['node',str(HERE/'probe.cjs'),str(page),str(raw)],check=True)
    data = json.loads(raw.read_text())
    findings = []
    summary = {}
    def add(id,type,x,z,detail,confidence='střední',severity='P2'):
        findings.append(dict(id=id,type=type,x=round(float(x),3),z=round(float(z),3),
            detail=detail,confidence=confidence,severity=severity,status='k ověření',image=''))
    alerts = defaultdict(list)
    for w in data['warnings']:
        alerts[w['type'],w['id']].append(w)
    for (type,id),samples in alerts.items():
        w=samples[0]
        add(id,type,w['x'],w['z'],f"{len(samples)} vzorků, {w['value']}")
    polys, names = [], []
    for ring,id,*_ in spec['region']['homes']:
        g = Polygon(ring)
        if not g.is_valid:
            add(str(id),'neplatny_pudorys',*ring[0],g.wkt[:130])
            g=g.buffer(0)
        if not g.is_empty:
            names.append(id)
            polys.append(g)
    tree = STRtree(polys)
    for i,p in enumerate(polys):
        for j in tree.query(p, predicate='intersects'):
            if j<=i:
                continue
            joint=p.intersection(polys[j])
            if joint.area>1:
                c=joint.centroid
                add(f'ruian-{names[i]}-{names[j]}','prekryv_pudorysu',c.x,c.y,f'{joint.area:.2f} m² v půdorysu')
    for index,(x,z,u,v,w,d,*_) in enumerate(spec['gardens']):
        f=Polygon([(x+a*u-b*v,z+a*v+b*u) for a,b in
                   [(-w,-d),(w,-d),(w,d),(-w,d)]])
        for j in tree.query(f,predicate='intersects'):
            area=f.intersection(polys[j]).area
            if area>.06:
                add(f'plot-{index}', 'plot_u_budovy',x,z,f'OBB plotu a půdorys {names[j]}, překryv {area:.3f} m²')
    # Path components use 0.25 m snapped endpoints. Edges with blocked
    # interior samples go into the comparison, not into the connected set.
    parent={}
    def find(k):
        parent.setdefault(k,k)
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for edge in data.get('walkEdges',[]):
        if edge['ok']==edge['visited']:
            a,b=(tuple(round(value*4) for value in p) for p in (edge['a'],edge['b']))
            parent[find(a)]=find(b)
    walkers=dict(segments=len(data.get('walkEdges',[])),open=sum(
        edge['ok']==edge['visited'] for edge in data.get('walkEdges',[])),
        components=len({find(k) for k in parent}))
    for mark in data.get('markings',[]):
        if mark.get('removed') or mark.get('missing'):
            continue
        centers=sum(p['type']>=0 and p['clear'] for p in mark['points'])
        if centers<mark['marks']:
            add(mark['id'],'navaznost_znaceni',mark['x'],mark['z'],
                f"{centers}/{mark['marks']} středů na průchozím zpevnění, před interpretací vrstev")
    dynamic=[]
    for group in data['geometry']:
        kind,x,z=group['tag']
        f = np.asarray(group['values']).reshape(-1,3,7)
        tri = f[:,:,:3]
        # Ballast and terrain are below the body and in the test if high enough.
        tri = np.concatenate([tri,boxes(group['modules'])])
        dynamic.append((f'{kind}-{x}-{z}',tri))
    for lod in (0,1):
        packed=[]
        deg=dups=count=0
        for key,tri,rgb in baked(spec,lod):
            area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
            count+=len(tri)
            deg+=int((area<1e-8).sum())
            # 3D key, rotation and winding independent. Shared vertices alone do not count.
            flat=tri[area>=1e-8]
            canonical=np.take_along_axis(flat,np.lexsort(flat.transpose(2,0,1),axis=1)[:,:,None],axis=1)
            duplicates=len(canonical)-len(np.unique(canonical.reshape(-1,9),axis=0))
            if duplicates:
                c=tri.mean(axis=(0,1))
                add(f'dlazdice-{key}-LOD{lod}','duplicitni_trojuhelniky',c[0],c[2],f'{duplicates} stejných ploch','vysoká','P2')
            dups+=duplicates
            packed.append((f'baked-{key}',tri[area>=1e-8]))
        hits,witnesses,tested=train_sweep(dynamic+packed,data['railSamples'],envelopes)
        summary[str(lod)] = dict(triangles=count,degenerate=deg,duplicates=dups,
                                 train_candidate_tests=tested,train_clusters=len(hits))
        for (src,x,z),amount in hits.items():
            a,h,b,s=witnesses[src,x,z]
            add(f'{src}-{x}-{z}-L{lod}','obal_vlaku',a,b,f'Y {h:.3f}, staničení {s:.2f}, {amount} zásahů; konzervativní obal',severity='P1')
    report=dict(summary=summary,findings=findings,sectors=data['sectors'],
                doors=data['gaps'],stationing_frames=len(data['railSamples']),walk_graph=walkers,
                markings=data.get('markings',[]),lamps=len(data['lamps']),
                train_dimensions=[dict(width=round(2*h[2],4),height=round(hi,4),length=round(2*h[0],4))
                                  for lo,hi,h in envelopes])
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    csvpath=out.with_suffix('.csv')
    with csvpath.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['id','type','x','z','detail','confidence','severity','status','image'],lineterminator='\n')
        writer.writeheader()
        writer.writerows(findings)
    print(summary,'findings',len(findings))
    print('types',Counter(f['type'] for f in findings))
    print('doors',data['gaps'])
    print('walk graph',walkers)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    p.add_argument('output',type=Path,help='Audit JSON. CSV is saved beside it.')
    p.add_argument('--probe',type=Path,help='Raw geometry from probe.cjs for this exact HTML')
    a=p.parse_args()
    run(a.html,a.output,a.probe or a.output.with_suffix('.probe.json'))
