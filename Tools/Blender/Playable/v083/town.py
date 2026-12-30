section('function verges(','function nearHomes(',local('fences.js'))
replace(' tile.props.length=0',' // Prepared once for consistent collisions even outside the camera.')
replace('if(kind==7. && mod',"""if(kind==30.){
       vec2 chain=vec2(pos.x+pos.z,pos.y)*14.;
       if(min(abs(fract(chain.x+chain.y)-.5),abs(fract(chain.x-chain.y)-.5))>.064)discard;
     }
     if(kind==7. && mod""")
replace('function saveWalk(){if(ride)', 'function saveWalk(){if(ride||train.inside)')
replace('function loadWalk(){if(ride)return;', 'function loadWalk(){if(ride)return;train.station();')
replace(' jump(0);quality(1);begin();',local('districts.js')+'\n jump(0);quality(1);begin();')
# Extend the B-spline at the boundary with a linear continuation of its tangent.
replace('const a=clamp(x*.5,1,1006.99999),b=clamp(z*.5,1,1006.99999)',"""if(x<2)return roadBase(2,z)+(2-x)*(roadBase(2,z)-roadBase(3,z))
 if(z<2)return roadBase(x,2)+(2-z)*(roadBase(x,2)-roadBase(x,3))
 if(x>2014)return roadBase(2014,z)+(x-2014)*(roadBase(2014,z)-roadBase(2013,z))
 if(z>2014)return roadBase(x,2014)+(z-2014)*(roadBase(x,2014)-roadBase(x,2013))
 const a=Math.min(x*.5,1006.99999),b=Math.min(z*.5,1006.99999)""")
import sqlite3,grade
import shapely as sh
db=sqlite3.connect((root/'Geo/Processed/strancice_osm.gpkg').as_uri()+'?mode=ro',uri=True)
ways={int(i):l for l,n,k,m,i in grade.read(db,'roads')}
def line(segments,offset=0):
    path=sh.line_merge(sh.MultiLineString([list(ways[i].coords) for i in segments]))
    if offset:path=path.offset_curve(offset)
    return [[round(p.x,3),round(p.y,3)] for p in (path.interpolate(float(i)) for i in range(5,int(path.length)-4))]
corridors=[[27659819],[38280861],[38281421],[171880194],[334454303],[1518976252,1518976253],[1518760606,1518760607],[39380409,171880191]]
crossing=[list(ways[27659870].coords)+[(1272.64,883.53),(1273.48,878.58)]+list(ways[219507262].coords)]
joined=sh.LineString(crossing[0])
ways[-1]=joined
corridors.append([-1])
paths=[line(ids) for ids in corridors]
walks=[line([i],f) for i,f in [(1518976252,3.8),(171880194,-3.9),(27659819,-3.9)]]
replace('const activeCars=()=>',local('traffic.js').replace('/*CORRIDORS*/',json.dumps(paths,separators=(',',':'))).replace('/*WALKS*/',json.dumps(walks,separators=(',',':')))+'\nconst activeCars=()=>')
replace(' sim+=dt\n const cars=', ' sim+=dt;regionalTick(dt)\n const cars=')
replace('return [car,...activeCars()].some(b=>', 'return [...localTraffic].some(b=>distanceTo(a,b)<(b.bus?7:4.7))||[car,...activeCars()].some(b=>')
replace('const vehicles=[car,...activeCars()]','drawBus(span);const vehicles=[car,...activeCars(),...localTraffic.filter(e=>!e.bus)]')
replace('activeWalkers().map(pedestrian).filter(visible)','activeWalkers().map(pedestrian).concat(localWalk).filter(visible)')
replace("traffic:activeCars().map", "districtCars:localTraffic.map(e=>[e.x,e.s,e.v]),districtWalk:localWalk.length,traffic:activeCars().map")
replace('if([car,...cars].every(v=>distanceTo(next,v)>2.35)&&clear(next.x,next.s))', 'if(!train.block(next.x,next.s,.35)&&[car,...cars,...localTraffic].every(v=>distanceTo(next,v)>2.35)&&clear(next.x,next.s))')
# Remove the legacy draped motorway where an independent slab now sits above the road.
replace('if(kind==7. && mod',"""if((kind==22.||kind==0.)&&pos.y<32.45&&abs(pos.x-266.4)<21.&&abs(pos.z-1799.)<17.){
       vec2 p=pos.xz-vec2(266.4,1799.);
       if(abs(dot(p,vec2(.974,.226)))>3.18&&abs(dot(p,vec2(-.383,.924)))<13.4)discard;
     }
     if(kind==7. && mod""")
# Do not hide supports on the separate deck.
replace('(kind==22.||kind==0.)&&pos.y<32.45','kind==22.&&pos.y<32.45')
replace("if(ride)return;\n if(drivingNow||nearest()", "if(ride||train.inside)return;\n if(drivingNow||nearest()")
replace("if(e.code==='KeyR'){if(drivingNow)", "if(e.code==='KeyR'){if(train.inside)return;if(drivingNow)")
# A few distant trees behind unobstructed boundaries. No pass over fenced driveways.
replace('const yaw=Math.atan2(v,u),W=2*w-.232',"""if(!gate&&Math.abs(Math.floor(x*53+z*11))%7===1){
   const f=roadType(x-3.1*v,z+3.1*u)>=0?-1:1
   const a=x-1.6*v*f,b=z+1.6*u*f
   if(passable(a,b)&&!overlapsPaving(a,b,1,0,1.12,1.12))tree(m,a,b,4+kind%3,kind+11)
  }
  const yaw=Math.atan2(v,u),W=2*w-.232""")
# Refine draping over steep transverse slopes of the motorway cutting.
replace('for(let i=2;i<p.length;i++)m.tri(p[0],p[i-1],p[i],color,kind)',"""function face(a,b,c,depth){
   if(depth>0){
    const mid=(p,q)=>{const u=(p[0]+q[0])/2,v=(p[2]+q[2])/2;return [u,fn(u,v)+(typeof h==='function'?h(u,v):h),v]}
    const u=mid(a,b),v=mid(b,c),w=mid(c,a)
    for(const t of [[a,u,w],[b,v,u],[c,w,v],[u,v,w]])face(...t,depth-1)
   }else m.tri(a,b,c,color,kind)
  }
  for(let i=2;i<p.length;i++)face(p[0],p[i-1],p[i],Math.abs(p[0][0]-266)<25&&Math.abs(p[0][2]-1799)<24?2:0)""")
