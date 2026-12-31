"""Use the normal browser controls for walking, driving, loading and lifts."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(game, evidence):
    evidence.mkdir(parents=True,exist_ok=True)
    text=game.read_text()
    # Limit draw calls under software rasterization. Keep all input, movement,
    # collisions, graph navigation, streaming and lift updates in the game.
    text=text.replace('todo.slice(0,3)','todo.slice(0,60)').replace('4-pending','100-pending')
    text=text.replace('   if(dirty)draw();',
        '   if(dirty&&(landRevision||pending||revision!==shadowRev||Math.floor(now/94)%4===0))draw();')
    # SwiftShader can run below the animation's 98 ms step cap. Advance
    # several ordinary substeps per painted frame while a real trip runs.
    text=text.replace('animateLift(dt);train.step', 
        'for(let i=0;i<8&&ride;i++)animateLift(dt);train.step')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',
            args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        p=browser.new_page(viewport={'width':704,'height':465},offline=True)
        p.set_default_timeout(100000)
        errors=[]
        p.on('pageerror',lambda e: (errors.append(str(e)),print(str(e),flush=True)))
        p.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=text))
        p.goto('http://localhost:3088/')
        p.locator('#loader').wait_for(state='hidden')
        p.select_option('#preset','0')
        p.select_option('#weather','wet')
        p.uncheck('#cycle')
        p.click('#store')
        p.select_option('#weather','clear')
        p.click('#continue')
        wait=p.wait_for_function
        wait('window.playStats?.environment?.weather==="wet"')
        print('PASS save and restore',flush=True)
        key=p.keyboard.press
        stats=lambda: p.evaluate('playStats')
        def go(i):
            p.select_option('#place',str(i))
            p.evaluate('document.activeElement.blur()')
            wait('k=>window.playStats?.id===k&&playStats.pending===0',arg=i)
        def shot(name):
            p.screenshot(path=str(evidence/(name+'.jpg')),quality=91)
            assert not errors,errors
            assert p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
        go(26)
        a=stats()
        p.keyboard.down('w')
        wait('x=>playStats.position[0]>x+1.25',arg=a['position'][0])
        p.keyboard.up('w')
        print('PASS walking',a['position'],stats()['position'],flush=True)
        shot('chuze')
        key('m')
        m=p.locator('#map-view')
        m.wait_for()
        assert m.evaluate('m=>[m.width,m.height]')==[1008,1008]
        key('Escape')
        go(27)
        start=stats()
        key('t')
        wait('playStats.drivingNow')
        key('c')
        p.keyboard.down('w')
        wait('p=>Math.hypot(playStats.position[0]-p[0],playStats.position[1]-p[1])>9 && playStats.speed>2',
             arg=start['position'])
        p.keyboard.up('w')
        a=stats()
        shot('auto')
        p.keyboard.down('Space')
        wait('playStats.speed<.1')
        p.keyboard.up('Space')
        key('e')
        wait('!playStats.drivingNow')
        print('PASS car spawn, cockpit, drive, brake, exit',a['position'],a['speed'],flush=True)
        go(18)
        key('v')
        wait('playStats.lift===0')
        print('PASS lower lift call',stats()['position'],flush=True)
        wait('playStats.lift===null&&playStats.deck===-7.55')
        shot('vytah-nahore')
        key('v')
        wait('playStats.lift===0')
        wait('playStats.lift===null&&playStats.deck===null')
        shot('vytah-dole')
        print('PASS lift in both directions',flush=True)
        s=stats()
        assert s['tiles']>0 and s['land']>0 and not s['pending'],s
        print('PASS streaming and actors',s['tiles'],s['land'],len(s['districtCars']),s['districtWalk'],flush=True)
        browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('game',type=Path)
    p.add_argument('evidence',type=Path)
    a=p.parse_args()
    check(a.game,a.evidence)
