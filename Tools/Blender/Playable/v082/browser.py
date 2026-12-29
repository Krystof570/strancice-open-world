"""Unmodified offline HTML in Chromium. Route fulfilled in memory to avoid file URL restrictions."""
import sys,math
from pathlib import Path
from playwright.sync_api import sync_playwright

def test(filename,thin=False):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',
            args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        p=browser.new_page(offline=True,viewport={'width':960,'height':600})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(460000)
        body=filename.read_bytes()
        if thin:
            # Keep all simulation ticks. Sample rendering during the 8.5 s lift animation on SwiftShader.
            body=body.replace(b'if(dirty)draw();',b'if(dirty&&(!ride||ride.t<.09||Math.floor(ride.t*10)%13===0))draw();')
            print('Software lift rendering sampled',flush=True)
        p.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=body))
        p.goto('http://localhost:3088/')
        p.locator('#loader').wait_for(state='hidden')
        p.select_option('#preset','0')
        p.click('#restart')
        wait=p.wait_for_function
        wait('window.playStats?.profile===0')
        def stats():return p.evaluate('playStats')
        def go(i):
            p.select_option('#place',str(i))
            p.evaluate('document.activeElement.blur()')
            wait('k=>playStats.id===k',arg=i)
            wait('playStats.pending===0')
        print('Start',p.title(),stats()['id'],flush=True)
        go(26)
        a=stats()
        p.keyboard.down('w')
        wait('x=>playStats.position[0]>x+1',arg=a['position'][0])
        p.keyboard.up('w')
        print('PASS walk',a['position'],stats()['position'],flush=True)
        p.mouse.move(441,302)
        p.mouse.down()
        p.mouse.move(571,282,steps=6)
        p.mouse.up()
        wait('y=>Math.abs(playStats.yaw-y)>.01',arg=a['yaw'])
        print('PASS camera',a['yaw'],stats()['yaw'],flush=True)
        p.keyboard.press('m')
        m=p.locator('#map-view')
        m.wait_for()
        assert m.evaluate('m=>[m.width,m.height]')==[1008,1008]
        box=m.bounding_box()
        m.click(position={'x':box['width']*601/2016,'y':box['height']*573/2016})
        assert p.input_value('#destination')=='27'
        p.keyboard.press('Escape')
        print('PASS map and target',flush=True)
        go(27)
        start=stats()
        p.keyboard.press('t')
        wait('playStats.drivingNow')
        p.keyboard.press('c')
        p.keyboard.down('w')
        wait('a=>Math.hypot(playStats.position[0]-a[0],playStats.position[1]-a[1])>5',arg=start['position'])
        p.keyboard.up('w')
        moving=stats()
        p.keyboard.down('Space')
        wait('playStats.speed<.1')
        p.keyboard.up('Space')
        p.keyboard.press('e')
        wait('!playStats.drivingNow')
        print('PASS T C W Space E',start['position'],moving['position'],moving['speed'],flush=True)
        go(18)
        p.keyboard.press('v')
        wait('playStats.lift===0')
        wait('playStats.lift===null&&playStats.deck===-7.55')
        print('PASS lift up',flush=True)
        p.click('#lift')
        wait('playStats.lift===0')
        wait('playStats.lift===null&&playStats.deck===null')
        print('PASS lift down',flush=True)
        assert not errors,errors
        assert p.evaluate('document.querySelector("#scene").getContext("webgl2").getError()')==0
        print('PASS offline, WebGL2 and JS')
        browser.close()
if __name__=='__main__':test(Path(sys.argv[1]),'--sample-lift' in sys.argv)
