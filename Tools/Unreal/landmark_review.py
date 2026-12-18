"""Validate Centre and School offline. In Unreal place them only on a separate review level."""
from pathlib import Path
import sys
import json
from hashlib import sha256
from collections import defaultdict
from math import isfinite
import re

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from digital_twin_preview import ART, CELL_CM, vector, plan as base_plan

LEVEL='/Game/Strancice/Maps/L_Strancice_Landmarks_Review'
REPLACEMENTS={'Jih':'26715031','Vychod':'26715023','Sever':'27498506',
              'Stanice':'14544679','Skola':'14545942'}
EXPECTED={'Centre':dict(Jih=3,Vychod=2,Sever=1,Stanice=1,Plochy=2,Lavicky=1,Sokolska=1,Zahony=1),
          'School':dict(Skola=2,Vstup=1,Pivovarska=1)}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def prepare(lod=1,source=ART):
    base=read(source/'exports.json')
    _,models,_=base_plan(base,lod,source)
    meshes={}
    seen=set()
    cells=defaultdict(list)
    palettes={}
    for area,sizes in EXPECTED.items():
        folder=source/area
        data=read(folder/'exports.json')
        if any(data[k]!=base[k] for k in ['origin_en_bpv_m','ue_axis','variant']):
            raise ValueError(f'Origin or unit mismatch on {area}')
        if len(data['instances'])!=dict(Centre=271,School=133)[area]:
            raise ValueError(f'Incomplete foliage in {area}')
        palettes[area]=data['swatches']
        pairs=defaultdict(dict)
        anchors={}
        for row in data['files']:
            part=row['part']
            name=row['group']
            file=row['file']
            ext=Path(file).suffix
            prefix='CTR' if area=='Centre' else 'SCH'
            stem=f'{prefix}_{name}_{part:02d}'
            if (name not in sizes or not 0<=part<sizes[name] or ext not in ('.glb','.fbx')
                    or file!=stem+ext or ext in pairs[stem]):
                raise ValueError(f'Unknown or duplicate mesh {file}')
            key=REPLACEMENTS.get(name)
            if (row['ruian']!=key or row['mode']!=('replace_visual' if key else 'add_visual')
                    or row['collision'] is not False):
                raise ValueError(f'Unexpected replacement or collision on {file}')
            anchor=vector(row['anchor_cm'],'anchor')
            if anchors.setdefault(name,anchor)!=anchor or not (0<anchor[0]<201600 and 0<anchor[1]<201600):
                raise ValueError(f'Invalid anchor {file}')
            bounds=row['blender_bounds_m']
            lo,hi=[vector(v,'bounds') for v in bounds]
            if any(a>b or b-a>250 for a,b in zip(lo,hi)):
                raise ValueError(f'Unexpected local bounds {file}')
            if (row['triangles']<=0 or not row['materials'] or any(
                k not in palettes[area] or not re.fullmatch(r'[A-Za-z0-9_]+',k) for k in row['materials'])):
                raise ValueError(f'Missing geometry or material {file}')
            content=(folder/file).read_bytes()
            if len(content)!=row['bytes'] or sha256(content).hexdigest()!=row['sha256']:
                raise ValueError(f'Corrupt review file {file}')
            pairs[stem][ext]=row
        if len(pairs)!=sum(sizes.values()):raise ValueError(f'Missing parts in {area}')
        for stem,both in pairs.items():
            if set(both)!={'.fbx','.glb'}:raise ValueError(f'Missing format for {stem}')
            f,g=both['.fbx'],both['.glb']
            if any(f[k]!=g[k]for k in ['triangles','materials','anchor_cm','blender_bounds_m']):
                raise ValueError(f'Inconsistent exports for {stem}')
            meshes[stem]=dict(f,area=area,layer='LandmarksReview')
        for r in data['instances']:
            point=vector(r['point_cm'],'placement')
            pos=point[:2]
            scale=vector(r['scale'],'scale')
            if (r['id'] in seen or r['model'] not in models or min(scale)<=0
                or not isfinite(r['yaw']) or min(pos)<0 or max(pos)>201600):
                raise ValueError(f'Invalid instance {r["id"]}')
            seen.add(r['id'])
            cell=(r['model'],int(pos[0]//CELL_CM),int(pos[1]//CELL_CM))
            cells[cell].append((point,r['yaw'],scale))
    return meshes,models,cells,palettes,base['swatches']

def place_review(lod=1):
    """Run from Unreal Python in an open, dedicated review map. Never edit the game map."""
    import unreal
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split('.')[0]!=LEVEL:
        raise RuntimeError(f'Open a separate empty review level at {LEVEL} before importing')
    meshes,models,cells,palettes,plants=prepare(lod)
    from import_complete_world import static_mesh,Palette,GeneratedActors,TAG
    from strancice_materials import save_asset
    actors=GeneratedActors()
    def palette(area,swatches):
        return Palette(ART,{},swatches,root='/Game/Strancice/LandmarksReview/Materials/'+area,mapped={})
    colors={area:palette(area,swatches) for area,swatches in palettes.items()}
    plant_palette=palette('Vegetation',plants)
    for slot in ('DT_Reed','DT_Dry'):
        mat=plant_palette.material(slot)
        if not mat.get_editor_property('two_sided'):
            mat.set_editor_property('two_sided',True)
            unreal.MaterialEditingLibrary.recompile_material(mat)
            save_asset(mat)
    # No automatic level save, no stale actor deletion, no terrain or collider replacement.
    geometry={n:static_mesh(ART/r['area']/r['file'],r,colors[r['area']]) for n,r in meshes.items()}
    vegetation={n:static_mesh(ART/r['file'],dict(r,layer='LandmarksReview'),plant_palette)
                for n,r in models.items()}
    for name,r in meshes.items():
        actor=actors.upsert('Review_'+name,unreal.StaticMeshActor,r['anchor_cm'])
        comp=actor.static_mesh_component
        comp.modify()
        comp.set_static_mesh(geometry[name])
        comp.set_collision_profile_name('NoCollision')
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        tags=[TAG,'V075_LandmarksReview']
        if r['ruian']:tags.append('RUIAN_'+r['ruian'])
        actor.set_editor_property('tags',tags)
    for (model,x,y),items in sorted(cells.items()):
        origin=(x*CELL_CM,y*CELL_CM,0)
        actor=actors.upsert(f'Review_{model}_{x}_{y}',unreal.StranciceFoliageCell,origin)
        transforms=[unreal.Transform(location=unreal.Vector(*(a-b for a,b in zip(point,origin))),
                        rotation=unreal.Rotator(yaw=yaw),scale=unreal.Vector(*scale))for point,yaw,scale in items]
        if actor.configure(vegetation[model],transforms)!=len(items):
            raise RuntimeError(f'Incomplete group {model} in {x}/{y}')
        actor.set_editor_property('tags',[TAG,'V075_LandmarksReview'])
    unreal.log(f'Review only. {len(meshes)} static pieces, {len(cells)} plant groups. Level not saved.')

if __name__=='__main__':
    if 'unreal' in sys.modules:
        place_review()
    else:
        for lod in (0,1):
            meshes,models,cells,_,_=prepare(lod)
            print('LOD',lod,len(meshes),'static',sum(r['triangles']for r in meshes.values()),'triangles',
                  len(models),'models',len(cells),'cells',sum(map(len,cells.values())),'instances')

