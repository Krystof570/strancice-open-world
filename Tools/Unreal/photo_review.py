"""Validate interchange offline. Optionally populate only the isolated review level."""
from pathlib import Path
from hashlib import sha256
from math import isfinite
import sys,json,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ART=ROOT/'Saved/Photo/Models'
LEVEL='/Game/Strancice/Maps/L_Strancice_Photo_Review'
GROUPS={'Bridge','Lifts','Stairs','Shelters','Civic','CivicShell','CivicPavers','Corner','NorthFront','Junction','Well','ParkTrees','Factory','Play'}

def prepare(folder=ART):
    report=json.loads((folder/'exports.json').read_text(encoding='utf8'))
    if report['origin_en_bpv_m']!=[475997,5533933,425]:raise ValueError('origin')
    files={}
    for row in report['files']:
        name=row['file']
        if not re.fullmatch(r'SM_PR76_[A-Za-z]+\.(fbx|glb)',name) or name in files:raise ValueError(name)
        path=folder/name
        if row['group'] not in GROUPS or path.stem!='SM_PR76_'+row['group']:raise ValueError(name)
        blob=path.read_bytes()
        if sha256(blob).hexdigest()!=row['sha256'] or len(blob)!=row['bytes']:raise ValueError(name)
        if row['collision'] or not 0<=row['max_error_m']<.001 or row['triangles']<=0:raise ValueError(name)
        if not row['materials'] or any(k not in report['swatches'] or not re.fullmatch('[A-Za-z0-9_]+',k)
                                      for k in row['materials']):raise ValueError(name)
        x,y,z=row['anchor_cm']
        if not (80000<x<103000 and 74000<y<110000 and abs(z)<5000):raise ValueError(name)
        if not all(isfinite(x) for v in row['blender_bounds_m'] for x in v):raise ValueError(name)
        files[name]=row
    for key in GROUPS:
        f,g=[files['SM_PR76_'+key+ext] for ext in ('.fbx','.glb')]
        if any(f[k]!=g[k]for k in ('anchor_cm','materials','triangles','blender_bounds_m')):raise ValueError(key)
    return [dict(v,layer='PhotoReview') for k,v in files.items() if k.endswith('.fbx')],report['swatches']

def place():
    import unreal
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split('.')[0]!=LEVEL:
        raise RuntimeError(f'Open a separate empty review level at {LEVEL}')
    rows,colors=prepare()
    sys.path.insert(0,str(HERE))
    from import_complete_world import static_mesh,Palette,GeneratedActors,TAG
    palette=Palette(ART,{},colors,root='/Game/Strancice/PhotoReview/Materials',mapped={})
    actors=GeneratedActors()
    for r in rows:
        mesh=static_mesh(ART/r['file'],r,palette)
        actor=actors.upsert('PhotoReview_'+r['group'],unreal.StaticMeshActor,r['anchor_cm'])
        comp=actor.static_mesh_component
        comp.modify()
        comp.set_static_mesh(mesh)
        comp.set_collision_profile_name('NoCollision')
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        actor.set_editor_property('tags',[TAG,'V076_PhotoReview'])
    unreal.log(f'{len(rows)} visual assemblies. Level not saved.')

if __name__=='__main__':
    if 'unreal' in sys.modules:place()
    else:
        rows,colors=prepare()
        print('OFFLINE',len(rows),'pairs',len(colors),'swatches',sum(r['triangles']for r in rows),'triangles')
