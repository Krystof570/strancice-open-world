from pathlib import Path
import math
import sqlite3
import sys
import json
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE.parent/'v08'))
from land import geometry

def apply(spec,page):
    spec['routes93']=[]
    for name,start,end,f in [('Březová',(1086.07,1249.18),(1258.01,1185.83),.31),
                             ('Ke Skále',(1239.35,1120.61),(1051.704,1128.826),.51),
                             ('Úzká',(711.76,587.02),(670.62,456.36),.71)]:
        chain=[list(start)]
        while chain[-1]!=list(end):
            candidates=[b for a,b,n,*_ in spec['region']['lines'] if n==name and a==chain[-1] and b not in chain]
            assert len(candidates)==1,(name,chain[-1])
            chain.append(candidates[0])
        spec['routes93'].append(dict(name=name,points=chain,f=f))
    # Confirm the existing polyline is near each actual OSM stop.
    roads=json.JSONDecoder().raw_decode(page.split('const streets083=')[1])[0]
    db=sqlite3.connect('file:Geo/Processed/strancice_osm.gpkg?mode=ro',uri=True)
    for osm,i,j in [(3694805404,7,60),(7196905841,7,343),(12147378825,6,12)]:
        g,name=db.execute('SELECT geom,name FROM public_features WHERE osm_id=?',(str(osm),)).fetchone()
        d=math.dist(geometry(g)[0][0],roads[i][j])
        assert d<7.5
        print(osm,name,round(d,2),'m')
    def edit(old,new):
        nonlocal page
        assert page.count(old)==1,old
        page=page.replace(old,new)
    edit('function regionalTick(dt){',(HERE/'transit.js').read_text()+'\nfunction regionalTick(dt){')
    edit(' const people=activeWalkers().map(pedestrian)', ''' const people=activeWalkers().map(pedestrian)
 park93(dt,people)
 const walking=[...people,...sidewalk]
 if(!flight&&!drivingNow&&!train.inside&&deck===null)walking.push({x,s})''')
    edit('  const speed=r.walk?1.19:r.bus?5.4:5.95','''  const speed=Math.min(r.walk?1.19:r.bus?5.4:5.95,stop93(r))
  if(r.hold>0)continue''')
    edit('  const stop=closed||[car,...activeCars(),...localTraffic,...localWalk,...people,', '''  const stop=closed||(!r.walk&&crossing93(r,walking))||[car,...activeCars(),...feeder,...localTraffic,...localWalk,...people,''')
    edit('distanceTo(o,near)<(r.walk?1.58:r.bus?5.2:3.58)', 'distanceTo(o,near)<(r.walk?(o.bus?5.5:1.58):r.bus&&o.bus?9.8:r.bus||o.bus?7.1:3.58)')
    edit('  const ok=r.walk?', '''  const busEnds=!r.bus||[-3.4,3.4].every(a=>clear(next.x+Math.sin(next.y)*a,next.s-Math.cos(next.y)*a))
  const ok=r.walk?''')
    edit('):road.fit(next)','):busEnds&&road.fit(next)')
    edit(' const r=localTraffic.find(q=>q.bus)\n if(!r||Math.hypot(r.x-x,r.s-s)>span+5)return',''' for(const r of localTraffic){
 if(!r.bus||Math.hypot(r.x-x,r.s-s)>span+5)continue''')
    edit(' busMesh=m.upload(busMesh);display(busMesh)',' busMesh=m.upload(busMesh);display(busMesh)\n }')
    edit(' for(const i of [1.32,-3.77])part(i,-1.216,1.54,1.12,2.28,.054,0x293d45,2)', ''' for(const i of [1.32,-3.77]){
  const open=r.stations&&r.hold>0&&r.served!==null?clamp(Math.min(r.hold,7.5-r.hold)*1.8,0,1):0
  for(const sign of [-1,1])part(i+sign*(.282+.46*open),-1.239,1.54,.547,2.28,.061,0x293d45,2)
  if(open>0)part(i,-1.247,.505,1.12,.046,.183,0xe3b041)
 }''')
    edit('   const stop=obstacles.some(o=>{','   const stop=crossing93(c,[...ped.map(pedestrian),...localWalk,...(!drivingNow&&!flight&&deck===null?[{x,s}]:[])])||obstacles.some(o=>{')
    edit('if(deck===null&&[car,...activeCars()].some(v=>{','if(deck===null&&[car,...activeCars(),...localTraffic].some(v=>{')
    edit('Math.abs(dx*Math.sin(v.y)-ds*Math.cos(v.y))<2.38&&Math.abs(dx*Math.cos(v.y)+ds*Math.sin(v.y))<1.17','Math.abs(dx*Math.sin(v.y)-ds*Math.cos(v.y))<(v.bus?4.7:2.38)&&Math.abs(dx*Math.cos(v.y)+ds*Math.sin(v.y))<(v.bus?1.41:1.17)')
    edit('districtCars:localTraffic.map','transit93:localTraffic.map(r=>[r.x,r.s,r.v,r.hold,!!r.bus,!!r.parked]),districtCars:localTraffic.map')
    return page
