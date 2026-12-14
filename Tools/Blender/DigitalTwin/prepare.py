"""Plan reversible V0.7.5 art from the checked-in OSM/ČÚZK snapshot (east, south, height)."""
import json
from pathlib import Path
import math
import sys
import random
import numpy as np
from PIL import Image
from shapely import contains_xy, get_parts, make_valid, constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union, substring, linemerge
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Tools/Blender/CompleteWorld'))
from prepare_scene import Ground, GEO, features, roads, WideRoadGrid, ORIGIN, DETAIL
from prepare_world import width

ART = ROOT / 'Geo/DigitalTwin'
TEMP = ROOT / 'Saved/V075'
OSM = GEO / 'strancice_osm.gpkg'
RUIAN = GEO / 'strancice_ruian.gpkg'
rng = random.Random(755)
g = Ground()
assert tuple(ORIGIN) == (475997, 5533933, 425)
data = dict(origin_en_bpv_m=ORIGIN, horizontal_epsg=25833, vertical_epsg=8357, point_order='E+, S+, H+ metres',
            water=[], grounds=[], borders=[], hedges=[], foliage=[], walks=[], markings=[], roofs={}, streams=[])
evidence = []
def record(key, kind, geom, src, grade, note):
    evidence.append(dict(id=key, kind=kind, point_es_m=[round(v,3) for v in geom.centroid.coords[0]],
                         bounds_es_m=[round(v,3) for v in geom.bounds], source=src, precision=grade,
                         status='visual', notes=note))

def save(path, obj, indent=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=indent)+'\n', encoding='utf8')

def vector(p, z=None):
    x,y=p
    return [round(float(x),6),round(float(y),6),round(g.z(x,y) if z is None else float(z),6)]

def triangles(shape):
    for p in get_parts(constrained_delaunay_triangles(shape)):
        if p.area > 1e-8:
            yield list(orient(p, sign=-1).exterior.coords)[:3]

# Use exactly the diagonals and tile indexing of CompleteWorld, including the detail boundary.
def tile_starts(axis, a, b):
    cuts = [0, int(axis.searchsorted(a)), int(axis.searchsorted(b)), len(axis)-1]
    return [i for start,end in zip(cuts,cuts[1:]) for i in range(start,end,128)]
X, Y = tile_starts(g.x,653,1153), tile_starts(g.y,793,1293)

def cells(shape):
    x1,y1,x2,y2 = shape.bounds
    for j in range(max(0,g.y.searchsorted(y1)-1),min(len(g.y)-1,g.y.searchsorted(y2))):
        y,b=g.y[j:j+2]
        j0=max(v for v in Y if v<=j)
        for i in range(max(0,g.x.searchsorted(x1)-1),min(len(g.x)-1,g.x.searchsorted(x2))):
            x,r=g.x[i:i+2]
            i0=max(v for v in X if v<=i)
            end=min([v for v in X if v>i0] or [len(g.x)-1])
            for half,corners in enumerate([[(x,y),(r,b),(r,y)],[(x,y),(x,b),(r,b)]]):
                cell=Polygon(corners)
                if cell.intersects(shape):
                    yield f'DMR_{i0:03d}_{j0:03d}',int(((j-j0)*(end-i0)+i-i0)*2+half),cell

def drape(p,lift):
    return [[vector(xy, g.z(*xy)+lift) for xy in tri]
            for _,_,cell in cells(p) for tri in triangles(cell.intersection(p))]

def clipped_water():
    # Keep the V0.4.3 water XY and Z. Clip only intersected triangles, rejoin their dry edges,
    # and connect a shallow visual bed to a continuous rim. No depth survey is implied.
    for multi,m in features(OSM,'water_areas'):
        poly,=multi.geoms
        key=m['osm_way_id']
        level=float(np.median([g.z(x,y) for x,y in poly.segmentize(3).exterior.coords]))+.05
        cuts=[]; banks=[]; area=0; perimeter=0
        for tile,idx,cell in cells(poly):
            wet=cell.intersection(poly)
            if wet.area<1e-9: continue
            area+=wet.area
            def dry(v):
                h=g.z(*v)
                return vector(v,max(level+.055,h) if poly.boundary.distance(Point(v))<1e-6 else h)
            pieces=[[dry(v) for v in tri] for tri in triangles(cell.difference(poly))]
            base=[[vector(v,level-.24) for v in tri] for tri in triangles(wet)]
            cuts.append([tile,idx,pieces,base])
            for line in get_parts(cell.intersection(poly.boundary)):
                if line.geom_type!='LineString': continue
                perimeter+=line.length
                coords=list(line.coords)
                for a,b in zip(coords,coords[1:]):
                    banks.append([dry(a),dry(b)])
        assert abs(area-poly.area)<.001 and abs(perimeter-poly.length)<.001
        data['water'].append(dict(id=key,level=level,area_m2=round(area,3),banks=banks,cuts=cuts))
        record(key,'water',poly,['OSM','DMR'],'B','OSM polygon, inherited median shoreline elevation. Bed and rim C.')
        if key=='50950949':
            # Narrow clumps only on the shoreline, variable gaps and lengths.
            for d in np.arange(0,poly.length,.56):
                q=poly.exterior.interpolate(d)
                if (q.y>1147 or q.x<798 or q.y<1115) and math.sin(d*.52)+rng.random()>.12:
                    data['foliage'].append(['Sedge',vector(q.coords[0],level-.045),round(rng.uniform(.65,1.3),3)])
            record('sedge-'+key,'bank vegetation',poly,['OSM','ORT','SV-P'],'C','Individual plants estimated.')

structures=[(make_valid(poly),str(m['ruian_id'])) for poly,m in features(RUIAN,'buildings_ruian')]
buildings=unary_union([p for p,_ in structures])
waters=unary_union([p for p,_ in features(OSM,'water_areas')])
grid=WideRoadGrid(g)
lines, closed=roads.lines_for(grid)
surfaces=roads.surfaces(grid, lines, closed, buildings)
network=unary_union([surfaces[k] for k in ('Asphalt','Walk','Setts','Track','Ballast','Curb')])
roads_by_id={m['osm_id']:f.geoms[0] for f,m in features(OSM,'roads')}
entrances=unary_union([Point(a['ue_cm'][0]/100,a['ue_cm'][1]/100).buffer(1.6)
                       for a in json.loads((ROOT/'Geo/RealLocations/anchors.json').read_text(encoding="utf-8"))['anchors']
                       if a['kind']=='entrance'])
exclude=unary_union([buildings.buffer(.20),network.buffer(.15),waters.buffer(.35),entrances])
def frontage(key,line,style,source,clear=.32,hedge_side=0):
    # Clip each panel at the obstacle mask, without bridging the resulting gaps.
    blocked=exclude.buffer(clear)
    for i,part in enumerate(get_parts(line.difference(blocked))):
        if part.length<2.1: continue
        coords=list(part.segmentize(2.15).coords)
        data['borders'].append(dict(id=key+'-'+str(i),style=style,points=[vector(pt) for pt in coords]))
        assert not part.intersects(exclude)
        record(key+'-'+str(i),style,part,source,'C','Panel shape, height and setbacks estimated. Not a parcel boundary.')
        if hedge_side:
            offset=part.offset_curve(.83*hedge_side)
            for section in get_parts(offset.difference(blocked)):
                if section.length<1.6: continue
                data['hedges'].append([vector(section.interpolate(s).coords[0]) for s in np.arange(.18,section.length,.66)])

def linear(line,step=.75):
    return [vector(p) for p in line.segmentize(step).coords]

def streets():
    global exclude
    a,span,b=[roads_by_id[k] for k in ('38280844','706995355','706995354')]
    assert a.coords[-1]==span.coords[0] and span.coords[-1]==b.coords[0]
    route=linemerge([a,span,b])
    # The deck ends overlap the existing round asphalt caps only at the approaches.
    deck=span.buffer(1.85,cap_style='flat').difference(surfaces['Asphalt'].buffer(-.035))
    assert not deck.intersects(buildings) and not deck.intersects(waters)
    data['deck']=dict(centre=linear(span,.25), length_m=span.length, tris=drape(deck,.155))
    record('706995355','visual road link',span,['OSM','DMR','ORT'],'B','3.7 m default width. No bridge survey. Keep UE blockers.')
    walk=substring(route,8,route.length-7).offset_curve(2.69,join_style='round')
    pavement=walk.buffer(.79,cap_style='flat').difference(network.buffer(.015)).difference(buildings.buffer(.06))
    data['walks'].append(dict(id='Pivovarska',tris=drape(pavement,.224),area_m2=round(pavement.area,2)))
    exclude=unary_union([exclude,pavement.buffer(.08),deck])
    record('walk-P','paving',pavement,['ORT','OSM','SV-P','SV-S'],'C','Approximate landward walk including parking apron.')
    # New curbs and paint stay clear of crossings at the junctions.
    rev=roads_by_id['122861819']
    for name,p,dist,side in [('Pivovarska',substring(route,75,route.length-7),1.96,1),
                             ('RevolucniN',substring(rev,16,92),3.18,-1),('RevolucniS',substring(rev,16,92),3.18,1)]:
        edge=p.offset_curve(dist*side)
        for seg in get_parts(edge.difference(buildings.buffer(.3))):
            data['markings'].append(['kerb',linear(seg,.55)])
        record('curb-'+name,'kerb',edge,['OSM','ORT','SV-P' if side==1 and name=='Pivovarska' else 'SV-R'],'C','Section and crossfall approximate.')
        if name.startswith('Rev'):
            data['markings'].append(['paint',linear(p.offset_curve(2.84*side),.4)])
    # Fill the residual grass gaps between the mapped parallel sidewalks and the asphalt.
    strip=substring(rev,15,93).buffer(4.09,cap_style='flat').difference(network.buffer(.015)).difference(buildings.buffer(.22))
    data['walks'].append(dict(id='Revolucni',tris=drape(strip,.198),area_m2=round(strip.area,2)))
    exclude=unary_union([exclude,strip])
    record('walk-R','verge paving',strip,['OSM','ORT','SV-R'],'C','Connect mapped walks to road edges.')
    data['rev_axis']=linear(rev)
    for i in range(16):
        p=substring(a,14+i*2.7,14+i*2.7+.05)
        pts=[p.offset_curve(d).coords[0] for d in (2.12,5.2)]
        if surfaces['Asphalt'].covers(LineString(pts)):
            data['markings'].append(['bay',linear(LineString(pts),.38)])
    record('parking-S','bay markings',a,['OSM','ORT','SV-S'],'C','Spacing is illustrative.')
    for side,sections in [(-1,[(17,29,'Wall'),(33,46,'Mesh'),(51,72,'Mesh'),(77,94,'Timber')]),
                          (1,[(15,33,'Timber'),(38,51,'Timber'),(56,74,'Wall'),(80,94,'Mesh')])]:
        for start,end,style in sections:
            line=substring(rev,start,end).offset_curve(side*(5.68 if side<0 else 6.28))
            frontage(f'rev-{side}-{start}',line,style,['OSM','ORT','SV-R'],.20,side if style=='Mesh' else 0)
    frontage('school',substring(a,13,67).offset_curve(6.42),'Mesh',['OSM','ORT','SV-S'],.20,1)
    frontage('pond-east',LineString([(822,1106),(835,1114),(850.6,1132.8),(847.5,1144.7)]),'Timber',['OSM','ORT','SV-P'])
    for start,end in [(86,102),(115,135),(141,156),(161,179),(187,198)]:
        frontage('P-'+str(start),substring(route,start,end).offset_curve(4.48),'Timber' if start%2 else 'Mesh',['OSM','ORT','SV-P'],.18,1)
    data['road_span']=linear(route,.5)
    data['furniture']=[]
    for typ,axis,d,offset in [('Seat',route,141,4.35),('Bin',route,143.0,4.35),('Pole',route,130,-2.36),
            ('Pole',route,168,-2.55),('Bin',a,67,6.35),('Pole',a,57,6.25),('Pole',rev,71,-5.1)]:
        q=axis.interpolate(d)
        delta=np.array(axis.interpolate(d+.1).coords[0])-np.array(q.coords[0])
        delta/=np.linalg.norm(delta)
        p=Point(np.array(q.coords[0])+np.array([-delta[1],delta[0]])*offset)
        if exclude.intersects(p.buffer(.32)):continue
        data['furniture'].append([typ,vector(p.coords[0]),list(delta)])
        record('detail-'+typ+str(d),typ,p,['OSM','ORT','SV-P' if axis!=rev else 'SV-R'],'C','Approximate accessory, no collision.')
    record('14545942-NE','school colour accents',Point(741,1135),['RU','SV-S'],'C','RÚIAN wall, inferred height and colour.')

def sports():
    for geom,m in features(OSM,'landcover'):
        if m['leisure'] not in ('pitch','playground'): continue
        p=geom.geoms[0]; key=m['osm_way_id']
        playable=p.buffer(-.15).difference(exclude)
        if playable.is_empty: continue
        rect=p.minimum_rotated_rectangle
        cs=np.array(rect.exterior.coords)
        vecs=np.diff(cs,axis=0)
        lengths=np.linalg.norm(vecs,axis=1)
        u=vecs[np.argmax(lengths)]/lengths.max()
        v=np.array([-u[1],u[0]])
        c=np.array(p.centroid.coords[0])
        def pt(i,j):return c+u*i+v*j
        x,y=lengths.max()/2-1.10,lengths.min()/2-1.10
        style={'180241608':'GrassCourt','180241611':'SchoolCourt','156615895':'RedCourt',
               '180241610':'Clay','156615894':'Play','1547829265':'GreenPlay'}[key]
        item=dict(id=key,style=style,surface=drape(playable,.038),lines=[],goals=[],play=[])
        record(key,style,p,['OSM','DMR']+({'180241611':['ORT'],'156615895':['HR']}.get(key,[])),'B',
               'Mapped boundary. Surface, equipment, lines and fences C.')
        if m['leisure']=='pitch':
            outer=LineString([pt(i,j) for i,j in [(-x,-y),(x,-y),(x,y),(-x,y),(-x,-y)]])
            paint=[outer,LineString([pt(0,-y),pt(0,y)])]
            if style=='GrassCourt':
                paint.append(Point(c).buffer(8.7).boundary)
                for sign in [-1,1]:
                    for dep,w in [(14,18),(5,8)]:
                        paint.append(LineString([pt(sign*(x-a),b) for a,b in [(0,-w),(dep,-w),(dep,w),(0,w)]]))
                    paint.append(Point(pt(sign*(x-10),0)).buffer(.1).exterior)
            if style=='SchoolCourt':
                for sign in [-1,1]:
                    paint.append(LineString([pt(sign*x-4*sign,-y),pt(sign*x-4*sign,y)]))
            item['lines']=drape(unary_union(paint).buffer(.052).intersection(playable),.052)
            if style in ('SchoolCourt','GrassCourt','RedCourt'):
                for sign in [-1,1]:
                    w=3.66 if style=='GrassCourt' else 1.5
                    axis=LineString([pt(sign*x,-w),pt(sign*x,w)])
                    if playable.covers(axis.buffer(.65)):
                        item['goals'].append([vector(pt(sign*x,0)),list(sign*u),w])
            if style!='GrassCourt':
                for side in (-1,1):
                    edge=LineString([pt(x*side+side*.8,j) for j in [-y-.4,y+.4]])
                    frontage('court-'+key+'-'+str(side),edge,'HighMesh',['OSM','DMR'],.15)
        else:
            for i,j,typ,r in [(-2.7,0,'Swing',1.8),(2.3,-.25,'Sand',1.58),(0,2.4,'Seat',1.0)]:
                q=Point(pt(i,j))
                if playable.covers(q.buffer(r)): item['play'].append([typ,vector(q.coords[0]),list(u)])
            if style=='Play':
                frontage('mini-park',substring(p.exterior,1.1,p.length-1.1),'LowRail',['OSM'])
        data['grounds'].append(item)

def streams():
    mask=unary_union([network.buffer(1.4),buildings.buffer(.65),waters.buffer(.15),entrances])
    for f,m in features(OSM,'water_lines'):
        if m.get('tunnel') or m.get('layer') not in (None,'0'):continue
        for i,seg in enumerate(get_parts(f.difference(mask))):
            if seg.length<4:continue
            key=f"{m['osm_id']}-{i}"
            area=seg.buffer(.49,cap_style='flat')
            data['streams'].append(dict(id=key,tris=drape(area,.037),length_m=round(seg.length,2)))
            record(key,'stream',seg,['OSM','DMR'],'C','Open reach only. Drape and width estimated, no flow simulation.')

def ortho():
    # Use robust interior medians with dark shadows, greens and bright outliers excluded.
    rgb=np.array(Image.open(GEO/'Centrum_ortofoto_CUZK.tif').convert('RGB')).astype(float)
    detail=box(*DETAIL)
    indexed=json.loads((ROOT/'Assets/Source/RealisticWorld/Facades/facades.json').read_text(encoding="utf-8"))['buildings']
    for p,rid in structures:
        key=rid+'_0'
        if key not in indexed or not detail.covers(p):continue
        inner=p.buffer(-1.6)
        if inner.area<12:continue
        x,y,r,b=inner.bounds
        rows,cols=np.mgrid[int((y-793)*4):int((b-793)*4),int((x-653)*4):int((r-653)*4)]
        ok=contains_xy(inner,653+(cols+.5)/4,793+(rows+.5)/4)
        pixels=rgb[rows[ok],cols[ok]]
        pixels=pixels[(pixels.mean(1)>56)&(pixels.mean(1)<225)&(pixels[:,1]<pixels[:,0]*1.09)]
        if len(pixels)<120:continue
        med=np.median(pixels,axis=0)
        spread=np.median(abs(pixels-med))
        if spread>36:continue
        # A small quantised palette reduces material slots. The image is never exported.
        warm=med[0]-med[2]
        tone=('Terra' if med[0]>167 else 'Brick') if warm>39 else ('Silver' if med.mean()>158 else 'Zinc' if med.mean()>111 else 'Slate')
        data['roofs'][key]=dict(tone=tone,median=np.round(med,1).tolist(),samples=len(pixels))
        record(key,'roof tint',p,['ORT','RU'],'B','Median-based colour family. Roof material not established.')
    # An orthophoto-derived vegetation mask for the missing understory and near-shore canopy.
    sites=[(box(779,1087,869,1178),'pond'),(box(780,964,860,1037),'rev'),(box(702,1096,769,1169),'school')]
    occupied=[]
    # Visible large crowns on the ČÚZK centre image, not surveyed trunks.
    for x,y in [(785,1090),(792,1097),(798,1112),(803,1110),(808,1100),(816,1095),
                (822,1099),(828,1104),(832,1095),(838,1099),(848,1089),(855,1098),
                (845,1111),(856,1132),(810,1084),(833,1054),(824,1045),(790,1033),
                (793,980),(800,976),(821,982),(832,990),(864,1002),(725,1116)]:
        if not exclude.intersects(Point(x,y).buffer(1.0)):
            occupied.append((x,y,2.7))
            data['foliage'].append(['Tree',vector((x,y)),round(rng.uniform(.8,1.28),3)])
    sport_mask=unary_union([f for f,m in features(OSM,'landcover') if m.get('leisure')])
    from shapely import prepare
    canopy_mask=unary_union([exclude, sport_mask, surfaces['Barrier'], box(800,837,1019,889)]).buffer(1.05)
    prepare(canopy_mask)
    # Test 4 m neighbourhoods for green cover and local contrast. Remove near-duplicates in Blender.
    for _ in range(6500):
        x=rng.uniform(657,1149); y=rng.uniform(797,1289)
        i,j=int(4*(x-653)),int(4*(y-793))
        patch=rgb[j-8:j+8,i-8:i+8]
        red,green,blue=patch.mean((0,1))
        if not (green>red+5 and green>blue+6 and 37<green<92 and patch[:,:,1].std()>9):continue
        if canopy_mask.intersects(Point(x,y)) or any(math.hypot(x-a,y-b)<rr+2.25 for a,b,rr in occupied):continue
        occupied.append((x,y,2.25))
        data['foliage'].append(['Tree',vector((x,y)),round(rng.uniform(.56,1.08),3)])
    record('canopy-centre','vegetation zone',detail,['ORT','DMR'],'C','Local contrast and green cover. See placement manifest for retained candidates.')
    for region,name in sites:
        accepted=0
        for _ in range(1650):
            x=rng.uniform(region.bounds[0],region.bounds[2]);y=rng.uniform(region.bounds[1],region.bounds[3])
            i,j=int(4*(x-653)),int(4*(y-793))
            r,green,b=rgb[j-3:j+4,i-3:i+4].mean((0,1))
            if green-r<5 or green-b<6 or green<34 or green>105:continue
            radius=2.7 if green<70 else 1.2
            q=Point(x,y)
            if sport_mask.intersects(q.buffer(1)) or exclude.intersects(q.buffer(radius*.46)) or any(math.hypot(x-a,y-b)<radius+rr for a,b,rr in occupied):continue
            occupied.append((x,y,radius))
            data['foliage'].append(['Tree' if radius>2 else 'Shrub',vector((x,y)),round(rng.uniform(.7,1.25),3)])
            accepted+=1
        record('canopy-'+name,'vegetation zone',region,['ORT','DMR'],'C',f'{accepted} candidates before existing-tree filter. Species unknown.')

if __name__=='__main__':
    clipped_water()
    streets()
    sports()
    streams()
    ortho()
    save(TEMP/'plan.json',data)
    save(ART/'features.json',evidence,2)
    print({k:len(v) for k,v in data.items() if isinstance(v,(list,dict))})
    print([(a['id'],len(a['goals']),len(a['play'])) for a in data['grounds']])
    print([a['id'] for a in data['borders']])
