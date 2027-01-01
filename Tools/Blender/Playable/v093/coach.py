"""S9 contact wire, interior and running sounds. Static mesh dimensions are unchanged."""
def apply(spec,page):
    def edit(old,new):
        nonlocal page
        assert page.count(old)==1,old
        page=page.replace(old,new)
    edit('const offsets=[26.4,0,-26.4]', '''const offsets=[26.4,0,-26.4]
// The collector shoes in the packed 471 mesh are at -9.805 m along car 0.
// bar(0,5.817,.027,.02) places the underside 5.797 m above the line.
// Find the projection on the centre of the transverse head, including curves.
function contact93(at,p){
 const u=-9.805,base=local(p,u,0)
 const c=Math.cos(p[3]),k=Math.sin(p[3])
 let d=at+offsets[0]+u
 for(let j=0;j<2;j++){
  const q=track(d)
  d+=(base[0]-q[0])*c+(base[2]-q[2])*k
 }
 const q=track(d)
 return [q[1]+5.797-(base[1]+5.817),-(q[0]-base[0])*k+(q[2]-base[2])*c,d]
}''')
    edit(' uniform float wheel;', ' uniform float wheel,wireDisplacement;')
    edit('  q.x+=move.y;q.z+=move.z;', '''  if(skin==1.&&q.y>4.72)q.y+=wireDisplacement*smoothstep(4.938,5.678,q.y);
  q.x+=move.y;q.z+=move.z;''')
    edit(" gl.uniform1f(loc('wheel'),t/.454)"," gl.uniform1f(loc('wheel'),t/.454)\n gl.uniform1f(loc('wireDisplacement'),contact93(t,poses[0])[0])")
    edit(' const floor=(u,y,v,w,d)=>box(u,y-.049,v,w,.098,d,0x646e77)', ''' const floor=(u,y,v,w,d)=>box(u,y-.049,v,w,.098,d,0x646e77)
 // Separate lower and upper lighting channels, grilles and trim.
 for(const h of [2.41,4.28])for(const side of [-1,1]){
  for(let j=-5;j<=5;j++){
   const u=j*1.04
   box(u,h-.037,side*.475,.029,.028,.155,trim)
   box(u,h-.03,side*.708,.96,.035,.15,0xc3c6c1)
   for(let j=-1;j<2;j++)box(u,h-.051,side*.708+j*.039,.86,.009,.018,0x7d8483)
  }
  box(0,h-.049,side*.902,11.91,.039,.037,0x83989f)
 }
 for(const d of doors)for(const side of [-1,1]){
  box(d,2.38,side*1.13,1.34,.117,.075,trim)
  for(const a of [-1,1])box(d+a*.535,2.38,side*1.08,.14,.052,.025,0xe6bb37,6)
 }
 for(const u of [-6.19,6.19])for(const v of [-1,1]){
  box(u,2.39,v*.59,.05,.052,.98,0xb6b8af)
  box(u,1.51,v*.967,.042,1.74,.042,0xf2bc2c)
 }''')
    edit('  if(skin<.5)col=mix(col,rgb,.52);','''  if(skin<.5){
   col=mix(col,rgb,.52);
   if(x<12.5&&z<1.30&&y>.47&&y<4.39){
    float above=y>2.49?4.28:2.41;
    float cone=1./(1.+2.8*pow(abs(z-.47),2.)+.81*pow(abs(above-y),2.));
    float pool=.68+.32*smoothstep(-.83,.56,cos(local.x*6.04));
    col+=rgb*vec3(1.,.945,.799)*cone*pool*(.16+.45*(1.-daylight));
    if(rgb.b>rgb.r*1.46&&kind==0.){
     vec2 thread=vec2(local.x+local.z,local.y+local.z)*125.;
     float fade=1.-smoothstep(1.2,5.,d);
     col*=1.+.089*fade*sin(thread.x)*sin(thread.y);
    }
   }
  }''')
    edit('let ctx,master,motor,rolling,brake,hum,muted=false', 'let ctx,master,motor,rolling,brake,hum,vent93,air93,muted=false')
    edit(" motor=node('triangle',65);"," vent93=node(null,330);air93=node(null,1550);\n motor=node('triangle',65);")
    edit(' level(rolling[1],speed*.013);', ''' const pneumatic=open>.015&&open<.985?Math.sin(open*Math.PI):0
 level(vent93[1],rider?.049:.012)
 level(air93[1],pneumatic*.185)
 level(rolling[1],speed*(rider?.008:.013));''')
    edit(' if(Math.floor(t/18)!==railJoint&&speed>3)chime(71,.052,.11)', ''' if(Math.floor(t/18)!==railJoint&&speed>3){
  chime(71,.052,.087)
  // Two axles, 2.48 m apart. Schedule the second impulse on the audio clock.
  if(!muted){
   const n=ctx.createOscillator(),g=ctx.createGain(),t0=now+2.48/speed
   n.frequency.setValueAtTime(82,t0);n.frequency.exponentialRampToValueAtTime(47,t0+.066)
   g.gain.setValueAtTime(.0001,t0);g.gain.linearRampToValueAtTime(.067,t0+.008)
   g.gain.exponentialRampToValueAtTime(.0001,t0+.108)
   n.connect(g);g.connect(master);n.start(t0);n.stop(t0+.116)
  }
 }''')
    from pathlib import Path
    exchange=Path(__file__).with_name('passengers.js').read_text()
    edit('let rider=null\nfunction station(){',exchange+'\nlet rider=null\nfunction station(){quick93=null;')
    edit("   phase=target===start?'station':'turn';","   quick93=null;phase=target===start?'station':'turn';")
    edit("if(e.code==='KeyG'&&phase==='station'&&hold>4)hold=4","if(e.code==='KeyG'&&phase==='station'&&hold>4)callDeparture93()")
    edit('return {station,block,key,use,draw,step:stepTrain,','return {station,block,key,use,draw,step:stepTrain,riders93,')
    edit(' instances(personMesh,activeWalkers().map(pedestrian).concat(localWalk).filter(visible).map(v=>[v.x,height(v.x,v.s),v.s,v.y,0,0,sim*7,1]))',""" const crowd=activeWalkers().map(pedestrian).concat(localWalk).filter(visible)
 for(const q of train.riders93()){
  if(!visible(q)||Math.hypot(x-q.x,s-q.s)<.81||crowd.some(p=>distanceTo(p,q)<.70))continue
  crowd.push(q)
 }
 instances(personMesh,crowd.map(v=>[v.x,v.h??height(v.x,v.s),v.s,v.y,0,0,v.moving===false?0:sim*7,1]))""")
    return page
