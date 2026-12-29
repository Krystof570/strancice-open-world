import sys,json

def apply083(s,here,output):
    city=here.parent/'v081/city'
    sys.path.insert(0,str(city))
    from insert import install
    def read(name):return (here/name).read_text('utf8')
    def patch(a,b):
        nonlocal s
        if a not in s:raise ValueError(a)
        s=s.replace(a,b)
    patch('V0.8.2','V0.8.3')
    patch('STRANČICE   /   0.8.2','STRANČICE   /   0.8.3')
    patch((here.parent/'v082/unit.js').read_text('utf8').strip(),'')
    patch(s[s.index('function drawWays('):s.index('function roof(m,ring')],read('rail.js')+'\n'+read('land.js')+'\n')
    patch('&&!spec.paving.tiles[i+128*j]', '&&!railCells.has(i+128*j)&&!spec.paving.tiles[i+128*j]')
    patch('function height(x,z){','''function height(x,z){
 if(onPlatform(x,z))return platformY(x)
 const elevated=stepHeight(x,z)
 if(elevated!==null)return elevated
 const bed=railSample(x,z,1.67)
 if(bed&&!(Math.abs(z-881)<12&&Math.abs(x-1273)<7)&&!(Math.abs(x-173)<6&&Math.abs(z-602)<25))return bed[0]-.14''')
    patch('height(x+a,s+b)-height(x-a,s-b)','height(x+a,s+b,y)-height(x-a,s-b,y)')
    patch('driving(spec.route,clear,height,hitsWall)','driving(spec.route,clear,bodyHeight,hitsWall)')
    patch('v.x,height(v.x,v.s)+.03','v.x,bodyHeight(v.x,v.s,v.y)+.03')
    patch('height(x,s)+[3.1,1.23,8]', 'bodyHeight(x,s,car.y)+[3.1,1.23,8]')
    patch('if(kind==25.){','''if(kind==30.){
   vec2 st=pos.xz*17.;
   vec2 b=floor(st);
   float noise=random(b);
   float side=abs(fract(st.x+.46*noise)-.5)+abs(fract(st.y+.38*noise)-.5);
   base*=1.+fade*(.46*(noise-.5)+.22*grain-.26*smoothstep(.57,.74,side));
  }
  if(kind==25.){''')
    patch('tree(m,x,z,5+(i%5),i)','grove(m,x,z,5+(i%5),i)')
    patch('if(passable(x,z)&&!byRoad(x,z,null))tree','if(plantSite(x,z)&&!byRoad(x,z,null))tree')
    patch('if(!passable(a,b)||byRoad(a,b,name))continue','if(!passable(a,b)||byRoad(a,b,name)||railSample(a,b,2.4))continue')
    patch('1014,847.37],[1036,847.66','1014,846.48],[1036,846.88')
    patch('1042,847.83],[1051,848.04','1042,846.96],[1051,847.08')
    patch(' jump(0);quality(1);begin();',read('areas.js')+'\n jump(0);quality(1);begin();')
    # Supply the QA loader with exactly the same map but no asynchronous train instantiation.
    (output/'Strancice_V083core.html').write_text(s,'utf8')
    def file(name):
        text=(city/name).read_text('utf8')
        if name=='track.js':
            text=text.replace('along(950),end=along(1404)','along(958),end=along(1900)')
            text=text[:text.index('const heightsRail=')]+'''const heightsRail=line.map(p=>railMap.get(xyKey(p)))
if(!heightsRail.every(Number.isFinite))throw Error("Chybí výška koleje")
'''+text[text.index('function track(t)'):]
            text=text[:text.index('function advance(dt)')]+read('service.js')+'\n'+text[text.index('function block(a,b,r)'):]
            text=text.replace('if(arms>.2&&Math.abs(a-1273)<4.4+r','if(arms>.2&&Math.abs(a-(b<881?1271.6:1272.3))<3.72+r')
        if name=='render.js':
            text=text.replace('1273+side*2.39','side<0?1267.94:1275.84').replace('j*.47,v=u+.476','j*.66,v=u+.67')
        if name=='ride.js':
            text=text.replace("if(e.code==='KeyJ'&&!ride&&!drivingNow&&!rider){if(!e.repeat)jump(62);return true}","if(['KeyJ','KeyK'].includes(e.code)&&!ride&&!drivingNow&&!rider){if(!e.repeat){jump(70);dir=e.code==='KeyK'?-1:1}return true}").replace("'KeyJ','KeyQ'","'KeyJ','KeyK','KeyQ'")
            text=text.replace("dir>0?'Směr Mnichovice':'Směr Strančice'","phase==='in'?'Směr Strančice':dir>0?'Směr Mnichovice':'Směr Světice'")
            text=text.replace("if(phase==='out'&&rider)","if(phase==='out'&&dir>0&&rider)").replace("label+='　09:56'","label+=dir>0?'　09:56':'　← Praha'")
            text=text.replace('yaw=.01;pitch=0','yaw=3.14;pitch=0')
        return text
    s=install(s,file,[])
    patch('})('+file('unit471.json')+',[])','})('+file('unit471.json')+',spec.rail83.line)')
    patch('i>=62&&i<=64','i>=70&&i<=72')
    patch('943.96,875.13,944,879','951.96,875.55,952,879')
    patch('999.1,874.43,984,879','1007.1,874.43,992,879')
    patch('J otevře scénář S9 u nástupiště.', 'J otevře S9 směrem na Mnichovice, K na Světice. G zkrátí čekání na odjezd.')
    patch('Čelo patrové jednotky', 'Prostřední koleje')
    patch('947,864.83,928,868','947,864.83,963,879')
    (output/'Strancice_V083.html').write_text(s,'utf8')
    print('V083 bytes',len(s.encode('utf8')))
