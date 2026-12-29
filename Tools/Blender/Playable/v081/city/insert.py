import json

def install(s,read,route):
    def replace(old,new):
        nonlocal s
        if old not in s:raise ValueError(old)
        s=s.replace(old,new)
    replace('for(const row of extraStops){',"""extraStops.push(['S9 • Nastoupit do CityElefantu',943.96,875.13,944,879,.018],
     ['S9 • Čelo soupravy',999.1,874.43,984,879,.024],['S9 • Pohled na stanici',987,862,950,879,-.30,null,10])
    for(const row of extraStops){""")
    replace('function jump(i){if(ride)return;',"""function jump(i){if(ride||train.inside)return;
     if(i>=62&&i<=64&&!drivingNow)train.station();""")
    replace('function begin(){if(ride)return;', 'function begin(){if(ride)return;train.station();')
    replace('function fly(){if(ride)return;', 'function fly(){if(ride||train.inside)return;')
    replace('function enter(){if(ride)return;', 'function enter(){if(ride||train.use())return;')
    replace('function requestLift(){', 'function requestLift(){if(train.inside)return;')
    replace('function streetCar(){','function streetCar(){if(train.inside)return;')
    replace('if(deck===null&&blocked(a,b))','if(deck===null&&(blocked(a,b)||train.block(a,b,0)))')
    replace('function occupied(a,except){','function occupied(a,except){if(train.block(a.x,a.s,2.1))return true;')
    replace('alt=(deck??height(x,s))+1.72+flight','alt=train.inside?train.eye:(deck??height(x,s))+1.72+flight')
    replace('drawActors(span);showGate','drawActors(span);train.draw([ex,ey,es],f,r,vUp,lensX,lens,span);showGate')
    replace("if(e.code==='KeyT'", "if(train.key(e))return;if(e.code==='KeyT'")
    replace('animateLift(dt);if(!ride&&!drivingNow&&(a||b))','animateLift(dt);train.step(dt,a,b,rate);if(!ride&&!drivingNow&&!train.inside&&(a||b))')
    replace('window.playStats={id,','window.playStats={id,rail:train.stats(),')
    replace(" $('place').disabled=drivingNow"," $('place').disabled=drivingNow||train.inside")
    replace("for(let i=0;i<11;i++)m.box(x,y+1.24+i*.49,z,.13,.5,.13,i%2?0xf9eed5:0xb53128)","// Animated arms are attached at these pivots.")
    replace("Vyber místo ve spodní liště.","J otevře scénář S9 u nástupiště. E nastupuje a vystupuje, C ovládá sezení, Q vede po schodech. Vyber místo ve spodní liště.")
    replace(' jump(0);quality(1);begin();',"""const train=await (async function(unit,line){
    """+'\n'.join(read(f) for f in ['track.js','coach.js','render.js','sound.js','ride.js'])+"""
    })("""+read('unit471.json')+','+json.dumps(route)+""")
     jump(0);quality(1);begin();""")
    replace('</style></head>',read('panel.css')+'</style></head>')
    replace('<div hidden id="checkpoint">','<div id="service" hidden></div><div hidden id="checkpoint">')
    return s
