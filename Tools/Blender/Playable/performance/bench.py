"""Measure served game HTML with controlled cameras and real render/simulation loops."""
import argparse
import contextlib
import json
import math
from pathlib import Path
import statistics
import sys
import time
from playwright.sync_api import TimeoutError as BrowserTimeout

from playwright.sync_api import sync_playwright
try:
    import psutil
except ImportError:
    psutil = None

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'v084'))
from local import load_page

SCENES = {
    'station': [946,874,955,879,-.095,0],
    'gardens': [1081,1062,1092,1031,.079,0],
    'traverse': [1034,1059,1183,1055,-.06,5],
}
DEFAULT = 'station:2,gardens:2,traverse:2,station:4'

def instrument(source):
    def edit(old, new):
        nonlocal source
        if source.count(old)!=1:
            raise ValueError(f'Update benchmark adapter for anchor {old}')
        source = source.replace(old,new)
    edit(' function draw(){\n   const started', """ function draw(){
   if(window.benchPrewarming)return
   window.sceneProbe.begin()
   window.benchTimings={}
   window.benchPhase='scene'
   const started""")
    edit('   drawMs=performance.now()-started', '''   drawMs=performance.now()-started
   window.benchTimings.simulation=window.benchSim||0
   window.sceneProbe.end()''')
    for key, statement in [('land_stream',';streamLand(span)'), ('packed_stream',';stream(span)'),
                           ('lighting','environment.before()'), ('shadow','cast();shadowRev='),
                           ('post','environment.finish(f,r,vUp,lensX,lens,[ex,ey,es]);'),
                           ('land','renderLand(span,f,inView);')]:
        if key=='shadow':
            edit(statement,"{const stamp=performance.now();window.benchPhase='shadow';cast();window.benchTimings.shadow=performance.now()-stamp;window.benchPhase='scene'};shadowRev=")
        else:
            expr = statement.strip(';')
            edit(statement, (';' if statement.startswith(';') else '')+f"{{const stamp=performance.now();window.benchPhase='{key}';{expr};window.benchTimings.{key}=performance.now()-stamp;window.benchPhase='scene'}}"+(';' if statement.endswith(';') else ''))
    edit("   tick(dt,a,clamp", "   const simStart=performance.now();tick(dt,a,clamp")
    draw_step = "   if(dirty&&mayRender(now))draw();" if "   if(dirty&&mayRender(now))draw();" in source else "   if(dirty)draw();"
    edit(draw_step+"\n }", "   window.benchSim=performance.now()-simStart;\n"+draw_step+"\n }")
    hook = '''
window.benchCamera=([a,b,c,d,tilt,fly],level,resolution)=>{
  if(document.getElementById('start').open)document.getElementById('resume').click()
  quality(level);document.getElementById('adaptive').checked=auto=false
  if(resolution!==null){
    const select=document.querySelector('#resolution')
    if(!select)throw Error('This build has no render-resolution option')
    const option=[...select.options].find(o=>Number(o.value)===resolution)
    if(!option)throw Error('Unsupported render-resolution option')
    select.value=option.value;select.dispatchEvent(new Event('change'))
  }
  environment.set(14.4,'clear',false,0)
  yaw=Math.atan2(c-a,b-d);pitch=tilt;deck=null;flight=fly;x=a;s=b;dirty=true
}
window.benchMove=([a,b])=>{x=a;s=b;dirty=true}
window.benchPrewarm=async limit=>{
  window.benchPrewarming=true
  const start=performance.now(),span=ranges[profile]*(flight?1.6:1)
  try{
    let steady=0
    while(performance.now()-start<limit){
      const prev=revision
      stream(span);streamLand(span)
      await new Promise(resolve=>setTimeout(resolve,12))
      steady=revision===prev&&!pending&&!landRevision?steady+1:0
      if(steady>=4)return {ms:performance.now()-start,ready:true}
    }
    return {ms:performance.now()-start,ready:false,pending:pending+landRevision}
  }finally{window.benchPrewarming=false;dirty=true}
}
'''
    edit(' jump(0);quality(2);begin();', hook+'\n jump(0);quality(2);begin();')
    return source

def proc(client):
    if not client:
        return {}
    rows={}
    for p in client.send('SystemInfo.getProcessInfo')['processInfo']:
        if p['type'] not in {'browser','renderer','GPU'}:
            continue
        row=rows.setdefault(p['type'], {'cpu_s':0,'rss':0,'pids':[]})
        row['cpu_s']+=p['cpuTime']
        row['pids'].append(p['id'])
        if psutil:
            with contextlib.suppress(psutil.Error):
                row['rss']+=psutil.Process(p['id']).memory_info().rss
    return rows

def analyze(rows, elapsed, before, after):
    gaps=[b['at']-a['at'] for a,b in zip(rows,rows[1:]) if b['at']>a['at']]
    percentile=lambda xs,p: round(sorted(xs)[max(0,math.ceil(p*len(xs))-1)],3) if xs else None
    worst=sorted(gaps,reverse=True)[:math.ceil(len(gaps)*.01)]
    calls={k: [round(statistics.mean(r['calls'].get(k,[0,0])[i] for r in rows),2) for i in [0,1]]
           for k in sorted({k for r in rows for k in r['calls']})}
    times={k:{'mean':round(statistics.mean(r['ms'].get(k,0) for r in rows),3),
              'max':max(r['ms'].get(k,0) for r in rows)} for k in sorted({k for r in rows for k in r['ms']})}
    gpu_times=[r['gpuMs'] for r in rows if 'gpuMs' in r]
    return dict(gpu_timing={'samples':len(gpu_times),'median_ms':percentile(gpu_times,.5)},frames=len(rows),seconds=elapsed/1000,fps=len(rows)*1000/elapsed,
                low_1pct=1000/statistics.mean(worst) if worst else None,
                frame_ms={'p50':percentile(gaps,.5),'p95':percentile(gaps,.95),'p99':percentile(gaps,.99),'max':max(gaps,default=None)},
                js_draw_ms=round(statistics.mean(r['cpu'] for r in rows),3),
                gl_draw_calls=round(sum(x[0] for x in calls.values()),2),
                gl_triangles=round(sum(x[1] for x in calls.values()),2),
                calls_by_phase=calls,js_by_phase_ms=times,buffer_bytes_max=max(r['bytes'] for r in rows),
                buffer_objects_max=max(r['buffers'] for r in rows),
                processes={k:{'cpu_pct':100000*(q['cpu_s']-before.get(k,q)['cpu_s'])/elapsed,
                               'rss_bytes_end':q['rss'] if psutil else None} for k,q in after.items()})

def browser_for(pw,args):
    browser_type = getattr(pw,args.engine)
    flags = ['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'] if args.software and args.engine=='chromium' else []
    return browser_type.launch(executable_path=args.browser,channel=args.channel,args=flags,headless=not args.headed)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('report',type=Path)
    parser.add_argument('--scenes',default=DEFAULT)
    parser.add_argument('--seconds',type=float,default=10)
    parser.add_argument('--warmup',type=float,default=5)
    parser.add_argument('--resolution',type=float,choices=[.5,.67,.8,1,1.25])
    parser.add_argument('--gpu-timer',action='store_true',help='Collect optional hardware query samples')
    parser.add_argument('--preload',action='store_true')
    parser.add_argument('--settle',type=float,default=15)
    parser.add_argument('--width',type=int,default=768)
    parser.add_argument('--height',type=int,default=432)
    parser.add_argument('--engine',choices=['chromium','firefox'],default='chromium')
    parser.add_argument('--browser')
    parser.add_argument('--channel')
    parser.add_argument('--software',action='store_true')
    parser.add_argument('--headed',action='store_true')
    args=parser.parse_args()
    source=instrument(args.game.read_text(encoding='utf-8'))
    with sync_playwright() as pw:
        browser=browser_for(pw,args)
        page=browser.new_page(viewport={'width':args.width,'height':args.height},device_scale_factor=1)
        page.set_default_timeout(120_000)
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        page.add_init_script(path=str(HERE/'probe.js'))
        client=browser.new_browser_cdp_session() if args.engine=='chromium' else None
        start=time.perf_counter()
        load_page(page,source)
        page.locator('#loader').wait_for(state='hidden')
        result=dict(game=args.game.name,browser=browser.version,viewport=[args.width,args.height],
                    startup_ms=(time.perf_counter()-start)*1000,cases={},errors=errors)
        result.update(page.evaluate("""()=>{const gl=document.querySelector('#scene').getContext('webgl2');
          const d=gl.getExtension('WEBGL_debug_renderer_info');
          return {renderer:gl.getParameter(d?d.UNMASKED_RENDERER_WEBGL:gl.RENDERER),
            gpuTimer:!!gl.getExtension('EXT_disjoint_timer_query_webgl2'),heap:performance.memory?.usedJSHeapSize??null}}"""))
        if args.gpu_timer:
            result['gpu_timer_enabled']=page.evaluate('sceneProbe.enableGpuTimer()')
        print(result['game'],result['renderer'],round(result['startup_ms']),flush=True)
        for test in args.scenes.split(','):
            name,level=test.split(':')
            page.evaluate("([cam,l,r])=>benchCamera(cam,l,r)",[SCENES[name],int(level),args.resolution])
            prep=page.evaluate('ms=>benchPrewarm(ms)',args.settle*1000) if args.preload else None
            try:
                page.wait_for_function('window.playStats&&!playStats.pending',timeout=args.settle*1000)
            except BrowserTimeout:
                print(test,'streaming continued after warmup',flush=True)
            page.wait_for_timeout(args.warmup*1000)
            before=proc(client)
            raw=page.evaluate("""async ([ms,move])=>{
              window.benchRows=[]
              const start=performance.now()
              const pendingAtStart=window.playStats?.pending??null
              if(move){
                const seek=now=>{
                  const f=Math.min(1,(now-start)/ms)
                  benchMove([1034+149*f,1059-4*f])
                  if(f<1)requestAnimationFrame(seek)
                };
                requestAnimationFrame(seek)
              }
              await new Promise(resolve=>setTimeout(resolve,ms))
              const rows=window.benchRows;window.benchRows=null
              return {rows,elapsed:performance.now()-start,pendingAtStart,pendingAtEnd:window.playStats?.pending??null,heap:performance.memory?.usedJSHeapSize??null,
                raster:[document.querySelector('#scene').width,document.querySelector('#scene').height],
                glError:document.querySelector('#scene').getContext('webgl2').getError()}
            }""",[args.seconds*1000,name=='traverse'])
            if min(args.width,args.height)>=100 and min(raw['raster'])<10:
                raise RuntimeError(f'Unexpected benchmark raster {raw["raster"]}')
            case=analyze(raw.pop('rows'),raw.pop('elapsed'),before,proc(client))
            case.update(raw)
            case['preload']=prep
            result['cases'][test]=case
            args.report.write_text(json.dumps(result,indent=2),encoding="utf-8")
            print(test,round(case['fps'],2),case['gl_draw_calls'],case['gl_triangles'],flush=True)
        assert not errors,errors
        assert not any(c['glError'] for c in result['cases'].values())
if __name__=='__main__':
    main()
