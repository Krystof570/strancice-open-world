"""Read the actual offline HTML. Verify view bounds, accessibility and gate/fence regressions."""
import ast,sys
import base64
import gzip
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.ndimage import label

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'Geo/School'
PATH=ROOT/'Saved/Review/Strancice_3D_prochazka.html'

photo='--photo' in sys.argv
if photo:
    DATA=ROOT/'Geo/Photo'
    PATH=PATH.with_name('Strancice_V076_prochazka.html')

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def verify():
    html=PATH.read_text(encoding='utf8')
    manifest=read(DATA/'walk.json')
    spec=json.loads(html.split('const spec=',1)[1].split(';',1)[0])
    places=ast.literal_eval(html.split('const places=',1)[1].split(';',1)[0])
    assert len(places)==len(set(p[0] for p in places))==10
    assert PATH.stat().st_size==manifest['html_bytes']
    geometry,grid=[gzip.decompress(base64.b64decode(b.split("'")[0],validate=True))
                   for b in html.split("unzip('")[1:]]
    assert sha256(geometry).hexdigest()==manifest['geometry_sha256']
    assert sha256(grid).hexdigest()==manifest['grid_sha256']
    assert len(spec['tiles'])==manifest['tiles']
    north=spec.get('north',804)
    depth=1216-north
    vertices=np.frombuffer(geometry,dtype=np.uint8).reshape((-1,10))
    assert len(vertices)==3*manifest['triangles']==3*spec['triangles']
    end=0
    for ex,h,s,radius,start,count in spec['tiles']:
        assert start==end and count>0 and count%3==0
        end=start+count
        coords=np.ascontiguousarray(vertices[start:end,:6]).view('<u2')/[128,512,128]+[600,-45,spec.get('bias',770)]
        assert np.linalg.norm(coords-[ex,h,s],axis=1).max()<=radius
    assert end==len(vertices)
    mask=spec['barrier_grid']
    rate=mask['per_m']
    surface=np.frombuffer(grid,dtype='<i2',count=(2*depth+1)*853).reshape(2*depth+1,853)
    blocked=np.frombuffer(grid,dtype='u1',offset=surface.nbytes).reshape(mask['height'],mask['width'])
    assert rate==8 and mask==manifest['barrier_grid']
    assert surface[24:-24,22:831].min()>-30000

    def cells(points):
        col,row=np.floor((np.asarray(points)-[630,north])*rate+.5).astype(int).T
        assert (col>=0).all() and (row>=0).all() and (col<blocked.shape[1]).all() and (row<blocked.shape[0]).all()
        return row,col

    # Only use cardinal neighbors in the permitted area, so diagonals do not jump across fences.
    visible=blocked==0
    visible[:12*rate+1,:]=False
    visible[(depth-12)*rate:,:]=False
    visible[:,:11*rate+1]=False
    visible[:,415*rate:]=False
    labels,_=label(visible)
    region=labels[cells([p[1:3] for p in places])]
    assert region[0]>0 and np.all(region==region[0]),region
    if photo:
        plan=read(DATA/'plan.json')
        extra=ast.literal_eval(html.split('const extraPlaces=',1)[1].split(';',1)[0].replace('null','None'))
        assert len(extra)==7
        pts=np.linspace(*plan['passage'],151)
        assert not blocked[cells(pts)].any()
        assert blocked[cells(plan['well'])]
        entrances=[p[1:3] for p in extra[1:]]+[plan['routes'][key][idx] for key,idx in
                   [('196689677',-1),('367956649',0),('375916696',-1),('375916699',-1)]]
        park=np.mean(plan['north']['156615894'],axis=0)
        assert labels[cells(park)]==region[0]
        assert (labels[cells(entrances)]==region[0]).all(),labels[cells(entrances)]
    plan=read(ROOT/'Geo/School/plan.json')
    # Both sides of the open gate and the full approach must stay clear of furniture.
    def local(u,v):
        return np.stack(np.broadcast_arrays(u,v),axis=-1)@plan['basis']+plan['origin']
    v=np.linspace(-7.3,32,787)
    for u in (-3.43,-2.83,-2.23):
        assert not blocked[cells(local(u,v))].any(),u
    for u in (-6.,-4.,-1.7,0.,4.):
        assert blocked[cells(local(u,-3.09-.111*u))],u
    school=next(p for p in places if p[0]=='Škola od Revoluční')
    start=np.array(school[1:3])
    travel=np.array(school[3:5])-start
    path=start+np.linspace(0,40,801)[:,None]*travel/np.linalg.norm(travel)
    assert not blocked[cells(path)].any()
    assert ((path[-1]-plan['origin'])@np.array(plan['basis']).T)[1]>30
    deck=np.array(read(ROOT/'Saved/V075/plan.json')['deck']['centre'])[:,:2]
    bridge=np.linspace(deck[0],deck[-1],151)
    assert not blocked[cells(bridge)].any()
    assert blocked[cells(local(8,10))] # hall interior
    assert blocked[cells(np.array([810.,1145.]))] # pond
    result=dict(connected_starts=len(region),tile_spheres=len(spec['tiles']),gate_samples=3*len(v),
                blocked_fence_probes=5,straight_school_m=40,bridge_centre_samples=len(bridge),
                grid_sha256=manifest['grid_sha256'])
    if photo:result.update(passage_samples=151,extra_ground_starts=6,connected_stair_ends=4)
    (DATA/'walk_check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('WALK CHECK',result)

if __name__=='__main__':
    verify()
