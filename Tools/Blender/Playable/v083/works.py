"""Engineering data for the web build. All coordinates are project metres."""
import gzip,base64,sqlite3
import numpy as np
from land import geometry
from grade import encode
decode=lambda a:gzip.decompress(base64.b64decode(a))
def align(spec,grid,root,route):
    reg=spec['region']
    db=sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True)
    platforms={n:next(iter(geometry(g))) for g,n in db.execute('select geom,name from platforms')}
    db.close()
    spec['rail83']={'line':route,'platform':platforms}
    spec['gardens']=[p for p in spec['gardens'] if not (
        1167<p[0]<1227 and 805<p[1]<832 or 944<p[0]<960 and 687<p[1]<719)]
    # Reposition the low diagonal steel railing by the square with its mask.
    buf=bytearray(decode(grid))
    mask=np.frombuffer(buf,'u1',offset=853*969*2).reshape(-1,3409)
    j,i=np.mgrid[1820:1900,2320:2400]
    x,z=630+i/8,732+j/8
    take=(abs((x-923)*.77-(z-961.7)*.638)<.56)&(z>=961.25)&(z<967.9)&(mask[j,i]>0)
    u,v=j[take],i[take]
    old=mask[u,v].copy();mask[u,v]=0
    # The third bollard sits on a foot route. Shift it along the row.
    third=((u>=1848)&(u<=1853)&(v>=2353)&(v<=2357)).astype(int)
    mask[u-2*third,v+13-2*third]=old
    # Match the route hint to the actual usable side of the narrow street.
    def adjust(p):
        a,b=p
        if 914.8<a<915.2 and 937.9<b<938.3 or 906.8<a<907 and 926.4<b<926.6:
            return [round(a-.43,3),round(b+.30,3)]
        if abs(a-1424.75)<.02 and abs(b-1023.72)<.02:return [1425.15,1022.46]
        return p
    for l in reg['lines']:
        if l[2]=='Ulička' or l[3]=='service':l[:2]=[adjust(p) for p in l[:2]]
    for key,pair in spec['chunks'].items():
        for lod,encoded in enumerate(pair):
            data=bytearray(decode(encoded))
            off=spec['batches'][key][lod][0]
            v=np.frombuffer(data,'<u2',off//10*5).reshape(-1,5)
            if not len(v):continue
            x,y,z=(v[:,:3]/[128,512,128]+[600,-45,spec['bias']]).T
            if z.min()>970 or z.max()<800:continue
            col=v[:,3:].copy().view('uint8').reshape(-1,4).copy().view('<u4').ravel()
            sel=np.isin(col,[0x2e2b2b,0x888884])&(abs((x-923)*.77-(z-961.7)*.638)<.26)&(z>961.48)&(z<967.66)&(y<-10.6)&(y>-11.95)
            v[sel,0]+=208
            third=sel&(abs(z-963.34)<.08)
            v[third,0]-=32
            v[third,2]-=32
            grass=(col>>24)==1
            near=grass&(x>806)&(x<1056)&(z>851)&(z<883)
            v[near,3:]=[0x6e76,0x1d63]
            apron=(((x>913)&(x<984)&(z>843)&(z<852))|
                   ((x>872)&(x<920)&(z>883)&(z<894))|
                   ((x>897)&(x<913)&(z>890)&(z<901)))
            v[apron&~near&((col>>24)==1),3:]=[0xa6ab,0x179e]
            pair[lod]=encode(data)
    print('Bollard cells moved',len(u),'garden panels',len(spec['gardens']))
    return encode(buf)
