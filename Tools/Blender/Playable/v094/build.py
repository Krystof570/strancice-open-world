"""Inject the isolated LifeSim adapter into an already verified V093."""
import json
from pathlib import Path
here=Path(__file__).resolve().parent
root=Path('Saved/Review')
def resource(name):
    data=json.loads(Path('Data/LifeSim',name+'.json').read_text())
    assert data['fictional']
    return data
def minute(t):
    h,m=map(int,t.split(':'))
    return h*60+m
def schedule(key):
    week=resource('opening_hours')['places'][key]['weekly']
    return [[[minute(a),minute(b)] for a,b in week[d]] for d in 'mon tue wed thu fri sat sun'.split()]
def rules():
    goods=[]
    for key in ['rohlík','chléb','mléko','jablko','svačina']:
        item=resource('shopping')['items'][key]
        assert item['min_age']==0
        goods.append(dict(name=key.capitalize(),price=item['price_czk'],food=item['satiety']))
    return dict(initial=resource('scenarios')['scenarios']['student_15']['money_czk'],
        allowance=resource('economy')['allowance']['czk_week'],goods=goods,stores=[
          dict(title='Kiosek u nádraží',stock=[0,3,4],point=[900.64,892.65],out=[.488,.873],week=schedule('str-benea')),
          dict(title='Potraviny na Revoluční',stock=[0,1,2,3,4],point=[351.60,1210.95],out=[0,-1],week=schedule('str-billa'))])
def main():
    page=(root/'Strancice_V093.html').read_text()
    def change(a,b):
        nonlocal page
        assert page.count(a)==1,a
        page=page.replace(a,b)
    def read(name):return (here/name).read_text()
    page=page.replace('0.9.3','0.9.4')
    change('<button id="pause">',read('shop.html')+'<button id="pause">')
    change('<p>J otevře','<p>Na místech 78 a 79 nakoupíš klávesou E. Batoh otevřeš klávesou P. J otevře')
    change("const saveKey='strancice-play-v077';",read('market.js')+'''
const lifeRules='''+json.dumps(rules(),ensure_ascii=False,separators=(',',':'))+''';
const market=makeMarket(lifeRules),marketRate=lifeRules.allowance
const saveKey='strancice-play-v094',legacyKey='strancice-play-v077';''')
    change('JSON.stringify({version:1,sky84:', 'JSON.stringify({version:1,pocket:market.state,sky84:')
    change('localStorage.getItem(saveKey)', 'localStorage.getItem(saveKey)??localStorage.getItem(legacyKey)')
    change('if(saved.version!==1||', "if(saved.pocket!==undefined&&!market.valid(saved.pocket)){status.textContent='Neplatné údaje batohu.';return}\n   if(saved.version!==1||")
    change('drivingNow=false;jump(saved.id);','market.restore(saved.pocket);drivingNow=false;jump(saved.id);')
    change('let radarTile=',"""places.push(['Kiosek u nádraží',901.17,893.86,900.64,892.65,-.12],
 ['Potraviny na Revoluční',351.60,1208.80,351.60,1210.95,-.16])
let radarTile=""")
    change("function enter(){if(ride||train.use())return;",read('panel.js')+"\nfunction enter(){if(ride||train.use()||shopAction())return;")
    change("$('action').onclick=()=>{if(ride||train.inside)return;", "$('action').onclick=()=>{if(ride||train.inside||shopAction())return;")
    change("$('controls').hidden=!drivingNow","""$('packButton').hidden=drivingNow||!!ride
 const sale=counter()
 if(sale>=0)$('action').textContent=market.open(sale,environment.state().hour)?'E · Nakoupit':'E · Zavřeno'
 $('controls').hidden=!drivingNow""")
    change('function canLook(){return !menu.open','function canLook(){return !pack.open&&!menu.open')
    change('if(!menu.open&&!mapDialog.open', 'if(!pack.open&&!menu.open&&!mapDialog.open')
    change('window.onkeydown=e=>{',"""window.onkeydown=e=>{
    if(pack.open){
     if(e.code==='KeyP'&&!e.repeat&&!e.altKey&&!e.ctrlKey&&!e.metaKey){e.preventDefault();pack.close()}
     return
    }""")
    change("if(train.key(e))return;", """if(e.code==='KeyP'&&!e.repeat&&!drivingNow&&!ride){e.preventDefault();panel();return}
    if(train.key(e))return;""")
    change("if(mapDialog.open||$('help').open||menu.open)", "if(pack.open||mapDialog.open||$('help').open||menu.open)")
    change("[menu,mapDialog,$('help')]", "[menu,mapDialog,$('help'),$('market')]")
    change("if(cycle){hour=(hour+dt/60)%24;", """if(market.tick(dt,cycle&&hour+dt/60>=24))message('Kapesné připsáno')
  if(cycle){hour=(hour+dt/60)%24;""")
    out=root/'Strancice_V094.html'
    out.write_text(page)
    print(out,out.stat().st_size)
if __name__=='__main__':main()
