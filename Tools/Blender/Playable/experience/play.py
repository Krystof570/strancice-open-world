"""Drive normal gameplay controls. Only camera aim, remote services and waiting use test fixtures."""
import argparse
from pathlib import Path
import sys
import json
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gameplay'))
from importlib.util import module_from_spec,spec_from_file_location
spec=spec_from_file_location("gameplay_serve",Path(__file__).resolve().parents[1]/"gameplay"/"play.py")
serve_module=module_from_spec(spec)
spec.loader.exec_module(serve_module)
serve_game=serve_module.serve

HOOK='''
window.expTest={
 state(){return {x,s,yaw,insideRoom,car,drivingNow,camera,carDoor,bus:busRide&&{u:busRide.u,v:busRide.v,seat:busRide.seat,t:busRide.boarding},speed:playerDrive.pose,focus:actionTarget()?.title,rider:train.stats().rider,rail:train.stats()}},
 yaw(a,b){yaw=Math.atan2(a-x,s-b);dirty=true},
 trainAim(sign){const q=train.stats().rider;yaw=q.angle+sign*Math.PI/2;pitch=-.11;dirty=true},
 busAim(sign){yaw=busRide.r.y+(sign===1?0:Math.PI);pitch=-.10;dirty=true},
 busStage(){
    const bus=feeder[7]
    Object.assign(bus,{dir:-1,served:343,hold:6.8,v:0,...onRoute({...bus,dir:-1},343)})
    for(const long of [1.32,-3.77])for(const side of [-2.46,-1.92]){
      const [a,b]=busPoint(bus,long,side),[u,v]=busPoint(bus,long,-1.23)
      if(!clear(a,b)||blocked(a,b))continue
      x=a;s=b;deck=null;yaw=Math.atan2(u-x,s-v);dirty=true
      if(actionTarget()?.title==='Nastoupit do autobusu')return [a,b,long]
    }
    throw Error('Bus fixture has no clear start')
 },
 busRun(){
    for(let i=0;i<2100;i++){
      regionalTick(.098);seatBus(.098)
      if(busRide.r.served===60&&busRide.r.hold>2&&busActive(busRide.r))return i
    }
    throw Error('Bus did not reach next stop')
 },
}
'''
RAIL='''
window.expRail={
 stopDoor(){const q=rider;return unit.doors[q.i].reduce((a,b)=>Math.abs(a-q.u)<Math.abs(b-q.u)?a:b)},
 lap(){let departed=phase!=='station',steps=0
  while((!departed||phase!=='station')&&steps<5000){advance(.098);steps++;if(phase!=='station')departed=true}
  if(!departed||phase!=='station')throw Error('S9 did not finish its circuit');return steps
 }
}
'''

def run(page,origin,out,mode):
    errors=[]
    page.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack,flush=True)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    ev,wait,key=page.evaluate,page.wait_for_function,page.keyboard.press
    def state():return ev('expTest.state()')
    def setting(key,value):
        ev("""([k,v])=>{const el=document.getElementById(k);el.value=v;el.dispatchEvent(new Event('change'))}""",[key,value])
    def jump(i):
        setting('place',str(i));wait('i=>playStats.id===i',arg=i)
    def hold(keys,condition,arg=None,timeout=40_000):
        for k in keys:page.keyboard.down(k)
        try:wait(condition,arg=arg,timeout=timeout)
        except Exception:
            print('input stalled',keys,state(),flush=True)
            raise
        finally:
            for k in reversed(keys):page.keyboard.up(k)
    def picture(name):
        setting('preset',2);setting('resolution','1')
        wait('playStats.profile===2&&playStats.scale>.90')
        page.wait_for_timeout(600)
        page.screenshot(path=str(out/(name+'.jpg')),quality=95)
        assert not errors,errors
        setting('preset',0);setting('resolution','.5')
    page.goto(origin)
    page.locator('#loader').wait_for(state='hidden')
    setting('preset',0);setting('resolution','.5')
    ev("document.getElementById('resume').click()")
    if mode=='car':
        jump(80)
        start=state()['x']
        ev('expTest.yaw(317,1203.1)')
        hold(['w'],'x=>expTest.state().x>x',start+1.25)
        hold(['Shift','w'],'x=>expTest.state().x>x',start+3.95)
        print('Walked then ran on the existing paved approach',flush=True)
        jump(80);key('t')
        wait('playStats.drivingNow&&playStats.vehicleCamera===1')
        key('l');key('z')
        hold(['w'],'playStats.speed>3.1')
        picture('cockpit')
        hold(['Space'],'Math.abs(playStats.speed)<.2')
        key('e');wait('!playStats.drivingNow&&playStats.carDoor===null')
        q=state()['car']
        ev('([a,b])=>expTest.yaw(a,b)',[q['x'],q['s']])
        picture('car')
        key('e');wait('playStats.drivingNow&&playStats.vehicleCamera===1')
        hold(['s'],'playStats.speed<-.60')
        hold(['Space'],'Math.abs(playStats.speed)<.22')
        key('e');wait('!playStats.drivingNow&&playStats.carDoor===null')
        print('Door animation, cockpit, controls, braking, reverse and repeated safe exit',flush=True)
    elif mode=='bus':
        entry=ev('expTest.busStage()')
        key('e');wait('expTest.state().bus?.t===0')
        ev('expTest.busAim(-1)')
        u=state()['bus']['u']
        if u< -2:ev('expTest.busAim(1)')
        hold(['w'],'p=>Math.abs(expTest.state().bus.u-p)>.68',u)
        key('c');wait('expTest.state().bus.seat')
        picture('bus-cabin')
        seated=state()['bus']
        ticks=ev('expTest.busRun()')
        end=state()['bus']
        assert end['seat'] and seated['u']==end['u'] and seated['v']==end['v']
        key('c');wait('!expTest.state().bus.seat')
        goal=entry[2]
        ev('sign=>expTest.busAim(sign)',1 if goal>end['u'] else -1)
        hold(['w'],'p=>Math.abs(expTest.state().bus.u-p)<.18',goal)
        key('e');wait('!expTest.state().bus')
        print('Boarded bus, walked aisle, sat through',ticks,'route steps, stood and exited',flush=True)
    else:
        key('j');wait('playStats.id===70')
        key('e');wait('playStats.rail.rider!==null')
        r=state()['rider'];s=1 if r['u']>=0 else -1
        ev('s=>expTest.trainAim(s)',s)
        hold(['w'],'side=>playStats.rail.rider.u*side>7.72',s)
        key('q');wait('playStats.rail.rider?.level===1')
        key('c');wait('playStats.rail.rider.seat')
        key('g');wait('playStats.rail.speed>.44')
        picture('train-upper')
        steps=ev('expRail.lap()');wait('playStats.rail.phase==="station"&&playStats.rail.open>.97')
        key('c');key('q');wait('playStats.rail.rider?.level===0')
        r=state()['rider'];door=ev('expRail.stopDoor()')
        ev('sgn=>expTest.trainAim(sgn)',1 if door>r['u'] else -1)
        hold(['w'],'u=>Math.abs(playStats.rail.rider.u-u)<.28',door)
        key('e');wait('playStats.rail.rider===null')
        print('Boarded train, stairs up, sat while moving, completed',steps,'steps, stairs down and platform exit',flush=True)
    assert not errors,errors
    assert ev('document.querySelector("#scene").getContext("webgl2").getError()')==0
    print('PASS',mode,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('game',type=Path);p.add_argument('output',type=Path);p.add_argument('mode',choices=['car','bus','train'])
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    text=args.game.read_text(encoding='utf-8')
    anchor=' jump(0);quality(2);begin();'
    assert text.count(anchor)==1
    text=text.replace(anchor,HOOK+'\n'+anchor)
    rail='\nreturn {station,block,key,use,draw,step:stepTrain'
    assert text.count(rail)==1
    text=text.replace(rail,RAIL+rail)
    with serve_game(text.encode()) as origin,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        page=browser.new_page(viewport={'width':960,'height':590})
        page.set_default_timeout(85_000)
        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        run(page,origin,args.output,args.mode)
