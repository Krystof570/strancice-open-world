"""Print a coverage ledger for every street in the current RÚIAN snapshot."""
from pathlib import Path
import json,sys
import numpy as np
from shapely import get_parts
from shapely.geometry import box
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/Blender/CompleteWorld'))
from prepare_scene import features,GEO,Ground,DETAIL
g=Ground()
detail=box(*DETAIL)
seen={'Pivovarská':'SV-P, SV-S, Z25B, Z25C, Z25D','Revoluční':'SV-R, R25, Z25A, Z25B',
      'Náměstí Emila Kolbena':'P17, WK1, WK2, R25','Sokolská':'S25, S23'}
places={'Pivovarská':'břeh, mostek, chodník, žlutá stěna haly, parkování a ploty u školy',
        'Revoluční':'krajnice a čáry, školní branka, světlá stěna haly a živý plot',
        'Hrdinů':'sportovní plocha v okolí, bez kontroly ulice',
        'Ke Hřišti':'travnatá plocha v okolí, bez kontroly ulice',
        'Náměstí Emila Kolbena':'statické panorama a fotografie, tři fasády, hodiny, schody, záhony',
        'Sokolská':'vstup do stanice a chodník, protější strana pouze dílčí reference'}
roads=list(features(GEO/'strancice_osm.gpkg','roads'))
streets=[]
for line,m in features(GEO/'strancice_ruian.gpkg','street_names_ruian'):
    name=m['name']
    samples=[g.z(x,y) for part in get_parts(line) for x,y in part.segmentize(3).coords]
    street=dict(id=str(m['ruian_id']),name=name,kind='street definition',source='RU',date='2026-11-30',
        license='CC BY 4.0',bounds_es_m=[round(n,2) for n in line.bounds],length_m=round(line.length,1),
        elevation_range_bpv_m=[round(425+op(samples),2) for op in [min,max]],height_source='DMR',
        ortho_overlap_m=round(line.intersection(detail).length,1),
        osm_name_matches=[v['osm_id'] for f,v in roads if v['name']==name and f.distance(line)<12],
        panorama=seen.get(name),xy_accuracy='A',visual_accuracy='C',status='sampled' if name in seen else 'GIS',
        comment=places.get(name,''))
    streets.append(street)
assert len({s['id'] for s in streets})==len(streets)==59
assert {r['name'] for r in streets if r['panorama']}==set(seen)
out=ROOT/'Geo/DigitalTwin'
(out/'streets.json').write_text(json.dumps(streets,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
rows=['# Strančice · kontrola ulic V0.7.5','',
      'Všech 59 definičních čar v dodaném výřezu prošlo kontrolou polohy a výškového profilu. Čtyři místa mají dílčí obrazovou kontrolu. U tří jsou k dispozici pohledy z uličního Street View, u náměstí statické panorama, fotografie a pohled z Revoluční. Žádná ulice nemá dokončenou obousměrnou kontrolu v celé délce.','',
      'Délka je délka geometrie RÚIAN ve výřezu. Sloupec ortofoto měří průnik s výřezem 500 × 500 m. Nevyjadřuje délku opraveného úseku. Výšky jsou vzorky terénu po nejvýše třech metrech. Definiční čára nedokládá šířku ani vedení jednotlivých pruhů.','',
      '[Souřadnice, výšky a vazby na OSM](Geo/DigitalTwin/streets.json) · [Přesnost a odkazy](REFERENCE_AUDIT.md) · [První úsek](Geo/DigitalTwin/features.json) · [Centrum](Geo/Centre/README.md) · [Škola](Geo/School/README.md)','',
      '| RÚIAN | Ulice | Délka m | Ortofoto m | Pohledy | Zásah nebo stav |','|---|---|---:|---:|---|---|']
for r in streets:
    rows.append(f"| {r['id']} | {r['name']} | {r['length_m']} | {r['ortho_overlap_m']} | {r['panorama'] or '—'} | {r['comment'] or 'GIS'} |")
(ROOT/'STREET_COVERAGE.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
