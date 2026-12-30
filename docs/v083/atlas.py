"""Pack the V083 progress overlay with the original audit as a historical base."""
from pathlib import Path
import base64,csv,json,sys
here=Path(__file__).parent
sys.path.insert(0,str(here.parents[1]/'Tools/Blender/Playable/v083'))
from gallery import notes
from capture import views

def build(before,after,out):
    page=(here.parent/'v081-audit/atlas.html').read_text('utf8')
    with (here/'stav.csv').open(encoding='utf-8-sig') as file:
        progress={r[1]:r[4:7] for r in list(csv.reader(file,delimiter=';'))[1:]}
    links={'34':'stanice','35':'zapad','39':'strecha','37':'obchod','38':'strecha','K2':'stity','K3':'valby',
        'K1':'namesti','41':'naves','27':'prejezd','67':'prejezd','K10':'sever','K11':'hrana','32':'celo',
        '33':'koleje','31':'lavka','30':'stanice','24':'voda','11':'park','18':'park','61':'rev','65':'skolka',
        '50':'vyhlidka','21':'sidle','4':'prumyslova','K9':'revolucni'}
    links.update({"K4":"radnice","K5":"sokol","K6":"hala","K1":"podlipami","K2":"podlipami","K3":"podlipami","K9":"podlipami","34":"celo","30":"souprava","35":"souprava","67":"vyjezd","14":"domy","13":"zahrada","21":"sit"})
    frames=[]
    for line in notes.splitlines():
        key,title,note=line.split('|')
        frames.append([key,title,note,views[key],*[base64.b64encode((src/(key+'.jpg')).read_bytes()).decode() for src in [before,after]]])
    assert len(frames)==28 and len(progress)==92
    def patch(a,b):
        nonlocal page
        assert a in page,a
        page=page.replace(a,b)
    js="""
const changes=__PROGRESS__,pairs=__PAIRS__,references=__LINKS__
function statusPanel(a){
 const [state,description,todo]=changes[a.i]
 const id=pairs.findIndex(p=>p[0]===references[a.i])
 return '<div class="state"><b>V0.8.3 · '+state+'</b><p>'+description+'</p><p>'+todo+'</p>'+
   (id<0?'':'<button onclick="pair('+id+')">Zobrazit před a po</button>')+'</div>'
}
function pair(j){
 const i=(j+pairs.length)%pairs.length,[id,name,note,p,first,second]=pairs[i]
 modal('<div class="row"><button id="back">←</button><b>'+ (i+1)+' / 28</b><button id="forward">→</button></div><h2>'+name+'</h2>'+
   '<div id="view"><img alt="V0.8.3" src="data:image/jpeg;base64,'+second+'"><img id="pre" alt="V0.8.2" src="data:image/jpeg;base64,'+first+'"><i id="cut"></i></div>'+
   '<div class="row"><b>V0.8.2</b><input style="flex:1" type="range" min="0" max="100" value="50" id="move" aria-label="Podíl starší hry"><b>V0.8.3</b></div><p>'+note+'</p>'+
   '<button id="locate">Ukázat kameru na mapě</button>　X '+p[0]+'　Z '+p[1]+' m')
 $('move').oninput=e=>{let v=e.target.value;$('pre').style.clipPath='inset(0 '+(100-v)+'% 0 0)';$('cut').style.left=v+'%'}
 $('back').onclick=()=>pair(i-1);$('forward').onclick=()=>pair(i+1)
 $('locate').onclick=()=>{$('dlg').close();switchmode('plan',false);C=p.slice(0,2);k=Math.max(2,Math.min(W,H)/140);sel=[[C,p.slice(2,4)]];draw()}
}
$('pairs').onclick=()=>pair(0)
"""
    js=js.replace('__PROGRESS__',json.dumps(progress,ensure_ascii=False)).replace('__LINKS__',json.dumps(links)).replace('__PAIRS__',json.dumps(frames,ensure_ascii=False))
    patch('function show(a,move=true)',js+'function show(a,move=true)')
    patch('Atlas věrnosti V0.8','Mapa oprav V0.8.3')
    patch('V0.8　/　GEOGRAFIE A ARCHITEKTURA','V0.8.3　/　STAV OPRAV')
    patch('76 úseků　·　16 kontrol　·　54 pohledů','92 karet　·　skóre V0.8')
    patch('<button id="info">','<button id="pairs">28 dvojic</button><button id="info">')
    patch('</style>',"""#pairs{background:#d9ef9a;color:#153431}.state{background:#e2eee6;padding:14px;border-left:3px solid #297758;margin:12px 0}.state button{width:100%;font-weight:600}
#view{position:relative;overflow:hidden}#view img{width:100%;display:block;margin:0}#pre{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}#cut{position:absolute;left:50%;width:2px;height:100%;background:white;top:0}
@media(max-width:550px){header b{font-size:14px}header svg{display:none}header button{padding:5px}}
</style>""")
    patch("'+a.n+'</h2>'+p+","'+a.n+'</h2>'+statusPanel(a)+p+")
    patch('Předběžný odhad věrnosti.', 'Skóre základní V0.8.')
    patch('>Zjištění<','>Zjištění ve V0.8<')
    patch('>Zadání pro modelování<','>Původní zadání<')
    patch('>Herní pohledy<','>Původní pohledy V0.8<')
    patch('>Model</button>','>Model V0.8</button>')
    patch('>Průniky</label>','>Průniky V0.8</label>')
    patch('>Od nejslabších<','>Skóre V0.8 ↑<')
    patch("'+a.typ+' · '+a.point+'","'+changes[a.i][0]+' · V0.8")
    patch('!src||a.typ===src||a.st===src','!src||changes[a.i][0]===src')
    patch("norm(a.obs+' '+a.task)","norm(a.obs+' '+a.task+' '+changes[a.i].join(' '))")
    patch('Jak číst atlas</h2>','Jak číst atlas</h2><p>Zelené karty, filtr stavu a 28 dvojic popisují V0.8.3. Body, původní skóre, průniky, údaje po kliknutí na budovu, rastry a starší galerie zůstávají z auditu V0.8. Žlutá úsečka po výběru kamery vede od středu mapy ve směru pohledu.</p>')
    start=page.index('<select id="src"')
    page=page[:start]+'<select id="src" aria-label="Stav ve V0.8.3"><option value="">Stav V0.8.3</option>'+''.join('<option>'+x+'</option>' for x in sorted({s[0] for s in progress.values()}))+page[page.index('</select>',start):]
    paths=(here/'vrstvy.json').read_text()
    patch('<label><input id="bld"', '<label><input type="checkbox" checked id="network" onchange="draw()">S9 a ploty</label><label><input id="bld"')
    patch('function render(){','const actual='+paths+'\nfunction render(){')
    patch('if(sel)for(let g of sel)',"""if($('network').checked){
   for(const g of actual.rail)poly(g,null,'#3f546c',Math.max(1.25,1.45*k))
   poly(actual.route,null,'#086689',Math.max(2.35,1.18*k))
   for(const p of actual.fence)poly(p,null,'#c66722',Math.max(1.26,.34*k))
  }
  if(sel)for(let g of sel)""")
    patch('Jak číst atlas</h2>','Jak číst atlas</h2><p>Modrá ukazuje dráhu S9, šedomodrá provozní koleje a oranžová odhadované ploty. Hranice parcel nejsou k dispozici. Vrstvu lze vypnout.</p>')
    out.write_text(page,'utf8')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
