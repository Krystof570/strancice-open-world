"""Compile one grade-aware planar surface layer, in the project's metre grid."""
from base64 import b64decode, b64encode
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sqlite3

import numpy as np
import shapely as sh
from shapely import affinity

HERE = Path(__file__).parent
GEO = HERE.parents[3] / 'Geo/Processed'
SCALE = 500
GRID = 1 / SCALE
SIZE = 2016
CELL = 32
WORLD = sh.box(0, 0, SIZE, SIZE)
CORE = sh.box(630, 734, 1056, 1216)
EMPTY = sh.GeometryCollection()
# Preserve the ground at separated elevations and the inherited deck geometry.
SEPARATED = sh.union_all([
    sh.box(153, 574, 188, 625), sh.box(209, 1759, 325, 1837),
    sh.box(1943, 1225, 1991, 1285), sh.box(1271, 871, 1277, 890),
])
# Keep the three existing public arcade bays and lift thresholds walkable.
ARCADES = sh.Polygon([(928.8,964.0),(930.4,966.7),(938.6,960.9),(937.2,958.8)])
TYPES = {
    0: ('Asfalt vozovky','#65717c'), 1: ('Tmavý asfalt','#495966'),
    2: ('Beton vozovky','#b09c7f'), 3: ('Kamenná vozovka','#918fab'),
    4: ('Štěrková komunikace','#ab8459'), 5: ('Zámkový chodník','#e7b771'),
    6: ('Betonový chodník','#ecdcb1'), 7: ('Pěší povrch neurčeného typu','#c0a08d'),
    8: ('Značení','#f9f2d3'), 9: ('Břeh','#8aa06e'),
    10: ('Asfaltové prostranství','#7b8baa'), 11: ('Betonová plocha','#dfceb8'),
    12: ('Kamenná dlažba','#b999a8'), 13: ('Zámková dlažba','#da9a68'),
    14: ('Štěrk a mlat','#be9862'), 15: ('Udusaná zemina','#a58e6c'),
    16: ('Nástupiště','#e3c772'), 17: ('Zachovaný zelený ostrůvek','#6ca67e'),
}


def unpack(p):
    data = np.frombuffer(gzip.decompress(b64decode(p['raw'])), '<u2').reshape(-1, 7)
    return {int(k): data[a//7:a//7+n] for k, (a, n) in p['tiles'].items()}


def pack(rows):
    data = bytearray()
    index = {}
    for key, row in sorted(rows.items()):
        index[str(key)] = [len(data)//2, len(row)]
        data.extend(np.asarray(row, dtype='<u2').tobytes())
    return {'tiles': index, 'raw': encode(data)}


def encode(data):
    return b64encode(gzip.compress(data, 6, mtime=0)).decode()


def project(raw):
    skip = [0, 32, 48, 48, 64][(raw[3] >> 1) & 7]
    return affinity.affine_transform(sh.from_wkb(raw[8+skip:]), [1, 0, 0, -1, -475997, 5533933])


def polygon(g):
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        return g
    return sh.union_all([p for p in sh.get_parts(g) if p.geom_type in ('Polygon', 'MultiPolygon')])


def union(parts):
    return polygon(sh.union_all(list(parts), grid_size=GRID))


def subtract(a, b):
    return polygon(sh.difference(a, b, grid_size=GRID))


def intersection(a, b):
    return polygon(sh.intersection(a, b, grid_size=GRID))


def material(kind):
    return kind not in (8, 9)


def tile_origin(key):
    return np.array([key % 128 * CELL, key // 128 * CELL])


def indices(bounds):
    x, z, xx, zz = bounds
    return (i+128*j for i in range(max(0, int(x//CELL)), min(62, int(xx//CELL))+1)
            for j in range(max(0, int(z//CELL)), min(62, int(zz//CELL))+1))


def bin_features(features):
    bins = defaultdict(list)
    for entry, geometry in features:
        if geometry.area > 0:
            for key in indices(geometry.bounds):
                bins[key].append((entry, geometry))
    return bins


def read_features(spec):
    records, marks = [], []
    roads, paths = [], []
    for row in json.loads((HERE / 'survey.json').read_text()):
        shape = sh.Polygon(row['ring'], row.get('holes'))
        if not shape.is_valid:
            raise ValueError(f"{row['id']}: {sh.is_valid_reason(shape)}")
        records.append((row, shape))
        if row.get('holes'):
            marks.extend((dict(row, id=row['id']+'-zelen', kind=17, label='Zachovaný zelený ostrůvek'), sh.Polygon(ring))
                         for ring in row['holes'])
    with sqlite3.connect(f'file:{GEO}/strancice_osm.gpkg?mode=ro', uri=True) as db:
        buildings = union(sh.make_valid(sh.Polygon(ring)) for ring, *_ in spec['region']['homes'])
        masks = union([subtract(buildings, ARCADES), *(project(g) for g, in db.execute('select geom from water_areas'))])
        for raw, osm, label in db.execute('select geom,osm_way_id,surface from parking order by fid'):
            g = intersection(sh.make_valid(project(raw)), WORLD)
            if g.is_empty:
                continue
            # The priority sites use the photo-traced outline instead.
            if osm in {'585973297','706995360','1205963458','1205963457','1205963459','1547829266'}:
                continue
            records.append((dict(id='osm-'+osm, label=f'Parkoviště OSM {osm}', area='Zbytek mapy',
                                 kind=10 if label == 'asphalt' else 11 if label == 'concrete' else 14,
                                 confidence='GIS', note=f'Hranice podle OSM. Materiál {label or "neurčen, vzhled odhadnut"}.'),
                            g))
        for table in ('roads','paths'):
            for raw, osm, label, name, highway, width, bridge, tunnel in db.execute(
                    f'select geom,osm_id,surface,name,highway,width,bridge,tunnel from {table} order by fid'):
                line = project(raw)
                if line.is_empty or not line.intersects(WORLD) or bridge or tunnel:
                    continue
                if table == 'roads':
                    if label in {'sett','paving_stones','concrete','ground','grass','earth','compacted','gravel','unpaved'}:
                        kind = {'sett':3,'paving_stones':3,'concrete':2}.get(label,4)
                        roads.append((kind, line.buffer(2.4 if highway not in {'service','track'} else 1.5)))
                    continue
                if highway in {'steps','path'} and label not in {'asphalt','concrete','paved','paving_stones','sett','gravel','compacted'}:
                    # Do not impose a raised walkway on unverified trails or steps.
                    continue
                kind = {'asphalt':10,'concrete':11,'paving_stones':13,'sett':12,
                        'gravel':14,'compacted':14,'ground':15,'grass':15,'dirt':15}.get(label)
                if kind is None and label != 'paved':
                    continue
                try:
                    half = min(3., max(.35, float(width or '1.6')/2))
                except ValueError:
                    half = .8
                geom = intersection(line.buffer(half, quad_segs=5), WORLD)
                if geom.is_empty:
                    continue
                paths.append((dict(id='osm-'+str(osm), label=name or f'Pěší úsek OSM {osm}',
                                   area='Síť chodníků', kind=kind or 7, confidence='GIS',
                                   note=f'Osa a surface={label} z OSM. Skutečné okraje pruhu vyžadují pozemní zaměření.'), geom))
    rail = union(sh.LineString([p[:2] for p in path]).buffer(2.85) for path in spec['railways'])
    forbid = union([masks, rail, SEPARATED])
    # Do not claim the orthophoto classification on other data-derived polygons.
    return records, paths, roads, marks, forbid


def node_partition(sections):
    """Snap and node all material boundaries before constructing faces.

    Clipping materials independently can put an intersection on different
    sides of the same 2 mm grid line. A shared, noded graph has one owner for
    every face, including a sub-centimetre sliver at the edge of a tile.
    """
    fills = {k:union(v) for k,v in sections.items() if material(k)}
    if not fills:
        return {k:union(v) for k,v in sections.items()}
    edge = sh.union_all([g.boundary for g in fills.values()],grid_size=GRID)
    faces = sh.get_parts(sh.polygonize(sh.get_parts(edge)))
    if not len(faces):
        return {k:union(v) for k,v in sections.items()}
    points = sh.point_on_surface(faces)
    claimed = np.zeros(len(faces),bool)
    result = {}
    for k,g in fills.items():
        sh.prepare(g)
        match = ~claimed & sh.covers(g,points)
        if np.any(match):
            result[k]=sh.union_all(faces[match])
            claimed |= match
    for face in faces[~claimed]:
        # A true hole stays a hole. Retain tiny split-off fragments if the
        # original plan covered the majority before snapping the graph.
        if face.area>.015:
            continue
        overlap,k=max((g.intersection(face).area,k) for k,g in fills.items())
        if overlap>face.area*.55:
            result[k]=sh.union(result.get(k,EMPTY),face)
    result.update({k:union(v) for k,v in sections.items() if not material(k)})
    return {k:sh.normalize(g) for k,g in sorted(result.items())}

def compile_plan(spec):
    old = unpack(spec['paving'])
    source, paths, roads, greens, forbidden = read_features(spec)
    survey_bins = bin_features(source)
    path_bins = bin_features(paths)
    road_bins = bin_features(roads)
    green_bins = bin_features(greens)
    protected_bins = bin_features((None, part) for part in sh.get_parts(forbidden))
    plans, compiled, improvements = {}, {}, Counter()
    mismatches = Counter()
    for key in sorted(old.keys() | survey_bins.keys() | path_bins.keys()):
        origin = tile_origin(key)
        cell = sh.box(*origin, *(origin+CELL))
        arr = old.get(key, np.empty((0,7), dtype='<u2'))
        shapes = sh.polygons(arr[:,1:].reshape(-1,3,2)/SCALE+origin)
        valid = sh.area(shapes) > .000001
        legacy = {k: union(shapes[(arr[:,0]==k)&valid]) for k in range(10)}
        plane = union([legacy[k] for k in range(8)])
        branded_lots = union(shape for row,shape in survey_bins.get(key,[]) if row.get('replaceRoad'))
        road_bottom = subtract(union([legacy[k] for k in range(5)]), branded_lots)
        left = road_bottom
        sections = defaultdict(list)
        for k, area in road_bins.get(key, []):
            tagged = intersection(left, area)
            if not tagged.is_empty:
                sections[k].append(tagged)
                left = subtract(left, tagged)
        for k in range(5):
            part = intersection(legacy[k], left)
            if not part.is_empty:
                sections[k].append(part)
                left = subtract(left, part)
        taken = road_bottom
        green = intersection(cell, union(g for _, g in green_bins.get(key, [])))
        keep_clear = union(g for _, g in protected_bins.get(key, []))
        if not keep_clear.is_empty:
            keep_clear = intersection(cell, keep_clear)
        edit_mask = union([keep_clear,green])
        # Later, more specific contours win inside the shared surveyed plan.
        ordered = [*reversed(survey_bins.get(key, ())), *path_bins.get(key, ())]
        for row, geometry in ordered:
            part = subtract(subtract(intersection(geometry, cell), edit_mask), taken)
            if part.area < .00004:
                continue
            sections[row['kind']].append(part)
            taken = union([taken, part])
            improvements[row['id']] += subtract(part, plane).area
        for k in (6, 5, 7):
            part = subtract(subtract(legacy[k], taken), green)
            if not part.is_empty:
                sections[k].append(part)
                taken = union([taken, part])
        for k in (8, 9):
            if not legacy[k].is_empty:
                sections[k].append(legacy[k])
        per_tile = node_partition(sections)
        plans[key] = per_tile
        faces = []
        for k, geom in per_tile.items():
            tris = sh.get_parts(sh.constrained_delaunay_triangles(geom))
            coords = sh.get_coordinates(tris).reshape(-1,4,2)[:,:3]
            xy = np.rint((coords-origin)*SCALE).astype(np.int32)
            A, B = xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]
            xy = xy[(A[:,0]*B[:,1]-A[:,1]*B[:,0])!=0]
            if len(xy):
                faces.append(np.column_stack((np.full(len(xy),k),xy.reshape(-1,6))))
        if faces:
            compiled[key] = np.concatenate(faces)
        # Expected coverage change is recorded independently of triangulation.
        mismatches['baseline_m2'] += plane.area
        mismatches['compiled_m2'] += taken.area
        mismatches['unclaimed_green_m2'] += green.area
    spec['paving'] = pack(compiled)
    references = [(row,intersection(geom,WORLD)) for row,geom in [*source,*paths,*greens]]
    return plans, references, improvements, dict(mismatches)


def clear_public_entrances(spec, records):
    """Retire only inferred panels that intrude into surveyed paved lots."""
    public = union(shape for row,shape in records if row.get('replaceRoad'))
    if public.is_empty:
        return []
    kept, removed = [], []
    for i,panel in enumerate(spec['gardens']):
        x,z,u,v,w,d,*_ = panel
        plan = sh.Polygon([(x+a*u-b*v,z+a*v+b*u)
                           for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]])
        if public.intersection(plan).area > .14:
            removed.append(dict(index=i,x=x,z=z))
        else:
            kept.append(panel)
    spec['gardens'] = kept
    return removed


def coverage(plans):
    return {key:union(g for k,g in values.items() if material(k))
            for key,values in plans.items() if any(material(k) for k in values)}


def subgrade_cells(plans):
    """Mark metre cells intersected by physical paving, except separate decks."""
    ground = np.zeros((SIZE,SIZE), np.uint8)
    for key, area in plans.items():
        area = subtract(area, SEPARATED)
        if area.is_empty:
            continue
        x,z = tile_origin(key)
        j,i = np.mgrid[z:z+CELL,x:x+CELL]
        shape = sh.box(i,j,i+1,j+1)
        inside = sh.intersects(shape, area)
        ground[j[inside],i[inside]]=1
    return ground
