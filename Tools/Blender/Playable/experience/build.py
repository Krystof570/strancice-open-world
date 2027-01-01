"""Install player, cabin, vehicle and character modules over assembled Gameplay."""
import argparse
from pathlib import Path
import sys
from importlib.util import module_from_spec,spec_from_file_location

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'performance'))
def read(name):return (HERE/name).read_text(encoding='utf-8')
spec=spec_from_file_location('experience_patch',HERE.parent/'performance'/'build.py')
patch_module=module_from_spec(spec)
spec.loader.exec_module(patch_module)

def build(source):
    p=patch_module.Patch(source)
    edit=p.replace
    edit('<title>Strančice Online · Život v obci</title>','<title>Strančice Online · Hráč a vozidla</title>')
    edit('<button id="restart">', '''<details><summary>Pohled hráče</summary>
<label>Zorné pole<input id="eye-fov" type="range" min="50" max="94" value="66"></label>
<label>Pohupování při chůzi<input id="eye-bob" type="checkbox" checked></label>
</details><button id="restart">''')
    edit('<div id="lifeBand" hidden>',read('view.html')+'<div id="lifeBand" hidden>')
    # Use the same view shader as the rest of the map for material and lighting continuity.
    edit('       layout(location=4) in vec4 detail;',
         '       layout(location=4) in vec4 detail;\n       layout(location=5) in vec4 axisZ;\n       uniform bool rigged;')
    edit('       vec3 world(){', '       vec3 world(){\n         if(rigged)return pose.xyz+mat3(motion.xyz,detail.xyz,axisZ.xyz)*point;')
    edit('     if(motion.w>1.5){\n       int c=int(detail.y);','     if(!rigged&&motion.w>1.5){\n       int c=int(detail.y);')
    edit('         if(kind==9. && motion.y>0.)','''     if(rigged&&pose.w>0.&&(kind==59.||kind==63.)){
       int paint=int(pose.w);rgb=vec3(paint>>16,(paint>>8)&255,paint&255)/255.;
     }
         if(!rigged&&kind==9. && motion.y>0.)''')
    edit('glass=kind==2.||kind==7.,','glass=kind==2.||kind==7.||kind==58.,')
    edit(' float nl=max(dot(n,light),0.),vis=visibility(nl);',''' if(kind==58.)rough=.21;
 if(kind==59.)rough=.22+.20*abs(grain);
 if(kind==60.||kind==63.)rough=.78;
 if(kind==62.)emit+=base*.51;
 float nl=max(dot(n,light),0.),vis=visibility(nl);''')
    # Unify camera projection, including the sky, AO, reflection and room overlays.
    edit('const lens=w/h>1?1.54:1.04;', 'const lens=viewLens(w,h);')
    edit('const lens=w/h>1?1.54:1.04,lensX=lens*h/w;', 'const lens=viewLens(w,h),lensX=lens*h/w;')
    edit('const lens=h>w?1.18:1.53', 'const lens=viewLens(w,h)')
    edit('insideRoom.z]\n const lens=', 'insideRoom.z]\n eye[1]+=chair?0:headBob()\n const lens=')
    edit('alt=train.inside?train.eye:(deck??height(x,s))+1.72+flight;', 'alt=train.inside?train.eye:groundEye()+flight;')
    p.cut('       if(busRide){\n         ey=', '   for(let [name,v]of Object.entries({eye:', '''       if(busRide)[ex,ey,es]=busEye()
       if(drivingNow){
         if(camera===1)[ex,ey,es]=driverEye()
         else{
           const back=camera===2?8.7:5.7
           let reach=back
           for(let d=1.1;d<reach;d+=.3)if(blocked(x-sin*d,s+cos*d)){reach=Math.max(1.05,d-.28);break}
           ex=x-sin*reach;es=s+cos*reach
           ey=Math.max(height(ex,es)+1.15,bodyHeight(x,s,car.y)+(camera===2?6.0:2.87))
         }
       }
       if(carDoor)[ex,ey,es]=carDoorEye()
''')
    # Replace the old bus shell and passenger mode. Leave the existing shuttle routes intact.
    p.cut('let busMesh\nfunction drawBus(span,inView){','const activeCars=()=>','')
    p.cut('let busRide=null','let lampMesh=null','\n'.join(read(k) for k in ['motion.js','rig.js','player.js','car.js','bus.js'])+'\n')
    p.cut('function enter(){if(ride||interact()||train.use())return;', 'function centerLook(){', '''function enter(){
 if(ride||interact()||train.use())return
 if(flight||deck!==null)return
 selectCarDoor()
}
''')
    edit(' x=car.x;s=car.s;enter()',''' const site=vehicleDoorSite(false)
 if(site){
  x=site.a;s=site.b;yaw=car.y-site.side*Math.PI/2;pitch=-.12
  selectCarDoor(true)
 }else message('Přední dveře nemají místo. Přesuň se k autu.')
''')
    edit("function streetCar(){if(train.inside||insideRoom||doorMotion||busRide)return;", "function streetCar(){if(train.inside||insideRoom||doorMotion||busRide||carDoor)return;")
    edit("function begin(){if(ride)return;clearDoor();busRide=null;train.station();", "function begin(){if(ride)return;clearDoor();carDoor=null;busRide=null;playerDrive.reset();resetGait();train.station();")
    edit(" function jump(i){if(ride||train.inside||busRide||doorMotion)return;", " function jump(i){if(ride||train.inside||busRide||doorMotion||carDoor)return;\n resetGait();")
    edit('if(ride||train.inside||busRide||doorMotion){', 'if(ride||train.inside||busRide||doorMotion||carDoor){')
    edit('if(ride||doorMotion)return;', 'if(ride||doorMotion||carDoor)return;')
    edit('hardBrake=braking||keys.has(\'Space\')||a*car.v<-.45\n   road.advance(car,a,b,braking||keys.has(\'Space\'),dt,q=>occupied(q,car))',
         "if(!carDoor)playerDrive.update(car,a,b,braking||keys.has('Space'),dt)\n   hardBrake=playerDrive.pose.brakeLamp")
    edit("     Object.assign(car,candidate);centerLook();sync();", "     Object.assign(car,candidate);playerDrive.reset();centerLook();sync();")
    edit("train.station();clearDoor();busRide=null;market.restore(saved.pocket);","train.station();clearDoor();busRide=null;playerDrive.reset();market.restore(saved.pocket);")
    edit('v.x-x,v.s-s)<span\n drawBus', 'v.x-x,v.s-s)<span\n vehicleGlass.length=0;drawBus')
    edit('(i||!drivingNow||camera!==1)&&inView([v.x,height(v.x,v.s)+1,v.s,3,2,3])','(i===0&&(drivingNow||carDoor)||inView([v.x,height(v.x,v.s)+1,v.s,3,2,3]))')
    edit('instances(carMesh,vehicles.map(([v,i])=>[v.x,bodyHeight(v.x,v.s,v.y)+.03,v.s,v.y,road.slope(v),i%4,0,1]));drawCarLights(inView)',
         '''const limit=[17,22,32,49,66][profile],detailed=[],distant=[]
 for(const pair of vehicles){
   const [car,i]=pair
   if((!i&&drivingNow)||Math.hypot(car.x-x,car.s-s)<limit)detailed.push(pair)
   else distant.push([car.x,bodyHeight(car.x,car.s,car.y)+.03,car.s,car.y,road.slope(car),i%4,0,1])
 }
 instances(carMesh,distant);drawCars(detailed);drawCarLights(inView)''')
    edit('train.draw([ex,ey,es],f,r,vUp,lensX,lens,span);environment.finish', '''train.draw([ex,ey,es],f,r,vUp,lensX,lens,span);
   if(vehicleGlass.length){
     // V095 draws its sky after the opaque world and restores that program after the train.
     gl.useProgram(view)
     withPanes(()=>{for(const [mesh,poses] of vehicleGlass)rigDraw(mesh,poses)})
   }
   environment.finish''')
    for a,b in [('lamp(1.985,','lamp(2.162,'),('lamp(-1.966,','lamp(-2.154,'),('lamp(-1.971,','lamp(-2.155,'),('lamp(1.989,','lamp(2.167,'),('lamp(-1.968,','lamp(-2.157,')]:edit(a,b)
    edit("function drawActors(span,inView){",read('people.js')+"\nfunction drawActors(span,inView){")
    edit(" const crowd=activeWalkers().map(pedestrian).concat(localWalk).filter(visible)",
         " const crowd=activeWalkers().map((p,index)=>({...pedestrian(p),motionKey:p,index})).concat(localWalk.map((p,index)=>({...p,motionKey:p,index:index+2}))).filter(visible)")
    edit("  crowd.push(q)","  crowd.push({...q,index:(q.i??0)+1,deck:true})")
    edit(" instances(personMesh,crowd.filter(v=>inView([v.x,(v.h??height(v.x,v.s))+1,v.s,1,1.3,1])).map(v=>[v.x,v.h??height(v.x,v.s),v.s,v.y,0,0,v.moving===false?0:sim*7,1]))",
         " drawPeople(crowd,inView)")
    edit("   // An original low-poly clerk positioned on the far side of the counter.\n"+
         p.text.split("   // An original low-poly clerk positioned on the far side of the counter.\n",1)[1].split("\n  }\n }",1)[0],"")
    edit(" layout(location=1) in vec4 tint;\n uniform vec3 eye,forward,right,up;", """ layout(location=1) in vec4 tint;
 layout(location=2) in vec4 pose;
 layout(location=3) in vec4 mx;
 layout(location=4) in vec4 my;
 layout(location=5) in vec4 mz;
 uniform bool rigged;
 uniform vec3 eye,forward,right,up;""")
    edit("  vec3 ray=point-eye;","  vec3 position=rigged?pose.xyz+mat3(mx.xyz,my.xyz,mz.xyz)*point:point;\n  vec3 ray=position-eye;")
    edit("  pos=point;color=tint.rgb/255.;kind=tint.a;","""  pos=position;color=tint.rgb/255.;kind=tint.a;
  if(rigged&&kind==63.&&pose.w>0.){
   int colorCode=int(pose.w);color=vec3(colorCode>>16,(colorCode>>8)&255,colorCode&255)/255.;
  }""")
    edit(" renderLitter(room)\n renderStock(room)", " renderLitter(room)\n renderStock(room)\n roomClerks(room,pg)")
    edit("function refreshHUD(){","setupPlayerView()\nfunction refreshHUD(){\n updateDashboard();updateBusDash()")
    edit("    if(insideRoom||doorMotion||busRide){","    if(e.code==='KeyC'&&busRide&&!e.repeat){toggleBusSeat();return}\n    if(insideRoom||doorMotion||busRide||carDoor){")
    edit("tickDoor(dt);life.tick(dt);autoSaveStep(dt)", "tickDoor(dt);tickDriverDoor(dt);life.tick(dt);autoSaveStep(dt)")
    edit("    if(insideRoom&&(a||b))walkRoom((a*Math.sin(yaw)+b*Math.cos(yaw))*rate,(-a*Math.cos(yaw)+b*Math.sin(yaw))*rate)",
         '''    if(insideRoom){
     const ox=insideRoom.x,oz=insideRoom.z,[dx,dz]=footMotion(a,b,hit('ShiftLeft','ShiftRight'),dt)
     if(dx||dz)walkRoom(dx,dz)
     stepCadence(Math.hypot(insideRoom.x-ox,insideRoom.z-oz),dt,false,null)
    }''')
    p.cut('   tick(dt,a,clamp','   updateSound(dt,a,b)\n   if(dirty&&mayRender(now))draw();', '''   tick(dt,a,clamp(b*Number($('gain').value),-1,1))
   animateLift(dt);train.step(dt,a,b,rate)
   const running=Boolean(hit('ShiftLeft','ShiftRight'))
   if(busRide){
     stepCadence(walkBus(a,b,rate,dt),dt,false,null);seatBus(dt)
   }else if(!ride&&!drivingNow&&!train.inside&&!carDoor){
     const delta=flight?[(a*Math.sin(yaw)+b*Math.cos(yaw))*rate,(-a*Math.cos(yaw)+b*Math.sin(yaw))*rate]:footMotion(a,b,running,dt)
     if(delta.some(q=>Math.abs(q)>.00025)||gait.weight>.005||gait.ground===null){
       stepCadence(groundMove(...delta),dt,running,deck??height(x,s));dirty=true
     }
   }else resetGait()
''')
    edit('window.playStats={id,insideRoom:', 'window.playStats={id,vehicleCamera:camera,busLocal:busRide?{u:busRide.u,v:busRide.v,seat:busRide.seat}:null,carDoor:carDoor?.progress??null,driver:playerDrive.pose,insideRoom:')
    edit("let lastFoot=null,",read('audio.js')+"\nlet lastFoot=null,")
    edit(" awayLoop=loopSound('vehicles','triangle')",""" awayLoop=loopSound('vehicles','triangle',true)
 tyreLoop=loopSound('vehicles','noise')""")
    edit("function loopSound(category,type){","function loopSound(category,type,located=false){")
    edit("gain.connect(pan);pan.connect(categoryGains[category])","""if(located){
  const node=c.createPanner()
  node.panningModel='HRTF';node.distanceModel='inverse';node.rolloffFactor=0
  gain.connect(node);node.connect(categoryGains[category])
  return {...start(),position:node}
 }
 gain.connect(pan);pan.connect(categoryGains[category])
 return start()
 function start(){
  source.start()
  return {source,gain:gain.gain,pan:pan.pan,filter:filter.frequency}
 }""")
    edit(" }\n source.start()\n return {source,gain:gain.gain,pan:pan.pan,filter:filter.frequency}"," }")
    edit("[weatherLoop,engineLoop,awayLoop]","[weatherLoop,engineLoop,awayLoop,tyreLoop]")
    edit("Boolean(insideRoom||train.inside)","Boolean(insideRoom||train.inside||busRide||drivingNow)")
    edit(" if(indoors)setTone(awayLoop,0,180)"," updateTyres(vehicle.v,roadType(x,s),rain,local)\n if(indoors)setTone(awayLoop,0,180)")
    edit("   const [pan,level]=spatial(other.x,other.s,48)","   const [,level]=spatial(other.x,other.s,63)\n   placeTrafficSound(other)")
    edit("setTone(awayLoop,.052*level,245+Math.abs(other.v)*22,pan,34+Math.abs(other.v)*4.3)",
         "setTone(awayLoop,.070*level,245+Math.abs(other.v)*22,0,34+Math.abs(other.v)*(other.bus?3.12:4.3))")
    edit("  0,32+Math.abs(vehicle.v)*3.9+Math.max(a,0)*5)","  0,busRide?31+Math.abs(vehicle.v)*3.27:playerDrive.pose.rpm/30)")
    edit("local?.067+(vehicle.v?Math.min(.045,Math.abs(vehicle.v)*.004):0)","local?.039+Math.abs(busRide?vehicle.v*.018:playerDrive.pose.motor)*.048+Math.min(.021,Math.abs(vehicle.v)*.002)")
    edit("\n drawPeople(crowd,inView)\n",'''
 if(busRide){
  const bus=busRide.r,{origin,axes}=busRigPose(bus)
  const [a,h,b]=rigAt(origin,axes,3.54,.56,.63)
  crowd.push({x:a,s:b,h,y:bus.y,index:3,seated:true,fixed:true})
 }
 crowd.push(...train.experiencePassengers())
 drawPeople(crowd,inView)
''')
    from rail import apply as rail
    rail(p)
    return p.text

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.source.resolve()==args.output.resolve():parser.error('Use a new output file.')
    tmp=args.output.with_suffix('.partial')
    tmp.write_text(build(args.source.read_text(encoding='utf-8')),encoding='utf-8')
    tmp.replace(args.output)
    print(args.output,args.output.stat().st_size)
