"""Integrate original gameplay modules into an assembled Performance HTML."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'performance'))
from importlib.util import module_from_spec, spec_from_file_location
module_spec=spec_from_file_location("performance_build",HERE.parent/"performance"/"build.py")
performance_build=module_from_spec(module_spec)
module_spec.loader.exec_module(performance_build)
Patch=performance_build.Patch

class GameplayPatch(Patch):
    def read(self,name):
        return (HERE/name).read_text(encoding='utf-8')

SKY= """    gl.disableVertexAttribArray(0);gl.disableVertexAttribArray(1);
    gl.depthRange(1,1);gl.depthFunc(gl.LEQUAL);gl.depthMask(false)
    environment.background(w,h);gl.drawArrays(gl.TRIANGLES,0,3)
    gl.depthRange(0,1);gl.depthFunc(gl.LESS);gl.depthMask(true)
    """

def performance095(source):
    """Retain V095's depth-tested sky while applying the existing performance modules."""
    p=Patch(source)
    early_actor="    drawActors(span)\n"+SKY+"train.draw"
    if early_actor in p.text:
        p.replace(early_actor, "drawActors(span);train.draw")
    else:
        raise ValueError("V095 depth-tested sky anchor changed")
    performance_build.rendering(p)
    from train import apply as train_passes
    from runtime import apply as stability
    from interface import apply as settings
    train_passes(p)
    stability(p)
    settings(p)
    p.replace("drawActors(span,inView);train.draw", "drawActors(span,inView);\n"+SKY+"train.draw")
    return p.text


def build(source):
    p=GameplayPatch(source)
    edit=p.replace
    version="0.9.5" if '<title>Strančice Online V0.9.5' in source else "0.9.4"
    edit('Strančice Online V'+version,'Strančice Online · Život v obci')
    edit('Strančice • V'+version,'Život v obci')
    edit('<p>Na místech 78 a 79 nakoupíš klávesou E. Batoh otevřeš klávesou P.', '<p>Vydej se do potravin nebo čekárny. E používá předmět před tebou, P otevře batoh, B košík a O deník zakázek.')
    p.cut('<button id="packButton">','<button id="pause">',p.read('ui.html')+'\n')
    edit('<div id="feedback" role="status"></div>', '<div id="feedback" role="status"></div><label>Automaticky ukládat<input type="checkbox" id="autoLife" checked></label><button id="loadAuto">Načíst automatické uložení</button>')
    edit(' return {get state(){return state},goods,stores,hours,valid,restore,open,tick,buy,eat}', p.read('transactions.js')+
         ' return {get state(){return state},goods,stores,hours,valid,restore,open,tick,buy,eat,purchase,credit}')
    edit("const saveKey='strancice-play-v094',legacyKey='strancice-play-v077';",
         p.read('state.js')+'\nconst rooms='+json.dumps(json.loads(p.read('places.json')),ensure_ascii=False,separators=(',',':'))+
         ";\nconst life=createLife(market)\nconst saveKey='strancice-gameplay-v2',autoKey='strancice-gameplay-auto-v2',legacyKey='strancice-play-v077';")
    edit('function saveWalk(){if(ride||train.inside)', 'function saveWalk(automatic=false){if(ride||train.inside||busRide||doorMotion)')
    edit('localStorage.setItem(saveKey,JSON.stringify({version:1,pocket:market.state,', 'localStorage.setItem(automatic?autoKey:saveKey,JSON.stringify({version:2,life:life.state,room:insideRoom,pocket:market.state,')
    edit("     $('save-status').textContent='Procházka uložena v tomto prohlížeči.';", """     lifeDirty=false;savedXY=[x,s,environment.state().hour];
     if(!automatic)$('save-status').textContent='Procházka uložena v tomto prohlížeči.';""")
    edit('function loadWalk(){if(ride)return;', 'function loadWalk(automatic=false){if(ride||doorMotion)return;')
    edit("JSON.parse(localStorage.getItem(saveKey)??localStorage.getItem(legacyKey))",
         "JSON.parse(automatic?localStorage.getItem(autoKey):(localStorage.getItem(saveKey)??localStorage.getItem(autoKey)??localStorage.getItem('strancice-play-v094')??localStorage.getItem(legacyKey)))")
    edit('if(saved.version!==1||!saved.car||', '''if(saved.version===2&&(!market.valid(saved.pocket)||!life.valid(saved.life,saved.pocket)||
      !validRoom(saved.room)||(saved.room&&(saved.drivingNow||saved.deck!=null||Math.hypot(saved.x-rooms[saved.room.id].landing[0],saved.s-rooms[saved.room.id].landing[1])>.05)))){
     status.textContent='Neplatný postup nebo poloha uvnitř budovy.';return
   }
   if(![1,2].includes(saved.version)||!saved.car||''')
    edit('train.station();market.restore(saved.pocket);drivingNow=false;jump(saved.id);', '''train.station();clearDoor();busRide=null;market.restore(saved.pocket);
   life.restore(saved.version===2?saved.life:undefined);drivingNow=false;jump(saved.id);
   insideRoom=saved.version===2?saved.room:null;''')
    edit("   status.textContent='Procházka načtena.';", "   lifeDirty=false;savedXY=[x,s,environment.state().hour];refreshHUD();\n   status.textContent='Procházka načtena.';")
    p.cut("const pack=$('market')","function enter(){",'\n'.join(p.read(name) for name in ['room.js','bus.js','vehicle.js','actions.js','ui.js','persist.js'])+'\n')
    edit('function enter(){if(ride||train.use()||shopAction())return;', 'function enter(){if(ride||interact()||train.use())return;')
    edit("$('action').onclick=()=>{if(ride||train.inside||shopAction())return;", "$('action').onclick=()=>{if(ride||train.inside||interact())return;")
    p.cut(' const sale=counter()\n',' $(\'controls\').hidden=!drivingNow', ''' const target=actionTarget()
 if(target)$('action').textContent='E · '+target.title
 refreshHUD()
''')
    edit('function jump(i){if(ride||train.inside)return;', '''function jump(i){if(ride||train.inside||busRide||doorMotion)return;
 if(insideRoom)return notice('Nejdřív vyjdi ven.');''')
    edit("let radarTile=-1,nearbyWays=[]", """places.push(['Čekárna · vstup',...rooms.station.landing,...rooms.station.portal,-.12],
 ['Potraviny · příjezd',309.1,1203.1,337,1199.54,-.06])
let radarTile=-1,nearbyWays=[]""")
    edit("function streetCar(){if(train.inside)return;", "function streetCar(){if(train.inside||insideRoom||doorMotion||busRide)return;")
    edit(" if(!options.length)return message('Přejdi na volnou silnici')", """ for(const [a,b] of parkingAccess){
  const d=Math.hypot(a-x,b-s)
  if(d>11)continue
  const pose={...road.spawn(),x:a,s:b,y:Math.PI/2}
  if(road.fit(pose)&&!occupied(pose,car)&&d>1.8)options.push([d,pose,'Obchodní areál'])
 }
 if(!options.length)return message('Přejdi na volnou silnici')""")
    edit('function fly(){if(ride||train.inside)return;', 'function fly(){if(ride||train.inside||insideRoom||busRide||doorMotion)return;')
    edit('function begin(){if(ride)return;train.station();', 'function begin(){if(ride)return;clearDoor();busRide=null;train.station();')
    edit("   const started=performance.now();perfFrames++;lastRender=started;const span=", "   const started=performance.now();perfFrames++;lastRender=started;if(insideRoom){renderRoom(started);return}const span=")
    edit('       if(drivingNow){\n         const back=', '''       if(busRide){
         ey=height(x,s)+2.64
       }
       if(drivingNow){
         const back=''')
    edit('instances(carMesh,vehicles.map(([v,i])=>[v.x,bodyHeight(v.x,v.s,v.y)+.03,v.s,v.y,road.slope(v),i%4,0,1]))',
         'instances(carMesh,vehicles.map(([v,i])=>[v.x,bodyHeight(v.x,v.s,v.y)+.03,v.s,v.y,road.slope(v),i%4,0,1]));drawCarLights(inView)')
    edit('if(!r.bus||Math.hypot(r.x-x,r.s-s)>span+5','if(!r.bus||busRide?.r===r||Math.hypot(r.x-x,r.s-s)>span+5')
    edit("gl.uniform4f(u(view,'headlights'),car.x,car.s,Math.sin(car.y),-Math.cos(car.y));",
         "gl.uniform4f(u(view,'headlights'),life.state.signals.head?car.x:-5000,car.s,Math.sin(car.y),-Math.cos(car.y));")
    edit("   road.advance(car,a,b,braking||keys.has('Space'),dt,q=>occupied(q,car))","""   hardBrake=braking||keys.has('Space')||a*car.v<-.45
   road.advance(car,a,b,braking||keys.has('Space'),dt,q=>occupied(q,car))""")
    edit("    if(train.key(e))return;if(e.code==='KeyT'", """    if(e.code==='KeyO'&&!e.repeat&&!drivingNow){panel('log');return}
    if(e.code==='KeyB'&&!e.repeat&&insideRoom){panel('basket',rooms[insideRoom.id].store);return}
    if(/^Digit[1-3]$/.test(e.code)&&!e.repeat&&!drivingNow){
      const index=life.state.quick[Number(e.code.at(-1))-1],error=market.eat(index)
      notice(error||market.goods[index].name+' použito.')
      if(!error){playCue('eat');changedLife()}
      return
    }
    if(!e.repeat&&vehicleControls(e.code))return
    if(insideRoom||doorMotion||busRide){
      if(e.code==='KeyE'&&!e.repeat){interact();return}
      if(e.code.startsWith('Arrow'))e.preventDefault()
      keys.add(e.code);return
    }
    if(train.key(e))return;if(e.code==='KeyT'""")
    edit("   tick(dt,a,clamp", """   tickDoor(dt);life.tick(dt);autoSaveStep(dt)
   if(insideRoom||doorMotion){
    if(insideRoom&&(a||b))walkRoom((a*Math.sin(yaw)+b*Math.cos(yaw))*rate,(-a*Math.cos(yaw)+b*Math.sin(yaw))*rate)
    train.step(dt,0,0,0);updateSound(dt,a,b)
    if(dirty&&mayRender(now))draw()
    return
   }
   tick(dt,a,clamp""")
    edit('animateLift(dt);train.step(dt,a,b,rate);if(!ride&&!drivingNow&&!train.inside&&(a||b))',
         'animateLift(dt);train.step(dt,a,b,rate);seatBus();if(!busRide&&!ride&&!drivingNow&&!train.inside&&(a||b))')
    edit('   if(dirty&&mayRender(now))draw();\n }', '   updateSound(dt,a,b)\n   if(dirty&&mayRender(now))draw();\n }')
    edit(" if(!flight&&!drivingNow&&!train.inside&&deck===null)walking.push({x,s})"," if(!busRide&&!flight&&!drivingNow&&!train.inside&&deck===null)walking.push({x,s})")
    edit("...(!flight&&!train.inside?[{x,s}]:[])","...(!busRide&&!flight&&!train.inside?[{x,s}]:[])")
    edit("   if(!drivingNow&&!flight&&deck===null)obstacles.push({x,s})","   if(!busRide&&!drivingNow&&!flight&&deck===null)obstacles.push({x,s})")
    edit("q=>occupied(q,c)||(!drivingNow&&!flight&&deck===null&&distanceTo(q,{x,s})<2.55)","q=>occupied(q,c)||(!busRide&&!drivingNow&&!flight&&deck===null&&distanceTo(q,{x,s})<2.55)")
    edit("window.playStats={id,","window.playStats={id,insideRoom:insideRoom?{...insideRoom}:null,bus:busRide?feeder.indexOf(busRide.r):null,")
    edit("const pack=$('market')","$('start').insertBefore($('lifeVolumeInputs').content.cloneNode(true),$('restart'));\n"+p.read('audio.js')+"\nconst pack=$('market')")
    edit("level(master.gain,muted?0:rider?.5:Math.max(bell,clamp((92-d)/68,0,1))*.52)",
         "level(master.gain,muted||insideRoom?0:(rider?.5:Math.max(bell,clamp((92-d)/68,0,1))*.52)*volumes.train)")
    edit("   if(pack.open||mapDialog.open||$('help').open||menu.open){if(dirty)draw();return}","   if(pack.open||mapDialog.open||$('help').open||menu.open){quietLife();if(dirty)draw();return}")
    return p.text

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--v095',action='store_true',help='Apply performance changes to a raw V095 build before adding gameplay.')
    args=parser.parse_args()
    if args.source.resolve()==args.output.resolve():parser.error('Use a new output file.')
    tmp=args.output.with_suffix('.partial')
    source=args.source.read_text(encoding='utf-8')
    if args.v095:
        source=performance095(source)
    tmp.write_text(build(source),encoding='utf-8')
    tmp.replace(args.output)
    print(args.output,args.output.stat().st_size)
if __name__=='__main__':main()
