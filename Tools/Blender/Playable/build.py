from route import *
from shapely.ops import linemerge
walk=here.parent/'Walk'
folder=root/'Saved/Walk'
encode=lambda b:base64.b64encode(gzip.compress(b,3,mtime=0)).decode()
spec=json.loads(source.split('const spec=')[1].split(';',1)[0])
spec['route']=track
spec['streets']=[np.array(g.coords).round(1).tolist() for g,m in roads.values() if g.intersects(axis.envelope.buffer(250))]
paths={int(m['osm_id']):g.geoms[0] for g,m in features(GEO/'strancice_osm.gpkg','paths')}
cross=next(g for g,m in features(GEO/'strancice_osm.gpkg','public_features') if int(m['osm_id'])==13902349864)
line=LineString(list(paths[1525239651].coords)+list(cross.coords)+list(paths[1525239652].coords))
# Select continuous walking space on both sides of the crossing.
pivot=line.project(cross)
sidewalk=[]
for d in np.arange(-65,31):
    p=line.interpolate(pivot+d)
    a,b=np.rint((np.array(p.coords[0])-[630,732])*8).astype(int)
    if blocked[b,a]:print('blocked foot',d)
    sidewalk.append([round(p.x,3),round(p.y,3)])
spec['pavement']=sidewalk
geo=np.fromfile(folder/'geometry.bin','u1').reshape(-1,3,10)
spec['chunks']={}
for a,h,b,r,k,n in spec['tiles']:
    part=geo[k//3:(k+n)//3]
    v=np.ascontiguousarray(part[:,:,:6]).view('<u2').astype(float)/[128,512,128]
    mag=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    spec['chunks'][k]=[encode(part.tobytes()),encode(part[mag>.055].tobytes())]
person=[]
def box(center,size,color,kind):
    for axis0 in range(3):
        for sign in (-1,1):
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
                q=center+np.roll([sign,i,j],axis0)*np.array(size)/2
                person.append(np.rint((q+3)*4096).astype('<u2').tobytes()+bytes([*color,kind]))
for side in [-1,1]:
    box([0,.11*side,.44],[.19,.17,.88],[42,56,74],11+side)
    box([0,.26*side,1.14],[.14,.14,.59],[181,92,42],11-side)
box([0,0,1.14],[.33,.43,.69],[195,100,47],0)
box([0,0,1.62],[.25,.25,.3],[193,145,111],0)
box([0,0,1.76],[.26,.27,.12],[55,41,33],0)
spec['models']={'car':encode((folder/'lipa.bin').read_bytes()),'person':encode(b''.join(person))}
js=(walk/'walk.js').read_text('utf8')
def replace(a,b):
    global js
    assert a in js,a
    js=js.replace(a,b)
def between(a,b,content):
    global js
    js=js[:js.index(a)]+content+'\n'+js[js.index(b,js.index(a)):]
def read(name):return (here/name).read_text('utf8')
between('const [geo,grid]','const W=','const grid=await unzip("__GRID__");')
replace('geo.byteLength!==spec.triangles*30||','')
between('const buf=','const light=unit',read('stream.js'))
replace('   layout(location=1) in vec4 tint;', '')
replace('   vec3 world(){return',"""   layout(location=2) in vec4 pose;
   layout(location=1) in vec4 tint;
   layout(location=3) in vec4 motion;
   vec3 world(){
     if(motion.w>.5){
       vec3 q=point/4096.-3.;
       if(motion.z>0. && tint.a>=10.)q.x+=sin(motion.z)*(tint.a-11.)*.18;
       float c=cos(pose.w),s=sin(pose.w);
       return pose.xyz+vec3(s*q.x-c*q.y,q.z+motion.x*q.x,-c*q.x-s*q.y);
     }
     return""")
replace('kind=tint.a;','''kind=tint.a;
     if(kind==9. && motion.y>0.)rgb=motion.y==1.?vec3(.75,.24,.14):motion.y==2.?vec3(.6,.65,.66):vec3(.8,.66,.29);''')
replace('gl.drawArrays(gl.TRIANGLES,start,count);','renderTile(start);')
replace('if(Math.hypot(x-anchor[0],s-anchor[2])>39)cast();',"""const span=ranges[profile]*(flight?1.6:1);
   stream(span)
   if(Math.hypot(x-anchor[0],s-anchor[2])>30||(revision!==shadowRev&&performance.now()-lastShadow>380)){
      cast();shadowRev=revision;lastShadow=performance.now()
   }""")
between('const ratio=eco?', 'let w=Math.max','const ratio=Math.min(devicePixelRatio,widths[profile]/innerWidth,widths[profile]*.75/innerHeight);')
replace(',span=flight?(eco?180:250):(eco?98:152)','')
replace('const vUp=cross(r,f);',"""const vUp=cross(r,f);
   let ex=x,es=s,ey=alt
   if(drivingNow){
     const back=[6,-1.92,9][camera]
     ex=x-sin*back;es=s+cos*back
     ey=Math.max(height(ex,es)+1.15,height(x,s)+[3.1,1.23,8][camera])
   }""")
replace('eye:[x,alt,s]','eye:[ex,ey,es]')
replace('let dx=a-x,dy=mid-alt,ds=b-s','let dx=a-ex,dy=mid-ey,ds=b-es')
replace("   $('needle').style", "   drawActors(span);showGate(ex,ey,es,f,r,vUp,lensX,lens);hud();\n   $('needle').style")
replace("const saveKey=spec.photo?'strancice-walk-v076-save':'strancice-walk-v075-save'","const saveKey='strancice-play-v077'")
replace('{version:1,deck','{version:1,car,drivingNow,camera,gate,laps,elapsedLap,best,profile,gain:$(\"gain\").value,mouseGain:$(\"mouseGain\").value,auto,deck')
replace('if(saved.version!==1||',"""if(saved.version!==1||!saved.car||!road.fit(saved.car)||!Number.isInteger(saved.camera)||saved.camera<0||saved.camera>2||
     !Number.isInteger(saved.gate)||saved.gate<1||saved.gate>8||!Number.isInteger(saved.profile)||saved.profile<0||saved.profile>3||
     ![saved.best,saved.elapsedLap,saved.laps].every(v=>Number.isFinite(v)&&v>=0)||
     typeof saved.drivingNow!=='boolean'||""")
replace('   jump(saved.id);','   drivingNow=false;jump(saved.id);')
replace('setQuality(saved.eco);',"""Object.assign(car,road.spawn(),{x:saved.car.x,s:saved.car.s,y:saved.car.y})
   drivingNow=saved.drivingNow;camera=saved.camera;gate=saved.gate;laps=saved.laps;elapsedLap=saved.elapsedLap;best=saved.best
   $('gain').value=saved.gain;$('mouseGain').value=Number.isFinite(+saved.mouseGain)?clamp(+saved.mouseGain,.3,2.5):1;auto=$('adaptive').checked=saved.auto;quality(saved.profile)
   if(drivingNow)sync();dirty=true""")
replace('function jump(i){',"function jump(i){if(drivingNow)return message('Nejdřív vystup');")
replace('function fly(){',"function fly(){if(drivingNow)return;")
replace('if(!flight){\n     const h=height(a,b);',"""if(!flight){
     if(deck===null&&[car,...activeCars()].some(v=>{
       const dx=a-v.x,ds=b-v.s
       return Math.abs(dx*Math.sin(v.y)-ds*Math.cos(v.y))<2.38&&Math.abs(dx*Math.cos(v.y)+ds*Math.sin(v.y))<1.17
     }))return false
     const h=height(a,b);""")
# Replace legacy inverted click-drag with normal desktop mouselook.
between(' canvas.onpointerdown=e=>{',' canvas.onpointercancel=',read('look.js'))
replace('function showMap(){','function showMap(){releaseLook();')
replace("reset();$('help').showModal()", "releaseLook();reset();$('help').showModal()")
replace('ex=x-sin*back;es=s+cos*back','ex=x-(camera===1?Math.sin(car.y):sin)*back;es=s+(camera===1?Math.cos(car.y):cos)*back')
replace('window.onblur=reset;',read('game.js')+"""\n window.onblur=()=>{releaseLook();reset();if(!menu.open&&!mapDialog.open&&!$('help').open)pause()};""")
replace("if(e.altKey||", """if(menu.open)return;
    if(e.code==='Escape'&&!mapDialog.open&&!$('help').open){e.preventDefault();pause();return}
    if(e.altKey||""")
replace("if(e.code==='KeyR'){jump(id);return}", """if(e.code==='KeyE'&&!flight&&!e.repeat){enter();return}
    if(e.code==='KeyC'&&drivingNow&&!e.repeat){$('camera').click();return}
    if(e.code==='Space')e.preventDefault()
    if(e.code==='KeyR'){if(drivingNow)recover();else jump(id);return}""")
replace("if(mapDialog.open||$('help').open)return;", "if(mapDialog.open||$('help').open||menu.open)return;monitor(now);")
replace('   if(a||b){','   tick(dt,a,clamp(b*Number($(\'gain\').value),-1,1));if(!drivingNow&&(a||b)){')
replace(' jump(0);draw();',' jump(0);quality(1);begin();draw();menu.showModal();')
replace("if(mapDialog.open||$('help').open||menu.open)return;monitor(now);","if(mapDialog.open||$('help').open||menu.open){if(dirty)draw();return}monitor(now);")
replace('vec3(.32,.33,.34),.28','vec3(.30,.32,.34),.85')
replace('const canvas=',"places.push(['Start • Revoluční',735.55,1000.87,738.86,1002.28,-.24]);\nconst canvas=")
replace('ctx.putImageData(mapBackground,0,0);','''ctx.putImageData(mapBackground,0,0);
   ctx.beginPath();ctx.strokeStyle='#c8fd81';ctx.lineWidth=2.3
   for(const [a,b] of spec.route)ctx.lineTo(a-630,b-north)
   ctx.closePath();ctx.stroke();
   ctx.fillStyle='#57c7ff';ctx.fillRect(car.x-634,car.s-north-4,8,8)''')
replace("/*SCENE*/null",json.dumps(spec,separators=(',',':')))
replace('__GRID__',grid)
html=(walk/'walk.html').read_text('utf8').replace('height="412"','height="484"').replace('/*CODE*/',read('drive.js')+'\n'+js)
html=html.replace('<script>',read('panel.html')+'<script>').replace('3D PROCHÁZKA','OPEN WORLD').replace('Strančice · Procházka centrem','Strančice · První okruh')
html=html.replace('Táhnutím se rozhlížej','Klikni do scény a pohybuj myší').replace('Táhni myší pro rozhlížení','Klikni do scény pro rozhlížení').replace('Táhni po obraze pro změnu směru.','Klikni do scény a pohybuj myší bez držení tlačítka. Esc uvolní kurzor. Na dotykovém displeji táhni prstem.')
out=root/'Saved/Review/Strancice_V0771.html'
out.write_text(html,encoding='utf8')
print(out.stat().st_size)
