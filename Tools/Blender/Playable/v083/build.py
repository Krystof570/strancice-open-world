"""Rebase the train on the V082 web release. Inputs remain read-only."""
import sys,json,math,base64,gzip
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
root=D.parents[3]
output=root/'Saved/Review'
here=D.parent/'v081/city'
sys.path[:0]=[str(D.parent/v) for v in ['v081','v08','v082']]
from network import prepare,paving,decode
from geometry import refresh
from grade import encode
def clean(spec):
    pts=np.concatenate(spec['railways'])
    cloud=[]
    for path in spec['railways']:
        p=np.array(path)
        cloud.extend([p[1:]*t+p[:-1]*(1-t) for t in np.arange(0,1,.125)])
    cloud=np.concatenate(cloud)
    tree=cKDTree(cloud[:,:2])
    removed=[0,0]
    # Drop legacy steel, timber, sleepers and wire. Sink only cut grass
    # vertices, retaining shared indices and the pedestrian platform mesh.
    for key,pair in spec['chunks'].items():
        for i,b in enumerate(pair):
            data=bytearray(decode(b))
            v=np.frombuffer(data,'<u2',spec['batches'][key][i][0]//10*5).reshape(-1,5)
            idx=np.where(v[:,4]>>8==1)[0]
            x,y,z=(v[idx,:3]/[128,512,128]+[600,-45,718]).T
            d,j=tree.query(np.c_[x,z])
            v[idx,1]=np.rint((np.where(d<3.36,np.minimum(y,cloud[j,2]-.51),y)+45)*512)
            pair[i]=encode(data)
    def keep(tri,rgb,lod):
        x,y,z=tri.mean(axis=1).T
        col=rgb[:,:3].astype(int)@[65536,256,1]
        k=(z>786)&(z<900)&(y<-7.6)&(y>-17)
        k &= np.isin(col,[0x76573f,0x9b9a98,0x56524c,0xa4997c,0xbfb8a5,0x56534c,0x667878,0x799094])
        k[k]=tree.query(np.c_[x[k],z[k]])[0]<np.where(y[k]>-11,6.8,3.55)
        # Delete the legacy slab and its baked paint, not the lift landings.
        legacy=rgb.copy().view('<u4').ravel()
        k|=np.isin(legacy,[0x43a7c6,0x58698a0,0x99a2ab])&(x>808)&(x<1036)&(z>853)&(z<877.3)&(y>-15.6)&(y<-13.8)
        removed[lod]+=int(k.sum())
        return ~k
    refresh(spec,keep)
    print('Legacy geometry removed',removed)

cache=output/'network083.tmp'
if '--reuse' in sys.argv:
    s=cache.read_text('utf8')
    route=json.loads((output/'run083.tmp').read_text())
else:
    s=(output/'Strancice_V082.html').read_text('utf8')
    pre,data=s.split('const spec=',1)
    data,post=data.split(';',1)
    spec=json.loads(data)
    route,db=prepare(spec,root)
    paving(spec,db)
    from network import guard
    guard(spec)
    from fences import plan
    plan(spec,db)
    from works import align
    db.close()
    clean(spec)
    b,tail=post.split('const grid=await unzip("',1)
    grid,c=tail.split('"',1)
    grid=align(spec,grid,root,route)
    post=b+'const grid=await unzip("'+grid+'"'+c
    s=pre+'const spec='+json.dumps(spec,ensure_ascii=False,separators=(',',':'))+';'+post
    cache.write_text(s,'utf8')
    (output/'run083.tmp').write_text(json.dumps(route))
def replace(old,new):
    global s
    if old not in s:raise ValueError(old)
    s=s.replace(old,new)
def section(a,b,text=''):
    global s
    left=s.index(a);right=s.index(b,left)
    s=s[:left]+text+'\n'+s[right:]
def local(name):return (D/name).read_text('utf8')
def read(name):return local(name) if (D/name).exists() else (here/name).read_text('utf8')
section('// Original static double-decker.','// Four measured footprints.')
section('district(917,866,68,m=>{','district(892,1021')
section('// Discrete gantries','// V0.8.2 details')
section('function drawWays(','function roof(',local('rail.js')+'\n'+local('platforms.js')+'\n'+local('land.js'))
replace('&&!spec.paving.tiles[i+128*j]', '&&!spec.paving.tiles[i+128*j]&&!buckets.get(k)?.rails')
replace('function tree(m,x,z,h,i){','function tree(m,x,z,h,i){if(railAt(x,z)[0]<3.65||overlapsPaving(x,z,1,0,.24,.24))return;')
replace('function builder(){',local('culling.js')+local('instances.js')+"""
function builder(){
 const mods=[]
 const module=(x,y,z,w,h,d,c,rot=0,slope=0,k=0)=>mods.push(x,y,z,rot,w,h,d,2,slope,c,k,0)
""")
replace('return {obj,count:data.length/16,bytes:data.byteLength}',"""let modules
  if(mods.length){
   modules=gl.createBuffer()
   gl.bindBuffer(gl.ARRAY_BUFFER,modules)
   gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(mods),gl.STATIC_DRAW)
  }
  let bounds
  if(!reuse){
   let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity,n=Infinity,f=-Infinity
   function point(x,y,z,dx=0,dy=0){
    l=Math.min(l,x-dx);r=Math.max(r,x+dx)
    b=Math.min(b,y-dy);t=Math.max(t,y+dy)
    n=Math.min(n,z-dx);f=Math.max(f,z+dx)
   }
   for(let j=0;j<a.length;j+=7)point(a[j],a[j+1],a[j+2])
   for(let j=0;j<mods.length;j+=12)point(mods[j],mods[j+1],mods[j+2],
     Math.hypot(mods[j+4],mods[j+6])/2,(mods[j+5]+Math.abs(mods[j+8]*mods[j+4]))/2)
   if(l<=r)bounds=[(l+r)/2,(b+t)/2,(n+f)/2,(r-l)/2,(t-b)/2,(f-n)/2]
  }
  return {obj,modules,bounds,n:mods.length/12,count:data.length/16,bytes:data.byteLength+mods.length*4}""")
replace('return {box,beam,tri,quad,upload}', 'return {box,beam,tri,quad,upload,module}')
replace('display(e.mesh)','display(e.mesh);displayModules(e.mesh)')
for obj in ['v','old']:
    a=f'gl.deleteBuffer({obj}.mesh.obj)'
    replace(a,'{'+a+f';if({obj}.mesh.modules)gl.deleteBuffer({obj}.mesh.modules)'+'}')
replace('vec3 world(){',"""layout(location=4) in vec4 detail;
       vec3 world(){
         if(motion.w>1.5){
           vec3 p=point*motion.xyz;
           float c=cos(pose.w),s=sin(pose.w);
           return pose.xyz+vec3(c*p.x-s*p.z,p.y+detail.x*p.x,c*p.z+s*p.x);
         }""")
replace('kind=tint.a;',"""kind=tint.a;
     if(motion.w>1.5){
       int c=int(detail.y);
       rgb=vec3(c>>16,(c>>8)&255,c&255)/255.;kind=detail.z;
     }""")
replace('if(kind==25.){',"""if(kind==29.){
  vec2 g=mat2(.93,.36,-.36,.93)*pos.xz*17.;
  g+=.27*vec2(sin(g.y*3.),sin(g.x*2.));
  float stone=random(floor(g));
  base*=1.+fade*(.51*(stone-.5)+.19*grain-.27*smoothstep(.35,.5,length(fract(g)-.5)));
 }
 if(kind==25.){""")
replace('function roadType(x,z){',local('surface.js')+'function roadType(x,z){')
replace('const y=earth(x,z)+deckLift(x,z)','const y=roadBase(x,z)+deckLift(x,z)')
replace('*.0196-earth(x,z)','*.0196-roadBase(x,z)')
section('  const offset=x>=128',' const nearRamp=',"""  const offset=(u,v)=>roadBase(u,v)-earth(u,v)+deckLift(u,v)+(typeof nominal==="number"?nominal:nominal(u,v));""")
replace('roadTop+.003+cushion(a,b)','roadTop+.003+cushion(a,b)+roadBase(a,b)-earth(a,b)')
replace('if(kind<0)return core(x,z)?originalGround(x,z):earth(x,z,1009)',"""if(kind<0){
  const [d,y]=railAt(x,z)
  if(d<1.65&&!(x>1953&&x<1979)&&!(x>157&&x<189))return y-.17
  return core(x,z)?originalGround(x,z):earth(x,z,1009)
 }""")
replace('0.8.2','0.8.3')
replace('Čelo patrové jednotky\',947,864.83,928,868','Čelo patrové jednotky\',998.4,875.1,982,879')
replace('function monitor(now){',"""let perfTime=0,perfFrames=0,perfFPS=0,drawMs=0
function monitor(now){
 if(now-perfTime>=1000){perfFPS=perfFrames*1000/(now-perfTime);perfFrames=0;perfTime=now}
""")
replace('function draw(){\n   const span=', 'function draw(){\n   const started=performance.now();perfFrames++;const span=')
replace(" $('mode').textContent=flight?", """ drawMs=performance.now()-started
 const info=$('perf')
 if(!info.hidden&&window.playStats)info.textContent=perfFPS.toFixed(1)+' FPS  ·  CPU '+drawMs.toFixed(1)+' ms  ·  '+scenery.size+' polí  ·  '+((playStats.bytes+playStats.landBytes)/1048576).toFixed(1)+' MiB  ·  '+playStats.instances+' instancí'
 $('mode').textContent=flight?""")
replace('window.playStats={id,','window.playStats={id,fps:perfFPS,drawMs,frameMs:elapsed,instances:[...scenery.values()].reduce((s,e)=>s+e.mesh.n,0),')
replace('<dialog id="help">','<div id="perf" style="position:fixed;top:56px;left:8px;z-index:10;background:#102625eb;padding:8px;color:white;font:13px monospace" hidden></div><dialog id="help">')
replace("if(e.code==='Escape'&&!mapDialog.open", """if(e.code==='F3'){e.preventDefault();$('perf').hidden=!$('perf').hidden;dirty=true;return}
    if(e.code==='Escape'&&!mapDialog.open""")
replace('<button id="restart">','<p>J · CityElefant　 E · nástup　 G · odjezd　 F3 · výkon</p><button id="restart">')
exec(local('town.py'))
exec(local('integrate083.py'))
(output/'Strancice_V083core.html').write_text(s,'utf8')
replace('for(const row of extraStops){',"""extraStops.push(['S9 • Nastoupit do CityElefantu',951.96,875.55,952,879,.018],
 ['S9 • Čelo soupravy',1007.1,874.43,992,879,.024],['S9 • Pohled na stanici',987,862,950,879,-.30,null,10])
for(const row of extraStops){""")
replace('function jump(i){if(ride)return;',"""function jump(i){if(ride||train.inside)return;
 if(i>=70&&i<=72&&!drivingNow)train.station();""")
replace('function begin(){if(ride)return;', 'function begin(){if(ride)return;train.station();')
replace('function fly(){if(ride)return;', 'function fly(){if(ride||train.inside)return;')
replace('function enter(){if(ride)return;', 'function enter(){if(ride||train.use())return;')
replace('function requestLift(){', 'function requestLift(){if(train.inside)return;')
replace('function streetCar(){','function streetCar(){if(train.inside)return;')
replace('if(deck===null&&blocked(a,b))','if(deck===null&&(blocked(a,b)||train.block(a,b,0)))')
replace('function occupied(a,except){','function occupied(a,except){if(train.block(a.x,a.s,2.1))return true;')
replace('alt=(deck??height(x,s))+1.72+flight','alt=train.inside?train.eye:(deck??height(x,s))+1.72+flight')
replace('drawActors(span);showGate','drawActors(span);train.draw([ex,ey,es],f,r,vUp,lensX,lens,span);showGate')
replace("if(e.code==='KeyT'", "if(train.key(e))return;if(e.code==='KeyT'")
replace('animateLift(dt);if(!ride&&!drivingNow&&(a||b))','animateLift(dt);train.step(dt,a,b,rate);if(!ride&&!drivingNow&&!train.inside&&(a||b))')
replace('window.playStats={id,','window.playStats={id,rail:train.stats(),')
replace(" $('place').disabled=drivingNow"," $('place').disabled=drivingNow||train.inside")
replace("for(let i=0;i<11;i++)m.box(x,y+1.24+i*.49,z,.13,.5,.13,i%2?0xf9eed5:0xb53128)","// Animated arms are attached at these pivots.")
replace("Vyber místo ve spodní liště.","J otevře S9 na Mnichovice, K na Světice, G zkrátí čekání na odjezd. E nastupuje a vystupuje, C ovládá sezení, Q vede po schodech. Vyber místo ve spodní liště.")
replace(' jump(0);quality(1);begin();',"""const train=await (async function(unit,line){
"""+'\n'.join(read(f) for f in ['track.js','coach.js','render.js','sound.js','ride.js'])+"""
})("""+read('unit471.json')+','+json.dumps(route)+""")
 jump(0);quality(1);begin();""")
replace('</style></head>',read('panel.css')+'</style></head>')
replace('<div hidden id="checkpoint">','<div id="service" hidden></div><div hidden id="checkpoint">')
(output/'Strancice_V083.html').write_text(s,'utf8')
