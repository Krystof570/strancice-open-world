"""Add surveyed paving where the previous tiles have no surface."""
from base64 import b64decode, b64encode
import gzip

import numpy as np
from shapely import union_all
from shapely.geometry import LineString, Polygon, box, mapping
from shapely.strtree import STRtree

SCALE = 500
KINDS = {"asphalt": 10, "blocks": 11, "concrete": 12, "stone": 13, "gravel": 14}

def add_paving(spec, aprons, encode, polygon):
    pave = spec["paving"]
    old = np.frombuffer(gzip.decompress(b64decode(pave["raw"])), dtype="<u2").reshape(-1, 7)
    obstacles = [polygon(p) for p, *_ in spec["region"]["homes"]]
    obstacles += [polygon(p) for p in spec["region"]["ponds"]]
    obstacles += [LineString([a,b]).buffer(2.1) for a,b,_,kind,*_ in spec["region"]["lines"]
                  if kind == "rail" and a != b]
    index = STRtree(obstacles)
    tiles = {}
    geometry = {}
    for key, name, material, evidence, ring in aprons:
        area = polygon(ring)
        span = union_all([obstacles[i] for i in index.query(area, predicate="intersects")], grid_size=1/SCALE)
        area = area.difference(span, grid_size=1/SCALE)
        x, z, X, Z = area.bounds
        geometry[key] = (name, material, evidence, [])
        for i in range(int(x//32), int(X//32)+1):
            for j in range(int(z//32), int(Z//32)+1):
                tile = area.intersection(box(32*i,32*j,32*(i+1),32*(j+1)), grid_size=1/SCALE)
                if tile.area > .0001:
                    tiles.setdefault(i+128*j, []).append((key,material,tile))

    values, offsets = [], {}
    for tile in sorted(set(tiles) | set(map(int,pave["tiles"]))):
        offset = np.array([tile%128*32,tile//128*32])
        start, count = pave["tiles"].get(str(tile), (0,0))
        batch = old[start//7:start//7+count]
        first = len(values)
        values.extend(batch.tolist())
        if tile in tiles:
            occupied = union_all([Polygon(t[1:].reshape(3,2)/SCALE+offset) for t in batch if t[0] not in (8,9)],
                                 grid_size=1/SCALE)
            for key,kind,area in tiles[tile]:
                part = area.difference(occupied, grid_size=1/SCALE)
                additions = list(encode(part, offset, KINDS[kind]))
                if additions:
                    # Use the actual quantized geometry for the publication map.
                    quantized = union_all([Polygon(np.array(a[1:]).reshape(3,2)/SCALE+offset)
                                           for a in additions], grid_size=1/SCALE)
                    values.extend(additions)
                    geometry[key][3].append(quantized)
                    occupied = occupied.union(quantized, grid_size=1/SCALE)
        offsets[str(tile)] = [first*7,len(values)-first]

    spec["paving"] = {"tiles":offsets,
                      "raw":b64encode(gzip.compress(np.asarray(values,dtype="<u2").tobytes(),6,mtime=0)).decode()}
    features = []
    for key,(name,kind,evidence,pieces) in geometry.items():
        area = union_all(pieces,grid_size=1/SCALE)
        if area.area > .01:
            features.append(dict(id=key,name=name,surface=kind,source=evidence,area=round(area.area,2),
                                 geometry=mapping(area)))
    return features
