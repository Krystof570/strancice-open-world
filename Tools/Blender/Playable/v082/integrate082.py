def apply(page,here):
    def patch(a,b):
        nonlocal page
        if a not in page:raise ValueError(a)
        page=page.replace(a,b)
    def read(name):return (here/name).read_text('utf8')
    from facade import install
    install(patch)
    patch('V0.8.1','V0.8.2')
    patch('STRANČICE   /   0.8.1','STRANČICE   /   0.8.2')
    patch('0xe3e1d5]', '0xe3e1d5,0x897a59]')
    patch('26,23,27,23,0]', '26,23,27,23,0,26]')
    patch('if(k===8)continue','if(k>=8)continue')
    patch('if(kind===8)continue','if(kind>=8)continue')
    patch('const offset=walk?', 'const offset=kind===9?(a,b)=>Math.max(earth(a,b,1009)+.012,spec.lake[4]+.004)-earth(a,b):walk?')
    patch('drape(m,cell,.035,0x335559,3)', '''{
    const [l,t,r,b,y]=spec.lake
    if(ring[0][0]>=l&&ring[0][0]<=r&&ring[0][1]>=t&&ring[0][1]<=b){
     const surface=cell.map(([a,,c])=>[a,y,c])
     for(let i=2;i<surface.length;i++)m.tri(surface[0],surface[i-1],surface[i],0x325957,3)
    }else drape(m,cell,.035,0x335559,3)
   }''')
    patch('function program(vs,fs)',read('clearance.js')+'\nfunction program(vs,fs)')
    patch('tile.props.push([a,b,u,v,1.12,hedge?.42:.26])','''const envelope=[a,b,u,v,1.12,hedge?.42:.26]
    if(overlapsPaving(...envelope))continue
    tile.props.push(envelope)''')
    patch('!byRoad(a,b,name))tree','!byRoad(a,b,name)&&!overlapsPaving(a,b,1,0,.25,.25))tree')
    patch('1273+side*2.39','side<0?1267.94:1275.84')
    patch('post(x,z,3.22,.13,0x6a6b69)','post(x,z,3.22,.13,0x6a6b69);fixedWalls.push([x,z,1,0,.37,.38],[x+side*.61,z,1,0,.19,.2])')
    patch('1273-side*1.41,z+side*1.45,.14','side<0?1274.47:1270.12,z+side*1.45,side<0?-.12:.16')
    patch('paint(0,0,5.63,.24','paint(0,0,2.77,.24')
    patch('for(const d of [-.718,.718])band(d-.057,d+.057,.159,0x939899)', '''const crossing=Math.abs(x-1273)<5.2&&Math.abs(z-881)<5
    if(crossing){
     for(const [a,b] of [[-1.52,-.81],[-.59,.59],[.81,1.52]])band(a,b,.153,0x484645,22)
     for(const side of [-1,1])band(side*.61,side*.69,.151,0x201e1c)
    }
    for(const d of [-.718,.718])band(d-.047,d+.047,.159,0xb5b6b4)''')
    patch('if(near){\n     for(const e of [t,(q+t)/2])','if(near&&!crossing){\n     for(const e of [t,(q+t)/2])')
    patch('const t=clamp(d/1.26','''if(Math.abs(z-620.56)<7&&Math.abs(x-1180.49)<8)d=Math.min(d,Math.abs(z-620.56)-2.9)
 const t=clamp(d/1.26''')
    patch(' jump(0);quality(1);begin();',read('places.js')+'\n'+read('unit.js')+'\n'+read('town.js')+'\n jump(0);quality(1);begin();')
    i=page.index(' // The grass island')
    page=page[:i]+page[page.index(' post(894.58',i):]
    patch('0,1.46,y+2.82','0,1.64,y+2.82')
    patch("core(a+32,b+32)&&!spec.paving","core(a+32,b+32)&&a>642&&a+32<1044&&b>746&&b+32<1204&&!spec.paving")
    patch("for(const row of extraStops){",read("stops.js")+"\nfor(const row of extraStops){")
    patch("if(!clear(a,b)||activeCars()", "if(!clear(a,b)||blocked(a,b)||activeCars()")
    patch('Math.hypot(x-d.a,s-d.b)<span+d.r','Math.hypot(x-d.a,s-d.b)<Math.min(span+d.r,d.range??Infinity)')
    patch('if(j>=L*.42&&j<L*.42+3.1)continue','''if(j>=L*.42&&j<L*.42+3.1){
     // A recessed paired gate is generated at both levels of detail.
     if(high){
      const [x,z]=point(j,offset+.38)
      if(passable(x,z)&&!overlapsPaving(x,z,u,v,1.02,.16)){
       const y=height(x,z)
       for(const side of [-1,1]){
        m.box(x+side*.495*u,y+.88,z+side*.495*v,.958,1.58,.084,0x535756,yaw,24)
        m.box(x+side*.495*u,y+1.68,z+side*.495*v,.972,.064,.125,0x363937,yaw)
       }
       tile.props.push([x,z,u,v,.993,.142])
      }
     }
     continue
    }''')
    patch('function earth(x,z,rows=0)',read('bridge.js')+'\nfunction earth(x,z,rows=0)')
    patch('const y=earth(x,z)\n if(kind<5)', 'const y=earth(x,z)+deckLift(x,z)\n if(kind<5)')
    patch('const offset=kind===9?', 'const nominal=kind===9?')
    patch('const nearRamp=walk', 'const offset=x>=128&&x<=192&&z>=512&&z<=640?(u,v)=>deckLift(u,v)+(typeof nominal==="number"?nominal:nominal(u,v)):nominal; const nearRamp=walk')
    patch('[b[0],b[1]-.02,b[2]],[a[0],a[1]-.02,a[2]]', '[b[0],b[1]+edgeLift(b[0],b[2])-.02,b[2]],[a[0],a[1]+edgeLift(a[0],a[2])-.02,a[2]]')
    patch('const t=2.75*j-1.375,h=base(t,0)', 'const t=2.75*j-1.375,h=base(t,0);if(overlapsPaving(...at(t,0),1,0,.26,.26))continue')
    patch('const d=t+1.375,y=base(d,0)', 'const d=t+1.375,y=base(d,0);if(overlapsPaving(...at(d,0),Math.cos(1.9),Math.sin(1.9),1.48,.32))continue')
    return page
