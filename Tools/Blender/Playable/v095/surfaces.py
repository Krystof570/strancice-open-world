"""Give surveyed contours one shared render and walking surface per physical level."""
from base64 import b64decode
from collections import Counter, defaultdict
import gzip

import numpy as np
import shapely as sh
from shapely.geometry import mapping

from plan import (CORE, SEPARATED, WORLD, SCALE, EMPTY, CELL, bin_features,
                  encode, intersection, material, node_partition, pack,
                  subgrade_cells, subtract, tile_origin, union, unpack)

# The ZPS material field describes the predominant material, not exact paver shape.
ROAD = {"1":0,"2":2,"3":3,"4":1,"5":4,"6":4,"7":4}
WALK = {"1":18,"2":6,"3":5,"4":18,"5":19,"6":19,"7":15}
HARD = {"1":10,"2":11,"3":13,"4":10,"5":14,"6":14,"7":15}
PURPOSE = {
    "provozní plocha pozemní komunikace":(0,ROAD),
    "chodník":(1,WALK),
    "parkoviště, odstavná plocha":(2,HARD),
    "nájezd":(3,HARD),
    "manipulační plocha":(4,HARD),
    "přidružená plocha pozemní komunikace":(5,HARD),
}
GREEN = {"udržovaná plocha zeleně","dělící pás","dopravní ostrůvek"}

def geometry_for_tile(origin, rows):
    if not len(rows):
        return {}
    geom = sh.polygons(rows[:,1:].reshape(-1,3,2)/SCALE+origin)
    usable = sh.area(geom)>1e-8
    return {int(k):union(geom[(rows[:,0]==k)&usable]) for k in np.unique(rows[:,0])}

def triangles(plan, origin):
    out=[]
    for k,g in plan.items():
        if g.is_empty:
            continue
        tris = sh.get_parts(sh.constrained_delaunay_triangles(g))
        xy = np.rint((sh.get_coordinates(tris).reshape(-1,4,2)[:,:3]-origin)*SCALE).astype(np.int32)
        a,b = xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]
        xy = xy[(a[:,0]*b[:,1]-a[:,1]*b[:,0])!=0].clip(0,32*SCALE)
        if len(xy):
            out.append(np.column_stack((np.full(len(xy),k),xy.reshape(-1,6))))
    return np.concatenate(out) if out else np.empty((0,7),dtype="<u2")

def prepare(spec, records, prior):
    houses = union(sh.make_valid(sh.Polygon(p)) for p,*_ in spec["region"]["homes"])
    waters = union(sh.make_valid(sh.Polygon(p)) for p in spec["region"]["ponds"])
    railway = union(sh.LineString([p[:2] for p in line]).buffer(2.85) for line in spec["railways"])
    perons = union(sh.Polygon(p) for p in spec["rail83"]["platform"].values())
    # The north-west deck transition extends past the nominal bridge box.
    # Preserve the shared grade on the complete connecting footpath.
    approach = sh.LineString([(172.62,571.38),(189.485,580.548)]).buffer(3)
    abutments = union([sh.box(183,574,194.5,592),approach])
    fences = union(sh.Polygon([(x+a*u-b*v,z+a*v+b*u)
                               for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]]).buffer(.018,quad_segs=1)
                   for x,z,u,v,w,d,*_ in spec["gardens"]+spec["arch84"]["panels"]+spec["arch84"]["fence09"])
    mask = union([houses, waters, railway, perons, SEPARATED, abutments, fences])
    # Real traffic paths, crossings and narrow bridge approaches are the stable grade anchors.
    guard = union(sh.LineString([a,b]).buffer(.82,quad_segs=3) for a,b,_,kind,*_ in spec["region"]["lines"]
                  if kind in {"primary","secondary","tertiary","residential","living_street","service","motorway","unclassified"}
                  and a!=b)
    classified = [(p,g) for p,g in records if p["uroven"]=="0" and not g.is_empty]
    greens = subtract(union(g for p,g in classified if p["typ"] in GREEN),union([SEPARATED,abutments]))
    items=[]
    pedestrian_mask=union([mask,guard])
    for p,g in classified:
        group = PURPOSE.get(p["typ"])
        if group is None:
            continue
        order,materials=group
        k=materials.get(p["povrch_kod"])
        if k is None:
            continue
        obstacle=mask if order==0 else pedestrian_mask
        p["kind"]=k
        p["priority"]=order
        items.append((p,subtract(g,obstacle)))
    for p,g in prior:
        # Keep the photographed facilities in holes in the technical survey.
        p["priority"]=8
        items.append((p,subtract(intersection(g,WORLD),mask)))
    return items,greens,guard

def merge(spec, records, prior):
    prepared,greens,guard=prepare(spec,records,prior)
    by_tile=bin_features(prepared)
    green_by_tile=bin_features((None,g) for g in sh.get_parts(subtract(greens,CORE)))
    old=unpack(spec["paving"])
    compiled=dict(old)
    changed_cover={}
    baked_additions={}
    adopted=defaultdict(list)
    cleared=[]
    amounts=Counter()
    for tile in sorted(by_tile.keys()|green_by_tile.keys()):
        origin=tile_origin(tile)
        cell=sh.box(*origin,*(origin+CELL))
        base=geometry_for_tile(origin,old.get(tile,[]))
        pre=union(g for k,g in base.items() if material(k))
        if base:
            marks=base.get(8,EMPTY)
        else:
            marks=EMPTY
        green=intersection(cell,union(g for _,g in green_by_tile.get(tile,[])))
        remove=subtract(green,union([intersection(guard,cell),marks]))
        desired=defaultdict(list)
        owned=EMPTY
        for p,g in sorted(by_tile.get(tile,[]),key=lambda q:q[0]["priority"]):
            part=subtract(intersection(g,cell),owned)
            if p["priority"]>=8:
                part=subtract(part,union([green, pre]))
            elif p["priority"]!=0:
                part=subtract(part,green)
            if part.area<.025:
                continue
            desired[p["kind"]].append(part)
            adopted[p["id"]].append(part)
            owned=union([owned,part])
        for k,g in base.items():
            if k in (8,9):
                desired[k].append(g)
                continue
            residual=subtract(g,owned)
            if k>4:
                trimmed=subtract(residual,remove)
                amounts["inferred_hard_removed_m2"]+=residual.area-trimmed.area
                residual=trimmed
            if residual.area>.00001:
                desired[k].append(residual)
        plan=node_partition(desired)
        post=union(g for k,g in plan.items() if material(k))
        arr=triangles(plan,origin)
        if len(arr):
            compiled[tile]=arr
        else:
            compiled.pop(tile,None)
        changed_cover[tile]=post
        if cell.intersects(CORE):
            patch=subtract(post,pre)
            if patch.area>.0001:
                baked_additions[tile]=patch
        amounts["new_m2"]+=subtract(post,pre).area
        removal=subtract(pre,post)
        amounts["removed_m2"]+=removal.area
        if removal.area>.025:
            p=dict(id=f"clear-{int(origin[0])}-{int(origin[1])}",typ="Obnovený nezpevněný povrch",
                   kod="green-cut",area_game=round(removal.area,2))
            cleared.append(dict(type="Feature",properties=p,geometry=mapping(removal)))
        amounts["reseated_m2"]+=intersection(owned,pre).area
    spec["paving"]=pack(compiled)
    # Keep untouched nodes, but replace every changed tile's shared subgrade.
    current=np.frombuffer(gzip.decompress(b64decode(spec["surface86"]["cells"])),np.uint8).copy().reshape(2016,2016)
    target=subgrade_cells(changed_cover)
    for tile in changed_cover:
        x,z=tile_origin(tile)
        current[z:z+CELL,x:x+CELL]=target[z:z+CELL,x:x+CELL]
    spec["surface86"]["cells"]=encode(current.tobytes())
    records_by_id={p["id"]:p for p,g in [*records,*prior]}
    features=[]
    for id,parts in adopted.items():
        g=union(parts)
        if g.area>.02:
            p={**records_by_id[id],"status":"Použito","area_game":round(g.area,2)}
            features.append(dict(type="Feature",properties=p,geometry=mapping(g)))
    return features,cleared,baked_additions,{k:round(v,3) for k,v in amounts.items()}
