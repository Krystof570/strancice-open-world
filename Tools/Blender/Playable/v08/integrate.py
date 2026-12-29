from land import pack
def expand(patch,insert,read,section):
    patch("function height(x,s){","function centreHeight(x,s){")
    insert("const W=853","const dem=new Uint16Array(await unzip(spec.region.raw));")
    insert("function program(vs,fs)",read('land.js')+'\n'+read('surfaces.js'))
    section('const clear=(a,b)=>','// Separate height layer','const clear=passable;')
    patch('641.1,1044.9','0.6,2015.4')
    patch('north+12.1,1203.9','0.6,2015.4')
    section('float border=min','float fog=max','float border=min(min(pos.x,2016.-pos.x),min(pos.z,2016.-pos.z));')
    patch('stream(span)\n', 'stream(span);streamLand(span)\n')
    patch('renderCentre(105);','renderLand(105);renderCentre(105);')
    patch('renderCentre(span);','renderLand(span,f);renderCentre(span);')
    patch('dirty=false;', 'dirty=landRevision>0;')
    patch('pending,revision}', 'pending:pending+landRevision,revision,land:scenery.size,landBytes:[...scenery.values()].reduce((a,v)=>a+v.mesh.bytes,0)}')
    section('function paintMap(){','function updateTrip()',read('map.js'))
    patch('width="426" height="484"','width="1008" height="1008"')
    patch('630+(event.clientX-rect.left)*event.currentTarget.width','(event.clientX-rect.left)*2016')
    patch('north+(event.clientY-rect.top)*event.currentTarget.height','(event.clientY-rect.top)*2016')
    patch('nearest=null,radius=12','nearest=null,radius=33')
    patch('for(const path of paths){cx.beginPath();', 'for(const path of paths){if(path.length===2&&Math.hypot(path[0][0]-x,path[0][1]-s)>165)continue;cx.beginPath();')
    patch("spec.streets,'#53716f'", "localWays(x,s),'#53716f'")
    patch("if(deck===null&&[car,...activeCars()]", "if(deck===null&&blocked(a,b))return false;\n     if(deck===null&&[car,...activeCars()]")
    patch('window.playStats={','window.playStats={id,traffic:activeCars().map(t=>[t.x,t.s]),walkers:activeWalkers().map(t=>t.d),')
    insert('places.forEach(([name,a,b],i)=>{',read('places.js'))
    insert(' jump(0);quality(1);begin();',read('streets.js'))
    patch('const ranges=[56,78,112,154],widths=[640,840,1152,1580]', 'const ranges=[50,70,112,154],widths=[576,752,1152,1580]')
    patch('distance>[12,22,42,70]', 'distance>[7,15,42,70]')
    patch('gl.disable(gl.DEPTH_TEST);gl.useProgram(sky);','gl.disableVertexAttribArray(0);gl.disableVertexAttribArray(1);gl.disable(gl.DEPTH_TEST);gl.useProgram(sky);')
    patch('const wanted=[]','const wanted=[];frontToBack(x,s)')
    section('function renderTile(key){','function stream(span){',read('batch.js'))
    patch('gl.deleteBuffer(mesh.obj)','dispose(mesh)')
    patch('...buffer(data),low','...indexed(data,key,low),low')
    patch('v+(m.count||0)*10','v+(m.bytes||(m.count||0)*10)')
    patch('renderTile(start);\n   }\n   renderLand(span,f);', '''renderTile(start,(a,h,b,radius)=>{
        const dx=a-ex,dy=h-ey,ds=b-es
        const dot=p=>dx*p[0]+dy*p[1]+ds*p[2],d=dot(f)
        return d+radius>.09&&d<span+radius&&Math.abs(dot(r))*lensX<d+radius*normX&&Math.abs(dot(vUp))*lens<d+radius*normY
      });
   }
   renderLand(span,f);''')
    insert('function stream(span){',"""let sortX=-Infinity,sortS=-Infinity
function frontToBack(a,b){
 if(Math.abs(a-sortX)+Math.abs(b-sortS)<5)return
 sortX=a;sortS=b
 const score=([u,,v])=>(a-u)**2+(b-v)**2
 tiles.sort((p,q)=>score(p)-score(q))
}""")
