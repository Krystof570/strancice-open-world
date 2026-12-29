from shafts import elevators
from compact import compact
from integrate import expand,pack

def upgrade(compose,spec,grid,root,here,profile=None):
    elevators(spec,grid)
    spec['region']=pack(root/'Geo/Processed')
    if profile is not None:
        grid=profile(spec,grid,root)
    compact(spec)
    def read(file):return (here/file).read_text('utf8')
    page=compose(spec,grid)
    def patch(a,b):
        nonlocal page
        if a not in page:raise ValueError(a)
        page=page.replace(a,b)
    def insert(a,b):patch(a,b+'\n'+a)
    patch('0.7.7.1','0.8')
    patch('První okruh','Strančice • V0.8')
    patch('<title>Strančice · Strančice • V0.8</title>','<title>Strančice Online V0.8</title>')
    patch('Procházka centrem','Pohyb po Strančicích')
    patch('Pracovní model V0.7.5 ze dne 18. 12. 2026.', 'Pracovní verze V0.8. U výtahu stiskni V, u auta E. M otevře mapu.')
    patch('Tlačítko s baterií sníží rozlišení, dohled a náročnost stínů. Dalším stisknutím vrátíš plnou kvalitu.', 'V menu změníš grafiku a citlivost myši. Pro plynulejší pohyb v centru zkus Ultra Low.')
    patch('Mapa centra','Mapa Strančic')
    patch('Sever nahoře · zelená: poloha a směr · žlutá: cíl · tmavé plochy: překážky','Sever nahoře · šipka ukazuje polohu · kliknutím u bodu vybereš cíl')
    patch('Nastup klávesou E do modré Lípy. Sleduj zelenou trasu přes Pivovarskou a projeď osm oranžových bodů.',
          'Vyber místo ve spodní liště nebo nastup klávesou E do modré Lípy. U šachty stiskni V pro jízdu výtahem.')
    insert('<script>',"""<style>
    #lift{position:fixed;left:50%;bottom:108px;transform:translateX(-50%);background:var(--lime);padding:10px 24px;color:#102926;font-weight:bold;border-radius:12px}
    #start{max-height:92dvh;overflow:auto}#start h1{font-size:clamp(25px,4vw,40px)}
    #place{max-width:min(50vw,340px)}
    </style><button id="lift" hidden>V · Výtah</button>""")
    insert('     if(motion.w>.5){','     if(motion.w<-.5)return point;')
    insert('float occlusion=sampleLight(sun);',read('finish.glsl'))
    patch('smoothstep(span*.22,span,dist)*.94','smoothstep(span*.38,span,dist)*.96')
    patch('vec3(.645,.684,.739)+.098*n.y','vec3(.59,.629,.695)+.104*n.y')
    patch('vec3(.486,.439,.36)','vec3(.56,.506,.422)')
    insert('  function draw(){' if '  function draw(){' in page else ' function draw(){',read('mesh.js'))
    insert(' jump(0);quality(1);begin();',read('centre.js')+'\n'+read('lifts.js'))
    insert('drawActors(span);','renderCentre(span);renderLifts();')
    insert('gl.disable(gl.POLYGON_OFFSET_FILL);','renderCentre(105);')
    insert('function saveWalk(){','')
    patch('function saveWalk(){',"function saveWalk(){if(ride){$('save-status').textContent='Počkej na konec jízdy.';return}")
    for fn in ['loadWalk()','jump(i)','fly()','begin()','enter()']:
        patch('function '+fn+'{','function '+fn+'{if(ride)return;')
    patch("function look(dx,dy){","function look(dx,dy){if(ride)return;")
    patch("$('action').onclick=()=>{","$('action').onclick=()=>{if(ride)return;")
    patch("button('compass',()=>{yaw=0;", "button('compass',()=>{if(ride)return;yaw=0;")
    patch('function hud(){','function hud(){liftHud();')
    patch("if(e.code==='KeyE'&&!flight","if(e.code==='KeyV'&&!e.repeat){requestLift();return}if(ride)return;\n    if(e.code==='KeyE'&&!flight")
    patch('if(!drivingNow&&(a||b)){','animateLift(dt);if(!ride&&!drivingNow&&(a||b)){')
    patch('window.playStats={','window.playStats={lift:ride?.l.i??null,deck,')
    insert("places.forEach(([name,a,b],i)=>{","""for(const [i,[a,b,u,v,tx,tz,gx,gz]] of spec.lifts.entries()){
      const step=i===0?1.38:.77
      const low=clear(gx+u*step,gz+v*step)?step:0
      const high=safe(tx+u*step,tz+v*step,-7.55)?step:0
      places.push(['Výtah '+(i+1)+' · dolní vstup',gx+u*low,gz+v*low,a,b,-.14])
      places.push(['Výtah '+(i+1)+' · lávka',tx+u*high,tz+v*high,a,b,-.14,-7.55])
    }""")
    patch('jump(places.length-1)','jump(17)')
    def section(a,b,code):
        nonlocal page
        i=page.index(a)
        page=page[:i]+code+'\n'+page[page.index(b,i):]
    expand(patch,insert,read,section)
    return page
