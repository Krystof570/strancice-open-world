"""Build the V085 correction layer from the published V084 web game."""
import argparse
from base64 import b64decode,b64encode
from pathlib import Path
import gzip
import json
from aprons import fill_approaches
from envelope import platform_limit,stock_size
import numpy as np

HERE = Path(__file__).parent
PUBLISHED = Path('Saved/Review/Strancice_V084.html')
RESULT = PUBLISHED.with_name('Strancice_V085.html')

def clean_baked(spec):
    """Remove zero-area and exact duplicate triangles inside each LOD.

    Remove the superseded paint only inside surveyed crossing patches.
    Keep all other material and index ordering.
    """
    totals = [[0,0,0],[0,0,0]]
    tile_map = {str(t[4]):t for t in spec['tiles']}
    # Paint colors in the V084 baked mesh. Region limits exclude lane lines and curbs.
    regions = [
        (918.8,955.9,8.9,0xebe8d9),
        (925.9,953.5,5.9,0xe0decd),
        (917.4,942.36,5.15,0xe0decd),
        (731.7,1001.2,6.6,0xdfdacd),
        (761.3,972.4,6.25,0xdfdacd),
        (771.1,971.0,4.0,0xdfdacd),
    ]
    for key,pair in spec['chunks'].items():
        tile=tile_map[key]
        for lod,encoded in enumerate(pair):
            meta=spec['batches'][key][lod]
            offset,stride,count,groups=meta
            if count==0:
                continue
            raw=gzip.decompress(b64decode(encoded))
            vertices=np.frombuffer(raw[:offset//10*10],'<u2').reshape(-1,5)
            idx=np.frombuffer(raw,dtype='<u'+str(stride),count=count,offset=offset).reshape(-1,3)
            xyz=vertices[:,:3].astype(np.int64)[idx]
            area=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
            degenerate=~np.any(area,axis=1)
            attributes=vertices[idx]
            order=np.lexsort(attributes.transpose(2,0,1),axis=1)
            canonical=np.take_along_axis(attributes,order[:,:,None],axis=1)
            _,first=np.unique(canonical.reshape(-1,15),axis=0,return_index=True)
            unique=np.zeros(count//3,bool)
            unique[first]=True
            center=xyz.mean(axis=1)/[128,512,128]+[600,-45,spec['bias']]
            colors=vertices[idx[:,0],3:].copy().view('uint8').reshape(-1,4)
            bright=colors[:,:3].astype(int)@[65536,256,1]
            paint=np.zeros(count//3,bool)
            for x,z,rgb_radius,rgb in regions:
                paint|=(np.hypot(center[:,0]-x,center[:,2]-z)<rgb_radius)&(bright==rgb)&(colors[:,3]==0)&(
                    np.abs(area[:,1])>3*np.maximum(np.abs(area[:,0]),np.abs(area[:,2])))
            keep=~degenerate&unique&~paint
            totals[lod][0]+=int(degenerate.sum())
            totals[lod][1]+=int((~unique&~degenerate).sum())
            totals[lod][2]+=int((paint&~degenerate&unique).sum())
            if np.all(keep):
                continue
            pair[lod]=b64encode(gzip.compress(raw[:offset]+idx[keep].tobytes(),6,mtime=0)).decode()
            meta[2]=int(keep.sum())*3
            new_groups=[]
            next_index=0
            for group in groups:
                start,n=group[4:]
                amount=int(keep[start//3:(start+n)//3].sum())*3
                if amount:
                    new_groups.append([*group[:4],next_index,amount])
                    next_index+=amount
            assert next_index==meta[2],key
            meta[3]=new_groups
    return totals

def build(source=PUBLISHED,dest=RESULT):
    text=source.read_text()
    head,rest=text.split('const spec=',1)
    spec,end=json.JSONDecoder().raw_decode(rest)
    html=head+'const spec=@spec@'+rest[end:]
    def swap(a,b,count=1):
        nonlocal html
        if html.count(a)!=count:
            raise ValueError(f'Unexpected V084 source near {a[:80]} ({html.count(a)})')
        html=html.replace(a,b)
    def section(a,b,body=''):
        nonlocal html
        start=html.index(a)
        html=html[:start]+body+html[html.index(b,start):]
    swaps=json.loads((HERE/'crossings.json').read_text())
    for c in swaps:
        if 'old' not in c or c['id']=='ke-skolce-revolucni':
            continue
        x,z,yaw,count=c['old']
        suffix=','+str(count) if count!=7 else ''
        angle=str(yaw).replace('-0.','-.').removeprefix('0')
        target=f' zebra(m,{x},{z},{angle}{suffix})\n'
        swap(target,'')
    swap(' for(let i=-3;i<=3;i++)paint(0,i*.83,3.1,.425,.079,0xeae6d8)\n','')
    # Approach pads belong to the same crossing footprint as the bars.
    section(' const {at}=frontage(m,732.07,999.85,-.351)','})\ndistrict(173.19', '')
    section('function zebra(m,','function railings(m,')
    config=(HERE/'crossings.js').read_text().replace('@crossings@',json.dumps(swaps,separators=(',',':')))
    swap('const roadTop=.146','const roadTop=.146\n'+config)
    swap('terrainTile(m,tile,a,b);pave(m,a,b)','terrainTile(m,tile,a,b);pave(m,a,b);crossingPaint(m,a,b)')
    # Crossing paint runs after each tile's existing surface. The kerb lowering
    # applies in the same coordinates to both the mesh and collision sampler.
    swap(' let d=99\n if(x>1360',''' let d=99
 if(x>885&&x<936&&z>932&&z<998){
  for(const c of crossings85.slice(0,3)){
   const dx=x-c.x,dz=z-c.z,u=Math.cos(c.yaw),v=Math.sin(c.yaw);
   const along=dx*u+dz*v,across=-dx*v+dz*u;
   if(Math.abs(across)<c.spacing*c.count/2+1.75)d=Math.min(d,Math.abs(along)-c.length/2);
  }
 }
 if(x>1360''')
    if not spec.get('arch84'):
        swap(" const x=868.2+i*.8"," const x=855.7+i*.8")
        # Verified location of the eastern path at the bridge entrance.
        swap('  for(const s of [-1,1]){\n   const w=s<0?-4.79:3.36', '''  for(const s of [-1,1]){
       if(s>0&&b<=574.13)continue;
       const lower=s>0?Math.max(a,574.48):a;
       if(lower>=b)continue;
       const w=s<0?-4.79:3.36''')
        start='   strip(a,b,-.77,.116,w,w,0x9f9e96)'
        end='   fixedWalls.push([x,z,.02075,.999785,1.41,.138])'
        old=html[html.index(start):html.index(end)+len(end)]
        swap(old,old.replace('strip(a,b','strip(lower,b').replace('p(a+k*(b-a)/4','p(lower+k*(b-lower)/4')
             .replace('p((a+b)*.5','p((lower+b)*.5').replace('1.41,.138','(b-lower)/2+.035,.138'))
    # Match the outer edge of the twin-track crossing. Inboard guards cut
    # directly through CityElefant on the adjacent track.
    swap('function drawWays(m,tile,near){',(HERE/'bridge.js').read_text()+'\nfunction drawWays(m,tile,near){')
    swap('   if(bridge){\n    bar(sign*2.49','   if(bridge&&outsideBridgeGuard(id,sign)){\n    bar(sign*2.49')
    swap('if(bridge)for(const side of [-1,1])m.module',
         'if(bridge)for(const side of [-1,1])if(outsideBridgeGuard(id,side))m.module')
    # Sample the unchanged stock over the unchanged line. The clipped edge
    # feeds both the platform mesh and the walking/boarding height sampler.
    unit=json.JSONDecoder().raw_decode(text[text.rindex('})({"doors"')+3:])[0]
    limit=platform_limit(spec['rail83']['line'],*stock_size(unit))
    swap('function platformBounds(i,x){',
         'const platformReach85='+json.dumps(limit,separators=(',',':'))+';\nfunction platformBounds(i,x){')
    swap('  hi+=(z-1.566-hi)*blend\n }\n return [lo,hi]',
         '  hi+=(z-1.566-hi)*blend\n }\n if(i===1&&x>=808&&x<1036){\n  const p=(x-808)*2,j=Math.floor(p),t=p-j;\n  hi=Math.min(hi,platformReach85[j]*(1-t)+platformReach85[j+1]*t);\n }\n return [lo,hi]')
    # Train glazing used to write depth before the moving doors and the
    # remainder of the train. Draw opaque, then composite transparent surfaces.
    swap(' uniform vec2 doors;\n out vec4 pixel;', ' uniform vec2 doors;\n uniform bool glassPass;\n out vec4 pixel;')
    swap('  bool glass=kind==1.;','  bool glass=kind==1.;\n  if(glass!=glassPass)discard;')
    swap(' gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)',
         " gl.uniform1i(loc('glassPass'),0)\n const glassQueue=[]")
    swap("  issue('body'+i,p,1)","  issue('body'+i,p,1)\n  glassQueue.push({i,p,d,cab:lit});")
    swap(' gl.disable(gl.BLEND)\n gl.vertexAttrib4f(2,0,0,0,0);', " if(glassQueue.length){\n  gl.enable(gl.BLEND);\n  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);\n  gl.depthMask(false);\n  gl.uniform1i(loc('glassPass'),1);\n  for(const {i,p,cab} of glassQueue.sort((a,b)=>b.d-a.d)){\n   gl.uniform1f(loc('cab'),cab);\n   gl.uniform2fv(loc('doors'),unit.doors[i]);\n   issue('body'+i,p,1);\n  }\n  gl.depthMask(true);\n  gl.disable(gl.BLEND);\n }\n gl.vertexAttrib4f(2,0,0,0,0);")
    # Generated trunks must sit on free soil in both LODs. This also covers
    # directly placed broadleaf trees, which bypass the regional tree helper.
    swap('function broadleaf(m,x,z,h,i){',
         'function broadleaf(m,x,z,h,i){\n if(!passable(x,z)||overlapsPaving(x,z,1,0,.18,.18)||railAt(x,z)[0]<3.10)return;')
    swap('if(railAt(x,z)[0]<3.65||overlapsPaving(x,z,1,0,.24,.24))return;',
         'if(!passable(x,z)||railAt(x,z)[0]<3.65||overlapsPaving(x,z,1,0,.24,.24))return;')
    # Use one roof surface with painted standing seams. The old strip and
    # pitched facet shared the same plane and fought for the depth buffer.
    swap('m.quad(P(-15.42,0),P(15.42,0),P(15.42,v),P(-15.42,v),0x6a6b6c)',
         'm.quad(P(-15.42,0),P(15.42,0),P(15.42,v),P(-15.42,v),0x6a6b6c,48)')
    section('  for(let i=-14;i<=14;i+=2){\n   m.quad(P(i,0)', '  const a=15.42*side')
    swap(' if(grass){\n  base=mix(base,vec3(.345', ' if(kind==48.){\n  float u=dot(pos.xz-vec2(838.1,935.04),vec2(.743,.669*-1.));\n  float k=abs(fract(.5*u+.5)-.5);\n  float seam=1.-smoothstep(.012,.029,k);\n  base=mix(base,vec3(.25,.285,.32),seam*.55*near);\n  rough=.42;relief=grain*.13+seam*.06;\n }else if(grass){\n  base=mix(base,vec3(.345')
    # One continuous shell instead of nine overlapping coplanar prisms.
    swap(' function box(x,y,z,w,h,d,c,rot=0,k=0){\n  const co=Math.cos(rot),si=Math.sin(rot),pt=(i,j,l)=>[x+i*w*co/2-l*d*si/2,y+j*h/2',
         ' function box(x,y,z,w,h,d,c,rot=0,k=0,grade=0){\n  const co=Math.cos(rot),si=Math.sin(rot),pt=(i,j,l)=>[x+i*w*co/2-l*d*si/2,y+j*h/2+i*w*.5*grade')
    section(' const m=builder(),{box}=frontage(m,r.x,r.s,r.y-Math.PI/2)',
            ' for(const i of [-2.84,2.84])', ' const m=builder(),yaw=r.y-Math.PI/2,y=height(r.x,r.s),grade=road.slope(r);\n const {at}=frontage(m,r.x,r.s,yaw);\n const part=(u,f,h,w,H,d,c,k=0)=>{\n  const [a,b]=at(u,f);\n  m.box(a,y+h+u*grade,b,w,H,d,c,yaw,k,grade);\n };\n part(0,0,1.055,9.014,1.38,2.40,0xe7e6db);\n part(0,0,2.225,9.014,.96,2.39,0x243b4c,2);\n part(0,0,2.90,9.014,.39,2.43,0xe9ebe8);\n part(0,0,.81,9.014,.36,2.43,0xb7352b);\n for(let i=-4;i<=3;i++)part(i+.5,0,2.225,.084,.962,2.42,0x171f29);\n')
    swap('float decals(vec2 xy){',(HERE/'decal.glsl').read_text()+'\nfloat decals(vec2 xy){')
    swap(' rough=clamp(rough+.142*grain,.097,.96);',
         ' base=mix(base,vec3(.917,.905,.86),squareParkingStripe(pos,n,kind));\n rough=clamp(rough+.142*grain,.097,.96);')
    print('Approach infill m²',fill_approaches(spec['paving'],swaps))
    html=html.replace('0.8.4','0.8.5')
    stats=clean_baked(spec)
    print('Removed [degenerate, exact duplicates, superseded paint] by LOD',stats)
    temp=dest.with_suffix('.partial')
    temp.write_text(html.replace('@spec@',json.dumps(spec,ensure_ascii=False,separators=(',',':'))))
    temp.replace(dest)
    print(dest,dest.stat().st_size)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=PUBLISHED)
    p.add_argument('--output',type=Path,default=RESULT)
    args=p.parse_args()
    build(args.source,args.output)
