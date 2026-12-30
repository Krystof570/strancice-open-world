"""Conservative estimated street frontages. No parcel inference in public areas."""
import math
import shapely as sh
import numpy as np
from grade import read,halfwidth
from land import geometry
from network import decode

styles=['dřevo','pletivo','kov','beton','gabion','zídka','živý plot','vodorovné lamely','svislé lamely','kombinované']
streets={'Úzká':(3.35,[0,1,5]),'Topolová':(3.55,[1,0]),'Spojovací':(4.1,[2,6]),
'U Parku':(4.45,[0,6,9]),'Pražská':(4.25,[2,5]),'Partyzánská':(3.36,[1,2,9]),
'8. května':(3.85,[6,2]),'Průmyslová':(5.1,[3,1]),'Na Vráž':(4.13,[0,4,3]),
'Na Vyhlídce':(3.02,[7,4,9]),'Na Výsluní':(3.14,[8,7]),'Na Sídlišti':(3.98,[2,6,8]),
'V Březince':(3.84,[1,9,0]),'Hrdinů':(5.15,[2,3]),'Revoluční':(5.15,[0,6,9]),
'K Pískovně':(5.28,[1,7,5]),'Březová':(3.95,[0,8]),'Ke Školce':(4.5,[6,2])}

def plan(spec,db):
    r=spec['region']
    homes=[sh.Polygon(p).buffer(0) for p,*_ in r['homes']]
    candidates=sh.STRtree(homes)
    blocks=[p.buffer(.19) for p in homes]
    for b, in db.execute('select geom from parking'):
        blocks.extend(sh.Polygon(q).buffer(.48) for q in geometry(b) if len(q)>2)
    for way,n,k,*_ in read(db,'roads'):
        blocks.append(way.buffer(halfwidth(n,k)+(.77 if k=='service' else .32)))
    blocks.extend(way.buffer(1.11) for way,*_ in read(db,'paths'))
    blocks.extend(sh.LineString([p[:2] for p in route]).buffer(4.25) for route in spec['railways'])
    p=spec['paving'];raw=np.frombuffer(decode(p['raw']),'<u2').reshape(-1,7)
    for k,(off,n) in p['tiles'].items():
        a=raw[off//7:off//7+n]
        blocks.extend(sh.polygons(a[a[:,0]<8,1:].reshape(-1,3,2)/500+[int(k)%128*32,int(k)//128*32]))
    public=sh.STRtree(blocks)
    # Keep one full 4.7 m opening on the projected approach to the nearest
    # dwelling, even where an actual service way is missing from OSM.
    out=[];taken={};tally=[0]*10
    for way,name,k,*_ in read(db,'roads'):
        from terrain import names
        name=names(name,k,way.centroid.x,way.centroid.y)
        if name not in streets:continue
        offset,options=streets[name]
        for side in (-1,1):
            line=way.offset_curve(side*offset,quad_segs=3)
            count=round(line.length/2.06)
            if count<2:continue
            for j in range(count):
                a,b=[line.interpolate(f/count,normalized=True) for f in (j,j+1)]
                span=a.distance(b)
                if span<1.78:continue
                x,z=(a.x+b.x)/2,(a.y+b.y)/2
                if 627<x<1059 and 731<z<1219:continue
                u,v=(b.x-a.x)/span,(b.y-a.y)/span
                mid=sh.Point(x,z)
                idx=candidates.nearest(sh.Point(x-side*v*8,z+side*u*8))
                house=homes[idx];h=house.centroid
                length=(h.x-x)*u+(h.y-z)*v
                if not 3<side*((h.y-z)*u-(h.x-x)*v)<22 or abs(length)<2.36+span/2 or abs(length)>13:continue
                if not 32<house.area<480 or house.distance(mid)>15:continue
                if any(house.intersects(sh.box(*q)) for q in [(1405,1012,1488,1048),(946,777,970,801)]):continue
                typ=options[abs(int(r['homes'][idx][1]))%len(options)]
                w=span/2+.116;d=.393
                envelope=sh.Polygon([(x+l*u-t*v,z+l*v+t*u) for l,t in [(-w,d),(w,d),(w,-d),(-w,-d)]])
                if public.query(envelope,predicate='intersects').size:continue
                key=(int(x//4),int(z//4))
                if any(math.hypot(X-x,Z-z)<1.76 for k1 in range(-1,2) for k2 in range(-1,2) for X,Z in taken.get((key[0]+k1,key[1]+k2),[])):continue
                taken.setdefault(key,[]).append((x,z))
                gate=0 if abs(length)>5.54 else (1 if length>0 else -1)
                out.append([round(x,4),round(z,4),round(u,7),round(v,7),round(w,4),d,typ,gate,name])
                tally[typ]+=1
    print('Frontages',len(out),dict(zip(styles,tally)))
    spec['gardens']=out
