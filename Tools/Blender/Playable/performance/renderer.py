"""Reduce geometry submission and reuse temporary render resources."""
import math

def apply(p):
    p.replace("renderLand(span,f,inView);renderCentre(span,inView);renderLifts();",
              "renderLand(span,f,inView);renderCentre(span,inView);renderLifts(inView);")
    p.replace("drawActors(span);train.draw", "drawActors(span,inView);train.draw")
    p.replace("function drawActors(span){", "function drawActors(span,inView){")
    p.replace("drawBus(span);const vehicles", "drawBus(span,inView);const vehicles")
    p.replace(".filter(([v,i])=>visible(v)&&(i||!drivingNow||camera!==1))",
              ".filter(([v,i])=>visible(v)&&(i||!drivingNow||camera!==1)&&inView([v.x,height(v.x,v.s)+1,v.s,3,2,3]))")
    p.replace("instances(personMesh,crowd.map",
              "instances(personMesh,crowd.filter(v=>inView([v.x,(v.h??height(v.x,v.s))+1,v.s,1,1.3,1])).map")
    p.replace("function drawBus(span){", "function drawBus(span,inView){")
    p.replace("if(!r.bus||Math.hypot(r.x-x,r.s-s)>span+5)continue",
              "if(!r.bus||Math.hypot(r.x-x,r.s-s)>span+5||!inView([r.x,height(r.x,r.s)+1.5,r.s,5.1,3,5.1]))continue")
    p.replace("function renderLifts(){","function renderLifts(inView){")
    p.replace("display(liftMesh)","if(inView(liftMesh?.bounds))display(liftMesh)")
    p.replace("environment.uniforms(shader,canvas.width,canvas.height)","""const inView=viewTest(eye,f,r,up,lx,ly,span+18)
 const carVisible=([a,b,c,heading])=>inView([a,b+2.7,c,
  Math.abs(Math.cos(heading))*14.6+2.4,4.1,Math.abs(Math.sin(heading))*14.6+2.4])
 if(!poses.some(carVisible))return
 environment.uniforms(shader,canvas.width,canvas.height)""")
    p.replace("if((p[0]-eye[0])*f[0]+(p[1]+2.4-eye[1])*f[1]+(p[2]-eye[2])*f[2]<-14)continue",
              "if(!carVisible(p))continue")
    # Keep packed terrain tiles intact. Their bounding spheres cover all vertices of the tiles.
    p.replace("for(const [a,,b,radius,start,count]of spec.tiles)if(Math.hypot(x-a,s-b)<(far?295:132)+radius)renderTile(start);", "")
    p.replace("   renderLand(far?250:105,null,shadowVisible);", """   for(const [a,h,b,radius,start] of spec.tiles){
    if(Math.hypot(x-a,s-b)>=(far?295:132)+radius)continue
    const inside=(a,h,b,r)=>axes.every(([u,v,k],i)=>
     Math.abs((a-anchor[0])*u+(h-anchor[1])*v+(b-anchor[2])*k)<=limits[i]+r+.12);
    if(inside(a,h,b,radius))renderTile(start,inside);
   }
   renderLand(far?250:105,null,shadowVisible);""")
    # Cache the static minimap paths for the current neighbourhood. Actor markers
    # keep their current positions and the minimap retains the original clipping.
    p.replace("function hud(){liftHud();","""const radarPaths=new WeakMap()
function radarPath(roads){
 if(!radarPaths.has(roads)){
  const path=new Path2D()
  for(const [[a,b],...rest] of roads){path.moveTo(a,b);for(const q of rest)path.lineTo(...q)}
  radarPaths.set(roads,path)
 }
 return radarPaths.get(roads)
}
const routeOnRadar=[spec.route]
function hud(){liftHud();""")
    p.cut(" for(const [paths,color,width] of [[localWays"," const goal=spec.route", """ for(const [paths,color,width] of [[localWays(x,s),'#53716f',5],[routeOnRadar,'#c9fa86',2.4],[walking92,'#8be2e4',2.1]]){
   cx.strokeStyle=color;cx.lineWidth=width;cx.lineJoin='round'
   cx.stroke(radarPath(paths))
 }
""")
    p.replace("m.upload(liftMesh);liftChanged=false","m.upload(liftMesh,true);liftChanged=false")
    # The lift needs fresh bounds even with a reused buffer for visibility testing.
    p.replace("function upload(reuse){", "function upload(reuse,measureBounds=false){")
    p.replace("  if(!reuse){\n   let l=Infinity", "  if(!reuse||measureBounds){\n   let l=Infinity")
    # A packed tile reload must leave the previous LOD resident until the new buffer is valid.
    p.cut("function stream(span){", "const carMesh=buffer", p.read('stream.js')+'\n')
    p.replace(" for(const {a,b,k,near} of todo.slice(0,3)){", """ const started=performance.now()
 let built=0
 for(const {a,b,k,near} of todo.slice(0,3)){
  if(built&&performance.now()-started>6)break
  built++""")
    p.replace("landRevision=Math.max(0,todo.length-3)","landRevision=todo.length-built")
    # Same PCF kernel and tap counts. Precompute its rotation and radius
    # once in the builder rather than evaluating trig functions per fragment.
    spiral=[(math.cos(i*2.399963)*math.sqrt(i)*.85,
             math.sin(i*2.399963)*math.sqrt(i)*.85) for i in range(16)]
    taps="const vec2 shadowOffsets[16]=vec2[16]("+",".join(f"vec2({x:.9f},{y:.9f})" for x,y in spiral)+");"
    p.replace("float visibility(float nl){",taps+"\nfloat visibility(float nl){")
    p.cut("  float a=float(i)*2.399963;", "  sum+=texture(dark", "  vec2 q=shadowOffsets[i]*texel;\n")
    p.replace("float farLit=tier>=3&&edge<1.3?", "float farLit=tier>=3&&edge<1.3&&(edge>.409||sm.z<.0||sm.z>1.)?")
    # Batch shadow refreshes during a wave of sector uploads. Crossing the
    # origin threshold still refreshes the map immediately and at full size.
    p.replace("performance.now()-lastShadow>380",
              "performance.now()-lastShadow>((pending||landRevision)?1600:380)")
