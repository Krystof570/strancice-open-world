"""Use the game's controls at all six doors and ride the complete service in both directions."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).parent.parent/'v084'))
from local import load_page

def test(filename, output):
    output.mkdir(exist_ok=True,parents=True)
    source=filename.read_text()
    source=source.replace('function nearestDoor()',"""window.auditDoor=(i,j)=>{
      const [a,,b]=local(poses[i],unit.doors[i][j],-3.16);
      if(!onPlatform(a,b)||!clear(a,b)||blocked(a,b))throw Error('blocked board '+i+' '+j);
      x=a;s=b;dirty=true;
    }; function nearestDoor()""")
    source=source.replace('\n advance(dt)\n if(rider)', '''
     for(let i=0;i<(window.extraFrames||1);i++)advance(dt);
     if(rider)''')
    assert 'window.extraFrames||1' in source
    source=source.replace('todo.slice(0,3)','todo.slice(0,40)').replace('4-pending','48-pending')
    # Draw during standing, on demand, and at intervals while riding.
    source=source.replace('   if(dirty)draw();',
        '   if(dirty&&(window.auditDraw||(!window.extraFrames&&(landRevision||pending||Math.floor(now/150)%5===0)))){window.auditDraw=false;draw()}')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',
            args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        p=browser.new_page(viewport={'width':704,'height':465})
        p.set_default_timeout(180000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        load_page(p,source)
        p.locator('#loader').wait_for(state='hidden')
        p.evaluate("""()=>{const sel=document.getElementById('preset');sel.value='0';
          sel.dispatchEvent(new Event('change'));document.getElementById('resume').click()}""")
        wait=p.wait_for_function
        key=p.keyboard.press
        rail=lambda:p.evaluate('playStats.rail')
        def shot(name):
            p.evaluate('window.auditDraw=true')
            wait('!window.auditDraw')
            p.screenshot(path=str(output/(name+'.jpg')),quality=91)
            assert not errors,errors
            assert p.evaluate("document.querySelector('#scene').getContext('webgl2').getError()")==0
        key('j')
        wait('window.playStats?.id===70')
        for i in range(3):
            for j in range(2):
                p.evaluate('([i,j])=>auditDoor(i,j)',[i,j])
                key('e')
                wait('i=>playStats.rail.rider?.i===i',arg=i)
                key('e')
                wait('playStats.rail.rider===null')
                print('PASS board/exit',i,j,flush=True)
        for side,letter in [(1,'j'),(-1,'k')]:
            key(letter)
            wait('d=>playStats.rail.dir===d&&playStats.rail.open>.98',arg=side)
            key('e')
            wait('playStats.rail.rider!==null')
            key('g')
            p.evaluate('window.extraFrames=15')
            wait('playStats.rail.phase==="out"&&playStats.rail.speed>1')
            shot('odjezd-'+letter)
            assert rail()['open']==0
            if side==1:
                wait('playStats.rail.arms>.99')
                shot('prejezd-po')
            wait('playStats.rail.phase==="turn" || playStats.rail.phase==="in"')
            assert rail()['speed']<=17.5
            print('PASS terminus',side,rail()['poses'][1][0],flush=True)
            wait('playStats.rail.phase==="in"')
            assert rail()['dir']==-side
            wait('playStats.rail.phase==="station"&&playStats.rail.open>.99')
            p.evaluate('window.extraFrames=1')
            assert abs(rail()['poses'][1][0]-958)<.1
            key('e')
            wait('playStats.rail.rider===null')
            shot('navrat-'+letter)
            print('PASS return, stopped and exit',side,flush=True)
        print('PASS both directions and all doors',flush=True)
        browser.close()
if __name__=='__main__':test(Path(sys.argv[1]),Path(sys.argv[2]))
