"""Browser playthrough with normal keys and UI, plus a controlled fixture for bus timing."""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright

PROBE = '''
window.agTest={
  state:()=>({x,s,yaw,insideRoom,car,doorMotion,focus:actionTarget()?.title,
    life:life.state,pocket:market.state,driving:drivingNow,bus:busRide?{
      d:busRide.r.d,hold:busRide.r.hold,served:busRide.r.served,speed:busRide.r.v}:null}),
  face(a,b){const p=insideRoom||{x,z:s};yaw=Math.atan2(a-p.x,p.z-b);dirty=true},
  closeDay(){environment.set(23,'clear',false,0)},
  day(){environment.set(15.6,'clear',true,0)},
  expireAutosave(){autoSaveStep(31)},
  busFixture(){
    const bus=feeder[7]
    Object.assign(bus,{dir:-1,served:343,hold:6.8,v:0,...onRoute({...bus,dir:-1},343)})
    for(const long of [1.32,-3.77])for(const side of [-2.46,-1.92]){
      const [a,b]=busPoint(bus,long,side),[u,v]=busPoint(bus,long,-1.23)
      if(!clear(a,b)||blocked(a,b))continue
      x=a;s=b;deck=null;yaw=Math.atan2(u-x,s-v);dirty=true
      if(actionTarget()?.title==='Nastoupit do autobusu')return [x,s]
    }
    throw Error('Autobus nemá průchozí nástupní bod.')
  },
  busRun(){
    let max=0
    for(let i=0;i<2000;i++){
      regionalTick(.098);seatBus();max=Math.max(max,busRide.r.v)
      if(busRide.r.served===60&&busRide.r.hold>2&&busActive(busRide.r))
        return {steps:i,max,d:busRide.r.d,served:busRide.r.served}
    }
    throw Error('Autobus nedojel k zastávce '+busRide.r.d)
  }
}
'''

@contextmanager
def serve(body):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':
                self.send_response(204);self.end_headers();return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:yield f'http://127.0.0.1:{server.server_port}/'
        finally:server.shutdown()

def run(page,origin,folder,mode):
    errors=[]
    page.on('pageerror',lambda e: (errors.append(str(e)),print(e.stack,flush=True)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    ev=page.evaluate
    key=page.keyboard.press
    wait=page.wait_for_function
    def snap(name):
        page.screenshot(path=str(folder/(name+'.jpg')),quality=95)
        assert not errors,errors
    def ready():
        page.goto(origin)
        page.locator('#loader').wait_for(state='hidden')
        assert page.locator('#place option').count()==81
    def click(id):
        ev('id=>document.getElementById(id).click()',id)
    def state():
        return ev('agTest.state()')
    def setting(id,value):
        ev("""([id,value])=>{const s=document.getElementById(id);s.value=value;s.dispatchEvent(new Event('change'))}""",[id,value])
    def jump(i):
        setting('place',str(i))
        wait('id=>playStats.id===id',arg=i)
    def walk(a,b,tol=.20):
        ev('([a,b])=>agTest.face(a,b)',[a,b])
        page.keyboard.down('w')
        try:
            wait("""([a,b,tol])=>{
              const w=agTest.state(),p=w.insideRoom||{x:w.x,z:w.s}
              return Math.hypot(p.x-a,p.z-b)<tol
            }""",arg=[a,b,tol],timeout=45_000)
        except Exception:
            print('walk blocked',a,b,state(),flush=True)
            raise
        finally:page.keyboard.up('w')
    def interact(a,b,title=None):
        ev('([a,b])=>agTest.face(a,b)',[a,b])
        if title:
            found=state()['focus']
            assert found==title,(found,title,state())
        key('e')
    def enter(room):
        key('e')
        wait('id=>agTest.state().insideRoom?.id===id&&!agTest.state().doorMotion',arg=room)
    def exit_room(x,z):
        walk(x,z)
        interact(0,z+2,'Otevřít dveře ven')
        wait('!agTest.state().insideRoom&&!agTest.state().doorMotion')
    ready()
    setting('preset',0);setting('resolution','.5');click('resume')
    if mode=='transport':
        ev('agTest.busFixture()')
        assert state()['focus']=='Nastoupit do autobusu'
        key('e')
        wait('!!agTest.state().bus')
        print('Bus boarded',state()['bus'],flush=True)
        assert ev('agTest.busRun()')['d']==60
        key('e')
        wait('!agTest.state().bus')
        print('Bus reached school stop and player exited',flush=True)
        index=ev("[...document.querySelector('#place').options].findIndex(o=>o.textContent==='Výtah 1 · dolní vstup')")
        assert index>=0
        jump(index)
        assert state()['focus']=='Přivolat výtah'
        key('e')
        wait('playStats.lift!==null || playStats.deck===-7.55')
        wait('playStats.lift===null&&playStats.deck===-7.55')
        print('Used a lift from street to footbridge',flush=True)
        key('j')
        wait('playStats.id===70')
        key('e')
        wait('playStats.rail.rider!==null')
        key('g')
        wait('playStats.rail.speed>.42')
        print('Boarded CityElefant and departed',flush=True)
        assert not errors,errors
        return
    if mode=='save':
        jump(78);enter('shop')
        ev('agTest.expireAutosave()')
        auto=ev("JSON.parse(localStorage.getItem('strancice-gameplay-auto-v2'))")
        assert auto['room']['id']=='shop' and auto['version']==2
        click('pause');click('store')
        for field in ['cash','room','job']:
            ev("""([raw,field])=>{
              const a=JSON.parse(raw);
              if(field==='cash')a.pocket.cash=-1;
              if(field==='room')a.room.x=900;
              if(field==='job')a.life.job={id:'gift',progress:0};
              localStorage.setItem('strancice-gameplay-v2',JSON.stringify(a))
            }""",[json.dumps(auto),field])
            click('continue')
            assert page.locator('#start').is_visible()
            assert state()['insideRoom']['id']=='shop' and state()['pocket']['cash']==300
        ready();click('loadAuto')
        assert state()['insideRoom']['id']=='shop'
        ev("""raw=>{
          const a=JSON.parse(raw); a.version=1;
          a.pocket.counts=[12,12,12,12,12];
          delete a.life;delete a.room;
          localStorage.removeItem('strancice-gameplay-v2');
          localStorage.removeItem('strancice-gameplay-auto-v2');
          localStorage.setItem('strancice-play-v094',JSON.stringify(a))
        }""",json.dumps(auto))
        ready();click('continue')
        assert state()['pocket']['counts']==[12]*5 and state()['life']['capacity']==60
        assert state()['insideRoom'] is None
        print('Autosave reload, three corrupt states refused, V094 migration retains 60 items',flush=True)
        assert not errors,errors
        return
    if mode=='jobs':
        jump(79);enter('station')
        walk(2.67,2.56)
        interact(2.67,1.62,'Promluvit u služeb')
        click('job-parcel');click('packClose')
        assert state()['life']['job']['id']=='parcel'
        walk(0,5.9);exit_room(0,7.19)
        jump(78);enter('shop')
        walk(0,8.12);walk(3.4,8.12,.14)
        interact(3.4,8.73,'Přejít k pokladně')
        click('shopJobs');click('jobFinish')
        assert state()['pocket']['cash']==385 and state()['life']['done']==['parcel']
        click('job-stock');click('packClose')
        walk(0,8.15);walk(0,3.04);walk(3.0,3.04);walk(4.2,3.38)
        interact(4.2,2.63,'Zvednout přepravku')
        assert state()['life']['job']['progress']==1
        walk(3.14,4.35)
        interact(2.45,4.35,'Doplnit regál')
        assert state()['life']['job']['progress']==2
        walk(3.4,8.1);interact(3.4,8.73,'Přejít k pokladně')
        click('shopJobs');click('jobFinish')
        assert state()['pocket']['cash']==455 and state()['life']['done']==['parcel','stock']
        assert state()['life']['capacity']==36
        print('Parcel delivered, replenishment completed in order, two rewards and capacity upgrade',flush=True)
        assert not errors,errors
        return
    if mode=='full':
        jump(80);key('t')
        wait('agTest.state().driving')
        print('Car started',state()['car'],flush=True)
        key('l');key('z');key('h')
        assert state()['life']['signals']=={'head':True,'turn':2}
        page.keyboard.down('w')
        try:wait('agTest.state().car.x>321',timeout=75_000)
        finally:page.keyboard.up('w')
        page.keyboard.down('Space')
        try:wait('Math.abs(agTest.state().car.v)<.3')
        finally:page.keyboard.up('Space')
        key('e');wait('!agTest.state().driving')
        print('Drove and parked',state()['x'],state()['s'],flush=True)
        parked=state()
        # The detailed car may let the driver out on the north side.
        if parked['s']<parked['car']['s']:
            walk(parked['car']['x']+3.45,parked['s'])
        walk(state()['x'],1206.2)
        walk(351.6,1206.2)
        walk(351.6,1208.9)
        ev('agTest.face(351.6,1211)')
    else:jump(78)
    enter('shop')
    setting('preset',2);setting('resolution','1')
    wait('playStats.profile===2')
    snap('prodejna')
    walk(0,6.15)
    interact(-1.05,6.1,'Vzít · Jablko')
    assert state()['pocket']['cash']==300
    assert state()['life']['basket'][1][3]==1
    walk(0,8.08);walk(3.40,8.08,.14)
    interact(3.4,8.73,'Přejít k pokladně')
    page.locator('#purchase').wait_for()
    click('purchase')
    assert page.locator('#packTitle').inner_text()=='Účtenka'
    assert state()['pocket']['cash']==290
    assert state()['pocket']['counts'][3]==1
    assert state()['life']['store'][1][3]==9
    snap('uctenka')
    click('receiptBag')
    click('eat3')
    assert state()['pocket']['counts'][3]==0
    click('packClose')
    print('Shelf, basket, checkout, receipt, consumed food',flush=True)
    walk(0,8.12)
    setting('preset',0);setting('resolution','.5')
    exit_room(0,10.25)
    print('Exited grocery',flush=True)
    ev('agTest.closeDay()');ev('agTest.face(351.6,1211)');key('e')
    assert not state()['insideRoom'] and not state()['doorMotion']
    ev('agTest.day()')
    jump(79);enter('station')
    setting('preset',2);setting('resolution','1')
    snap('cekarna')
    walk(2.67,2.56)
    interact(2.67,1.62,'Promluvit u služeb')
    page.locator('#job-clean').wait_for()
    click('job-clean');click('packClose')
    assert state()['life']['job']['id']=='clean'
    mask=0
    for i,(bit,a,b,px,pz) in enumerate([(2,0.65,3.32,1.2,3.9),(4,3.25,5.94,2.5,6.06),(1,-3.78,5.35,-3.05,5.78)]):
        mask|=bit
        walk(px,pz)
        interact(a,b,'Sebrat papírek')
        try:
            wait('mask=>agTest.state().life.job?.progress===mask',arg=mask,timeout=4200)
        except Exception:
            print('Wrong litter state',i,state(),flush=True)
            raise
        print('Collected litter',i,state()['life']['job']['progress'],flush=True)
        if not i:
            click('pause');click('store')
            assert 'uložena' in page.locator('#feedback').inner_text()
            saved=ev("JSON.parse(localStorage.getItem('strancice-gameplay-v2'))")
            assert saved['room']['id']=='station' and saved['life']['job']['progress']==mask
            ready();click('continue')
            assert state()['pocket']['cash']==290 and state()['life']['job']['progress']==mask and state()['insideRoom']['id']=='station'
    walk(2.67,2.56)
    interact(2.67,1.62,'Promluvit u služeb')
    click('jobFinish')
    assert state()['pocket']['cash']==345
    assert state()['life']['done']==['clean']
    assert page.locator('#jobFinish').count()==0
    snap('zakazka')
    click('packClose')
    click('pause');click('store')
    ready();click('continue')
    assert state()['pocket']['cash']==345 and state()['life']['done']==['clean']
    assert state()['insideRoom']['id']=='station'
    print('Job, mid-task save, reload, paid once, completed save and reload',flush=True)
    assert not errors,errors
    assert ev('document.querySelector("#scene").getContext("webgl2").getError()')==0

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--mode',choices=['full','room','transport','jobs','save'],default='full')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    value=args.game.read_text(encoding='utf-8')
    anchor=' jump(0);quality(2);begin();'
    assert value.count(anchor)==1
    body=value.replace(anchor,PROBE+'\n'+anchor).encode()
    with serve(body) as origin,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        page=browser.new_page(viewport={'width':960,'height':590})
        page.set_default_timeout(85_000)
        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        run(page,origin,args.out,args.mode)
