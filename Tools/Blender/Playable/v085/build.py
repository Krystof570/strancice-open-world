"""Build the V085 correction layer from the published V084 web game."""
import argparse
from base64 import b64decode,b64encode
from pathlib import Path
import gzip
import json
import re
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
        (924.8,952.1,7.1,0xebe8d9),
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
            xyz=vertices[:,:3].astype(np.int32)[idx]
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
    for c in swaps[:-1]:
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
    # In the west taper, continue the surveyed edge datum without changing
    # the six boarding locations. The same edge feeds the walkable surface.
    swap('  hi+=(z-1.566-hi)*blend','  hi+=(z-1.566-hi)*blend\n  const west=clamp((910-x)/9,0,1);\n  hi=Math.min(hi,z-(1.566+.124*west*west*(3-2*west)));')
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
    html=html.replace('0.8.4','0.8.5')
    stats=clean_baked(spec)
    print('Removed [degenerate, exact duplicates, superseded paint] by LOD',stats)
    dest.write_text(html.replace('@spec@',json.dumps(spec,ensure_ascii=False,separators=(',',':'))))
    print(dest,dest.stat().st_size)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=PUBLISHED)
    p.add_argument('--output',type=Path,default=RESULT)
    args=p.parse_args()
    build(args.source,args.output)
