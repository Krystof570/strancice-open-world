"""Only project GIS goes into the portable file. Units are local metres."""
import sqlite3,struct,base64,gzip,json,math

def geometry(data):
    pos=8+[0,32,48,48,64][data[3]>>1&7]
    def get(fmt):
        nonlocal pos
        vals=struct.unpack_from('<'+fmt,data,pos)
        pos+=struct.calcsize('<'+fmt)
        return vals[0] if len(vals)==1 else vals
    def point():
        x,y=get('dd')
        return [round(x-475997,2),round(5533933-y,2)]
    def parse():
        assert get('B')==1
        k=get('I')
        if k==1:return [[point()]]
        if k==2:return [[point() for _ in range(get('I'))]]
        if k==3:
            rings=[[point() for _ in range(get('I'))] for _ in range(get('I'))]
            return rings[:1]
        if k in [5,6]:return [line for _ in range(get('I')) for line in parse()]
        raise ValueError(k)
    return parse()

def pack(folder):
    meta=json.loads((folder/'geodata_manifest.json').read_text('utf8'))
    assert meta['ue_origin_en_bpv_m']==[475997,5533933,425] and meta['world']['samples']==1009
    data=(folder/'Strancice_2016m_UE16.r16').read_bytes()
    assert len(data)==1009**2*2
    terrain=base64.b64encode(gzip.compress(data,4,mtime=0)).decode()
    def features(db,table,attrs):
        with sqlite3.connect((folder/('strancice_'+db+'.gpkg')).as_uri()+'?mode=ro',uri=True) as conn:
            for raw,*props in conn.execute('select geom,'+attrs+' from '+table+' order by fid'):
                if not raw:continue
                for pts in geometry(raw):
                    if len(pts)>1:yield [pts,*props]
    houses=list(features('ruian','buildings_ruian','ruian_id,storeys,use_code'))
    # Outside the municipal RÚIAN extract, supplement non-overlapping OSM shells.
    def bounds(p):
        x,y=zip(*p)
        return min(x),min(y),max(x),max(y)
    taken=[bounds(p) for p,*_ in houses]
    for p,key,kind in features('osm','buildings_osm','osm_way_id,building'):
        x,y,u,v=bounds(p)
        if (u-x)*(v-y)<12 or not key or kind in ('roof','bridge','carport'):continue
        if any(x<r and u>l and y<b and v>t for l,t,r,b in taken):continue
        houses.append([p,-abs(int(key)),1 if kind in ('hut','shed','garage') else None,kind])
        taken.append((x,y,u,v))
    routes=[]
    for layer in ['roads','paths','rail']:
        for pts,label,kind,surface,roadID in features('osm',layer,'name,highway,surface,osm_id'):
            # Subdivide linear features for stream indexing and culling.
            for a,b in zip(pts,pts[1:]):
                dist=math.dist(a,b)
                if dist<.06:continue
                n=math.ceil(dist/20)
                last=a
                for i in range(1,n+1):
                    end=[round(p+(q-p)*i/n,3) for p,q in zip(a,b)]
                    routes.append([last,end,label or '',kind if layer=='roads' else layer,surface or ''])
                    last=end
    water=[p for p,id in features('osm','water_areas','osm_way_id')]
    cover=[(p,typ) for p,typ in features('osm','landcover','coalesce(landuse,natural,leisure)') if typ in ['forest','farmland','meadow','scrub','industrial']]
    print('GIS',len(routes),'segments',len(houses),'footprints',len(water),'ponds')
    return dict(raw=terrain,homes=houses,lines=routes,ponds=water,cover=cover)
