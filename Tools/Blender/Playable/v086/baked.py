"""Trim superseded baked floor triangles at the actual surface boundaries."""
from base64 import b64decode
from collections import Counter
import gzip

import numpy as np
from scipy.ndimage import map_coordinates
import shapely as sh

from plan import encode, intersection, union, CORE, SEPARATED


def sample_dem(spec):
    data = gzip.decompress(b64decode(spec['region']['raw']))
    return np.frombuffer(data,'<u2').reshape(2,1009,1009).astype(float)/512-64


def trim(spec, coverage):
    protected = sh.union_all([SEPARATED, sh.box(806, 853.25, 1037, 876.95)])
    floor = union(intersection(g, CORE) for g in coverage.values() if CORE.intersects(g))
    floor = sh.difference(floor, protected)
    patches = np.array([p for p in sh.get_parts(floor) if p.area > 1e-5])
    tree = sh.STRtree(patches)
    rg = sample_dem(spec)[0]
    origin = np.array([600,-45,spec['bias']])
    scale = np.array([128,512,128])
    counts = [Counter(), Counter()]
    for key,pair in spec['chunks'].items():
        for lod,encoded in enumerate(pair):
            meta = spec['batches'][key][lod]
            offset,stride,count,groups = meta
            if count == 0:
                continue
            raw = gzip.decompress(b64decode(encoded))
            vertex = np.frombuffer(raw[:offset//10*10],'<u2').reshape(-1,5)
            idx = np.frombuffer(raw,dtype='<u'+str(stride),count=count,offset=offset).reshape(-1,3)
            xyz = vertex[idx,:3]/scale+origin
            kinds = vertex[idx[:,0],4]>>8
            mean = xyz.mean(axis=1)
            norm = np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
            bright_ground = np.isin(kinds,[1,4,5])
            low_grass = (kinds==6)&(np.ptp(xyz[:,:,1],axis=1)<.7)
            candidate = np.flatnonzero(bright_ground|low_grass)
            if not len(candidate):
                continue
            x,y,z = mean[candidate].T
            ground_y = map_coordinates(rg,[z/2,x/2],order=1, mode='nearest')
            # Kind 1 includes the baked terrain even on steep cuttings. Keep
            # roof/retaining slabs and elevated railway decks in their levels.
            horizontal = np.abs(norm[candidate,1])>.005*np.linalg.norm(norm[candidate],axis=1)
            old_floor = (kinds[candidate]==1)|((kinds[candidate]<=5)&(np.abs(y-ground_y)<1.25))
            lower_leaf = (kinds[candidate]==6)&(y-ground_y<.80)&(y-ground_y>-.45)
            drop_leaf = candidate[lower_leaf&sh.contains_xy(floor,x,z)]
            candidate = candidate[old_floor&horizontal]
            if not len(candidate) and not len(drop_leaf):
                continue
            faces = sh.polygons(xyz[candidate][:,:,[0,2]])
            left,right = tree.query(faces,predicate='intersects')
            replace = {i:np.empty((0,3,5),'<u2') for i in drop_leaf}
            for start,face in enumerate(left):
                if start and face == left[start-1]:
                    continue
                stop = np.searchsorted(left,face,'right')
                # STRtree order is left-index order for array queries.
                i = candidate[face]
                clip = floor if stop-start>1 else patches[right[start]]
                if not sh.intersects(faces[face],clip):
                    continue
                rim = sh.difference(faces[face],clip)
                if faces[face].area-rim.area<.000008:
                    continue
                p = xyz[i]
                extra = []
                for frag in sh.get_parts(rim):
                    if frag.geom_type!='Polygon' or frag.area<.000015:
                        continue
                    for tri in sh.get_parts(sh.constrained_delaunay_triangles(frag)):
                        xy = np.asarray(tri.exterior.coords)[:3]
                        trans = np.linalg.solve((p[1:,[0,2]]-p[0,[0,2]]).T,(xy-p[0,[0,2]]).T).T
                        bary = np.column_stack((1-trans.sum(axis=1),trans))
                        coords = bary@p
                        addr = np.rint((coords-origin)*scale).clip(0,65535).astype('<u2')
                        attrs = vertex[idx[i],3:].copy().view(np.uint8).reshape(3,4)
                        colors = np.rint(bary@attrs).clip(0,255).astype(np.uint8).view('<u2')
                        if np.any(np.cross(addr[1].astype(int)-addr[0],addr[2].astype(int)-addr[0])):
                            if np.sign(np.cross(coords[1]-coords[0],coords[2]-coords[0])[1]) != np.sign(norm[i,1]):
                                addr=addr[[0,2,1]]
                                colors=colors[[0,2,1]]
                            extra.append(np.column_stack((addr,colors)))
                replace[i] = np.asarray(extra,dtype='<u2').reshape(-1,3,5)
                counts[lod]['substrate_clipped'] += 1
            if not replace:
                continue
            counts[lod]['low_foliage_removed'] += len(drop_leaf)
            # Original batch bounds stay valid because each output fragment
            # lies inside its original triangle. Attribute deduplication
            # retains 16-bit indices in tiles that fit that range.
            chunks = []
            next_groups = []
            next_index = 0
            for group in groups:
                first,n = group[4:]
                r = vertex[idx[first//3:(first+n)//3]]
                ids = sorted(i for i in replace if first//3<=i<(first+n)//3)
                begin = first//3
                for i in ids:
                    chunks.extend([r[begin-first//3:i-first//3],replace[i]])
                    begin=i+1
                chunks.append(r[begin-first//3:])
                amount = n+3*sum(len(replace[i])-1 for i in ids)
                if amount:
                    next_groups.append([*group[:4],next_index,amount])
                    next_index += amount
            v,ind = np.unique(np.concatenate(chunks).reshape(-1,5),axis=0,return_inverse=True)
            index_width = 2 if len(v)<65536 else 4
            meta[:] = [v.nbytes,index_width,next_index,next_groups]
            assert next_index==len(ind)
            pair[lod] = encode(v.astype('<u2').tobytes()+ind.astype('<u'+str(index_width)).tobytes())
    return [dict(row) for row in counts]
