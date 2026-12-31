"""Reproducibly build the V086 offline game and surface audit geometry."""
import argparse
from base64 import b64decode
import gzip
import json
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates

from baked import sample_dem, trim
from plan import HERE, TYPES, clear_public_entrances, compile_plan, coverage, encode, subgrade_cells, union

DEFAULT_SOURCE = Path('Saved/Review/Strancice_V085.html')
DEFAULT_GAME = DEFAULT_SOURCE.with_name('Strancice_V086.html')


def read_game(path):
    head, rest = path.read_text().split('const spec=',1)
    spec,end = json.JSONDecoder().raw_decode(rest)
    return spec, head+'const spec=@spec@'+rest[end:]


def grade_anchors(spec, page):
    """Keep the original real lift threshold in the new at-grade surfacing."""
    raw = gzip.decompress(b64decode(page.split('const grid=await unzip("',1)[1].split('"',1)[0]))
    rows = (1216-spec['north'])*2+1
    original = np.frombuffer(raw,'<i2',853*rows).reshape(rows,853).astype(float)/1000
    dem = sample_dem(spec)[0]
    anchors = []
    for *_, x,z in spec['lifts'][:2]:
        goal = map_coordinates(original,[[(z-spec['north'])*2],[(x-630)*2]],order=1)[0]
        if goal<-25:
            continue
        approx = map_coordinates(dem,[[z/2],[x/2]],order=3,prefilter=False)[0]+.146
        anchors.append([round(x,4),round(z,4),round(goal,4),round(approx,4)])
    return anchors


def apply(page, anchors):
    def swap(old,new,count=1):
        nonlocal page
        if page.count(old)!=count:
            raise ValueError(f'Unexpected V085 source ({page.count(old)}): {old[:85]}')
        page = page.replace(old,new)

    def replace_section(start,end,value):
        nonlocal page
        a = page.index(start)
        b = page.index(end,a)
        page = page[:a]+value+page[b:]

    swap('const sections=new Uint16Array(await unzip(spec.paving.raw));', '''const sections=new Uint16Array(await unzip(spec.paving.raw));
const groundCells86=new Uint8Array(await unzip(spec.surface86.cells));''')
    swap('const materials=[22,39,40,25,26,23,27,23,0,41]', 'const materials=[22,39,40,25,26,23,27,23,0,41,43,44,45,46,26,47]')
    swap('0xe3e1d5,0x897a59]', '0xe3e1d5,0x897a59,0x666765,0xb6b0a1,0x9b938a,0xb7a694,0xa0937f,0x8c7d64]')
    overlay = (HERE/'surfaces.js').read_text().replace('@anchors@',json.dumps(anchors,separators=(',',':')))
    replace_section('function pave(m,x,z){','function speedTable(m,side){',overlay+'\n')
    swap('  const k=sections[j]\n  if(k>=8)continue','  const k=pavingCategory(sections[j])\n  if(k>=8)continue')
    swap('  const k=sections[i];\n  if(k>=8)continue;','  const k=pavingCategory(sections[i]);\n  if(k>=8)continue;')
    swap('if(sections[t]>=8)continue','if(pavingCategory(sections[t])>=8)continue')
    swap('    const offset=(u,v)=>{\n     const level=k<5?roadTop+cushion(u,v):k===7?.139:roadTop+kerb(u,v);\n     return roadBase(u,v)+deckLift(u,v)+level-earth(u,v)+.016;\n    };\n    if(patch.length>=3)drape(m,patch,offset,0xeae8dc);',
         '    if(patch.length>=3)surfaceDrape86(m,patch,k,0xeae8dc,0,.012);')
    swap(' return core(x,z)?originalGround(x,z):earth(x,z,1009)\n }\n const y=roadBase(x,z)+deckLift(x,z)\n if(kind<5)return y+roadTop+cushion(x,z)\n if(kind===7)return y+.139\n return y+roadTop+kerb(x,z)',
         ' return core(x,z)?originalGround(x,z):groundY86(x,z)\n }\n return surfaceY86(x,z,kind)')
    swap(' const t=clamp(d/1.26,0,1)', ''' for(const [a,b,r] of rampPoints86){
  if(Math.abs(x-a)<r+1.26&&Math.abs(z-b)<r+1.26)d=Math.min(d,Math.hypot(x-a,z-b)-r);
 }
 const t=clamp(d/1.26,0,1)''')
    swap('function kerb(x,z){', '''// Entrance and crossing locations from the marked plan. Heights follow DMR.
const rampPoints86=[[901.7,895.1,1.45],[941.5,884.3,1.55],[931.6,839.4,1.32],
 [684.3,1109.2,1.35],[714.0,1098.6,1.45],[747.1,1111.7,1.6],[751.3,983.0,1.1],
 [796.4,937.2,1.14],[923.1,962.7,1.29],[879.7,904.6,1.19]];
function kerb(x,z){''')
    swap(' const p=(a,b)=>[a,earth(a,b,1009),b]', ''' function patch(a,b,shade,lower){
  const touched=groundHas86(a-1,b-1)||groundHas86(a+2,b-1)||groundHas86(a+2,b+2)||groundHas86(a-1,b+2)
    ||groundHas86(a-1,b)||groundHas86(a+2,b)||groundHas86(a+2,b+1)||groundHas86(a-1,b+1)
    ||groundHas86(a,b-1)||groundHas86(a+1,b-1)||groundHas86(a,b+2)||groundHas86(a+1,b+2)
    ||groundHas86(a,b)||groundHas86(a+1,b)||groundHas86(a,b+1)||groundHas86(a+1,b+1);
  const size=touched?1:2;
  for(let i=a;i<a+2;i+=size)for(let j=b;j<b+2;j+=size){
   const p=(x,z)=>[x,(touched?groundNode86(x,z):earth(x,z,1009))-lower(x,z),z];
   m.quad(p(i,j),p(i,j+size),p(i+size,j+size),p(i+size,j),shade,1);
  }
 }''')
    swap('    const q=(x,z)=>[x,earth(x,z,1009)-.071*clamp(Math.min(x-630,1056-x,z-734,1216-z)*.5,0,1),z]\n    m.quad(q(a,b),q(a,b+2),q(a+2,b+2),q(a+2,b),color,1)',
         '    patch(a,b,color,(x,z)=>.071*clamp(Math.min(x-630,1056-x,z-734,1216-z)*.5,0,1));')
    swap('  m.quad(p(a,b),p(a,b+2),p(a+2,b+2),p(a+2,b),color,1)', '  patch(a,b,color,()=>0);')
    swap('function shrub(m,x,z,r,k){','''function shrub(m,x,z,r,k){
 if(overlapsPaving(x,z,1,0,.75*r,.65*r))return;''')
    swap('points.forEach(([x,y,z],i)=>spray84(m,x,y,z,.27+.21*Math.abs(Math.sin(i*37+x)),i))',
         'points.forEach(([x,y,z],i)=>{if(y>=height(x,z)+1||!overlapsPaving(x,z,1,0,.10,.10))spray84(m,x,y,z,.27+.21*Math.abs(Math.sin(i*37+x)),i)})')
    swap(' }else if(kind==29.||kind==26.){',(HERE/'materials.glsl').read_text()+' }else if(kind==29.||kind==26.){')
    swap('material!=39.&&material!=40.)return 0.;','material!=39.&&material!=40.&&material!=43.&&material!=44.&&material!=45.&&material!=46.)return 0.;')
    swap('base*=1.-.39*fissure','base*=1.-.15*fissure')
    return page.replace('0.8.5','0.8.6')


def vector_map(spec, plans, records, gains):
    layers = {}
    for kind in sorted(TYPES):
        patches = [geom for rows in plans.values() if (geom:=rows.get(kind)) is not None]
        if kind == 16:
            patches = [sh.Polygon(ring) for ring in spec['rail83']['platform'].values()]
        if kind == 17:
            patches = [geometry for row,geometry in records if row['kind']==17]
        if patches:
            g = sh.simplify(union(patches),.043,preserve_topology=True)
            layers[str(kind)] = sh.geometry.mapping(g)
    features = []
    for row,g in records:
        info = {k:v for k,v in row.items() if k not in ('ring','holes')}
        info['newArea'] = round(gains[row['id']],2)
        features.append({'properties':info,'geometry':sh.geometry.mapping(g)})
    return {'layers':layers,'types':TYPES,'features':features}


def build(inp,out,model):
    spec,page = read_game(inp)
    anchors = grade_anchors(spec,page)
    plans,records,gains,stats = compile_plan(spec)
    stats['cleared_entrance_panels'] = clear_public_entrances(spec,records)
    cover = coverage(plans)
    cells = subgrade_cells(cover)
    stats['ground_cells'] = int(cells.sum())
    print('Plan',stats,flush=True)
    stats['baked'] = trim(spec,cover)
    print('Baked',stats['baked'],flush=True)
    spec['surface86'] = {'cells':encode(cells.tobytes()),'removedPanels':stats['cleared_entrance_panels']}
    page = apply(page,anchors)
    model.parent.mkdir(parents=True,exist_ok=True)
    model.write_text(json.dumps({**vector_map(spec,plans,records,gains),'stats':stats},ensure_ascii=False,separators=(',',':')))
    tmp=out.with_suffix('.partial')
    tmp.write_text(page.replace('@spec@',json.dumps(spec,ensure_ascii=False,separators=(',',':'))))
    tmp.replace(out)
    print(out,out.stat().st_size,flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=DEFAULT_SOURCE)
    p.add_argument('--output',type=Path,default=DEFAULT_GAME)
    p.add_argument('--model',type=Path,default=Path('Saved/Review/surface086.json'))
    args = p.parse_args()
    build(args.source,args.output,args.model)
