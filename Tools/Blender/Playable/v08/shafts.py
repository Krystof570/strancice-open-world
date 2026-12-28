import math,base64,gzip,struct

def elevators(spec,grid):
    data=gzip.decompress(base64.b64decode(grid))
    def blocked(x,s):
        return data[853*969*2+round((s-732)*8)*3409+round((x-630)*8)]
    def ground(x,s):
        return struct.unpack_from('<h',data,(round((s-732)*2)*853+round((x-630)*2))*2)[0]/1000
    nav=spec['photo']
    a,b=nav[0][0][:2],nav[3][1][:2]
    dx,ds=b[0]-a[0],b[1]-a[1]
    normal=(ds/math.hypot(dx,ds),-dx/math.hypot(dx,ds))
    centers=[(902.04,887.54),(b[0]+2.56*normal[0],b[1]+2.56*normal[1])]
    for p,q,*_ in nav[-2:]:
        r=math.dist(q,p)
        centers.append((q[0]+1.19*(q[0]-p[0])/r,q[1]+1.19*(q[1]-p[1])/r))
    lifts=[]
    for i,((x,s),point) in enumerate(zip(centers,[a,b,nav[-2][0],nav[-1][0]])):
        d=math.dist(point[:2],(x,s))
        u,v=(point[0]-x)/d,(point[1]-s)/d
        tx,tz=(point[:2] if i<2 else [x+u*1.95,s+v*1.95])
        def options():
            for n in range(10):
                for offset in [0,.28,-.28,.6,-.6]:
                    gx,gz=x+u*(2.05+n*.19)-v*offset,s+v*(2.05+n*.19)+u*offset
                    if all(not blocked(gx+du,gz+dv) for du,dv in [(0,0),(.16,0),(-.16,0),(0,.16),(0,-.16)]):
                        yield gx,gz
        gx,gz=next(options())
        lifts.append([x,s,u,v,tx,tz,gx,gz])
        print('lift',i,round(x,2),round(s,2),'exit',round(gx,2),round(gz,2),ground(gx,gz))
        if i==1:nav.append([[*b,-7.55],[x+u*1.15,s+v*1.15,-7.55],.83,'lift'])
    spec['lifts']=lifts
    # Remove the old fixed doors and interior braces in both LODs, retain the
    # external truss and glass. Work only on packed chunks near the four shafts.
    def keep(tri):
        points=[(x/128+600,y/512-45,z/128+spec['bias']) for x,y,z in struct.iter_unpack('<HHH4x',tri)]
        x,y,z=points[0]
        for a,b,u,v,*_ in lifts:
            if abs(a-x)>1.65 or abs(b-z)>1.65:continue
            local=[((px-a)*u+(pz-b)*v,(pz-b)*u-(px-a)*v) for px,_,pz in points]
            if all(1.025<f<1.145 and abs(r)<.824 for f,r in local):return False
            if all(abs(f)<1.02 and abs(r)<.992 for f,r in local):return False
            if all(abs(f)<1.146 and abs(r)<1.146 for f,r in local) and max(p[1] for p in points)-min(p[1] for p in points)<.09 and y<-7.68:return False
        return True
    for a,h,b,r,key,count in spec['tiles']:
        if all(math.hypot(x-a,s-b)>r+2 for x,s,*_ in lifts):continue
        for lod,encoded in enumerate(spec['chunks'][str(key)]):
            part=gzip.decompress(base64.b64decode(encoded))
            buf=b''.join(t for t, in struct.iter_unpack('30s',part) if keep(t))
            spec['chunks'][str(key)][lod]=base64.b64encode(gzip.compress(buf,3,mtime=0)).decode()
