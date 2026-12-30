// Coordinates are in metres, Y up. The same faces feed the game and GLB.
;(()=>{
 const homes=new Map(geoData.homes.map(([p,id])=>[+id,p]))
 const plaster=0xe6e3da, stone=0x938e85, slate=0x43484f, brass=0x99754c
 const glass=0x354858, frame=0x38393a, white=0xf5f3ed, tile=0xa55239
 function model(id,X,Z,yaw,Y,build){
  const u=Math.cos(yaw),v=Math.sin(yaw)
  const pt=(t,h,r)=>[X+t*u-r*v,Y+h,Z+t*v+r*u]
  const at=(t,r)=>[X+t*u-r*v,Z+t*v+r*u]
  const local=([a,b])=>[(a-X)*u+(b-Z)*v,(b-Z)*u-(a-X)*v]
  const ring=homes.get(id)?.map(local)
  district(X,Z,56,m=>{
   let component='shell'
   const part=name=>{component=name}
   function face(slot,c,...p){
    const verts=p.map(a=>pt(...a))
    globalThis.capture84?.(String(id),component,slot,c,verts,[X,Y,Z])
    for(let i=2;i<p.length;i++)m.tri(verts[0],verts[i-1],verts[i],c,slot==='glass'?2:0)
   }
   function box(t,y,r,w,h,d,c,slot='render'){
    const a=t-w/2,b=t+w/2,l=y-h/2,k=y+h/2,f=r-d/2,g=r+d/2
    face(slot,c,[a,l,f],[a,l,g],[a,k,g],[a,k,f])
    face(slot,c,[b,l,g],[b,l,f],[b,k,f],[b,k,g])
    face(slot,c,[a,l,f],[a,k,f],[b,k,f],[b,l,f])
    face(slot,c,[a,l,g],[b,l,g],[b,k,g],[a,k,g])
    face(slot,c,[a,k,f],[a,k,g],[b,k,g],[b,k,f])
    face(slot,c,[a,l,f],[b,l,f],[b,l,g],[a,l,g])
   }
   function shell(top,c,cap=true){
    part('footprint')
    const low=Math.min(-.5,...ring.map(a=>height(...at(...a))-Y-.42))
    const path=ring.slice()
    if(path.slice(1).reduce((s,[x,z],i)=>s+path[i][0]*z-path[i][1]*x,0)<0)path.reverse()
    for(let i=1;i<path.length;i++){
     const [a,b]=path[i-1],[x,z]=path[i]
     for(const [h,H,col,slot] of [[low,.32,stone,'base'],[.32,top,c,'render']])
      face(slot,col,[a,h,b],[a,H,b],[x,H,z],[x,h,z])
    }
    if(cap)roof({tri:(a,b,d)=>face('roof',slate,a,b,d)},path,top,0)
   }
   function light(t,y,r,w,h,n=2,side=-1,col=frame,bar=true){
    const d=k=>r+k*side
    box(t,y,d(.041),w+.18,h+.18,.115,col,'joinery')
    box(t,y,d(.109),w,h,.035,glass,'glass')
    for(let j=1;j<n;j++)box(t-w*.5+j*w/n,y,d(.14),.054,h,.044,col,'joinery')
    if(bar)box(t,y+.24*h,d(.144),w,.047,.05,col,'joinery')
    box(t,y-h*.5-.09,d(.086),w+.29,.095,.33,stone,'sill')
   }
   function gable(a,b,l,f,h,rise,c=slate,wall=plaster){
    const mid=(l+f)*.5
    for(const [x,sign] of [[a,-1],[b,1]]){
     const pts=[[x,h,l],[x,h,f],[x,h+rise,mid]]
     face('render',wall,...(sign<0?pts:pts.reverse()))
    }
    for(const [r,R,y,H] of [[l,mid,h,h+rise],[mid,f,h+rise,h]]){
     face('roof',c,[a,y,r],[a,H,R],[b,H,R],[b,y,r])
     face('soffit',c,[a,y-.08,r],[b,y-.08,r],[b,H-.08,R],[a,H-.08,R])
    }
    for(const z of [l,f])box((a+b)/2,h-.036,z,b-a,.16,.13,c,'gutter')
   }
   function apron(t,r,w,d,col,k=23){
    const cells=Math.ceil(d),cols=Math.ceil(w/2)
    const p=(j,i)=>{
     const [x,z]=at(t+w*(j/cols-.5),r+d*(i/cells-.5))
     return [x,height(x,z)+.032,z]
    }
    for(let i=0;i<cells;i++)for(let j=0;j<cols;j++)
     m.quad(p(j,i),p(j,i+1),p(j+1,i+1),p(j+1,i),col,k)
   }
   const ground=(t,r)=>height(...at(t,r))-Y
   const solid=(t,r,w,d)=>fixedWalls.push([...at(t,r),u,v,w/2,d/2])
   build({part,box,face,light,shell,gable,ground,solid,apron,at,ring,m})
  })
 }
 const base=id=>Math.min(...homes.get(id).map(q=>height(...q)))

 // K Pískovně, sections 52–53. Individual floor offsets follow the six plots.
 const ends=[-9.02,0,9.01,18,27.01,36,45.01]
 spec.arch84.row.forEach((id,i)=>{
  const t=ends[i],yaw=.6146
  const X=998.27+t*Math.cos(yaw),Z=1543.26+t*Math.sin(yaw)
  const Y=height(X+3.68,Z+2.6)
  model(id,X,Z,yaw,Y,({part,box,face,light,shell,gable,apron})=>{
   const end=i===0||i===5
   shell(5.96,plaster,end)
   part('standing-seam')
   gable(0,9,-9.16,.12,5.97,2.77)
   // Daylight to the attic, framed in the plane of the street roof.
   const pitch=r=>6.042+(.12-r)*2.77/4.64
   const dormer=i<3?2.36:6.64
   const window=9-dormer
   for(const [w,k,c] of [[.68,0,frame],[.58,.025,glass]]){
    const p=(a,r)=>[window+a*w,pitch(r)+k,r]
    face(k?'glass':'flashing',c,p(-1,-3.37),p(-1,-1.85),p(1,-1.85),p(1,-3.37))
   }
   part('dormer')
   box(dormer,7.06,-1.86,4.35,2.33,3.83,plaster)
   box(dormer,8.29,-1.92,4.55,.18,4.18,slate,'flashing')
   light(dormer,7.08,.06,2.36,1.58,2,1,frame,false)
   part('street')
   const gate=window,door=4.5+(gate<4.5?-1:1)*.18
   box(gate,1.19,.051,3.23,2.55,.19,frame,'joinery')
   for(let j=0;j<10;j++)box(gate,.115+j*.242,.155,3.06,.231,.049,0x585a59,'door')
   box(door,1.17,.063,1.13,2.42,.144,frame,'door')
   box(door,1.37,.15,.57,1.7,.065,glass,'glass')
   box(door+.42,1.16,.23,.036,.68,.054,stone,'metal')
   box(door,2.56,.45,1.54,.12,1.03,slate,'flashing')
   light(dormer,1.66,0,2.14,1.26,2,1,frame,false)
   light(dormer,4.36,0,2.48,1.78,2,1,frame,false)
   light(window,4.16,0,2.71,2.24,2,1,frame,false)
   part('balustrade')
   box(window,3,.32,3.29,.17,.81,stone,'base')
   for(const a of [-1,0,1])box(window+a*1.52,3.58,.64,.053,1,.062,frame,'metal')
   for(const a of [-1,1])box(window+a*.76,3.51,.64,1.46,.82,.02,0x889da2,'glass')
   box(window,4.08,.64,3.15,.06,.076,frame,'metal')
   box(8.89,2.99,.105,.093,6.03,.095,slate,'gutter')
   part('garden')
   for(const a of [2.26,6.65])for(const h of [1.57,4.43])
    light(a,h,-9.04,2.16,1.68,2,-1,frame,false)
   if(end){
    const x=i===0?2.47:6.57
    box(x,6.01,-11.14,5.06,.23,4.67,slate,'roof')
    light(x,4.33,-13.53,2.12,1.57)
   }
   const length=13.45-.044*t
   apron(4.5,length/2,8.97,length,0xb6aea1)
   apron(gate,length/2,3.29,length,0x938e86)
  })
 })
 // Ke Školce, section 65. The street bay is the first RÚIAN edge.
 model(14546574,1409.49,1023.32,-1.2372,-6.18,({part,box,light,shell,ring})=>{
  shell(8.68,plaster)
  part('flat-roof')
  box(4.14,8.68,1.79,9.12,.32,4.94,slate,'flashing')
  box(4.14,8.46,-.22,8.79,.16,.61,white)
  part('plinth')
  box(4.14,1.11,0,8.29,2.63,.19,0x887f73,'base')
  light(4.12,1.84,-.09,6.42,.88,6,-1,white,false)
  for(const [y,panels] of [[3.89,[0xba405c,0x809972]],[6.93,[0x769abc,0xdfc435]]]){
   part('ribbon-'+y)
   box(4.14,y,-.066,8.55,1.78,.22,0x67696a,'reveal')
   for(let j=0;j<8;j++){
    const t=.77+j*.963
    if(j===(y>5?0:2)||j===5){
     box(t,y,-.19,.91,1.72,.092,panels[j===5?1:0],'infill')
    }else{
     box(t,y,-.175,.93,1.58,.065,white,'joinery')
     box(t,y,-.224,.819,1.46,.045,y>5?0x778794:glass,'glass')
     box(t,y+.31,-.26,.84,.042,.034,white,'joinery')
    }
   }
   box(4.14,y-.91,-.12,8.62,.105,.44,white,'sill')
   box(4.14,y-1.54,-.068,8.72,1.14,.36,plaster)
  }
  part('returns')
  for(const x of [-.04,8.32]){
   for(const y of [3.89,6.93])for(const r of [.54,1.58,2.62]){
    box(x,y,r,.18,1.68,1.03,white,'joinery')
    box(x+(x<0?-.11:.11),y,r,.052,1.54,.933,glass,'glass')
   }
  }
 })
 model(121427234,1391.99,1017.58,1.9924,-5.22,({part,box,light,shell,face,apron})=>{
  shell(2.84,0xbeb9ac,false)
  part('sheet-roof')
  face('roof',slate,[-.27,3.01,-.31],[-.27,2.85,9.14],[4.84,2.85,9.14],[4.84,3.01,-.31])
  box(2.27,2.93,0,5.16,.19,.56,slate,'gutter')
  for(let j=0;j<31;j++)box(j*.166-.22,2.885,-.27,.064,.13,.14,0x777671,'metal')
  part('sliding-doors')
  box(2.29,1.29,-.084,3.92,2.69,.2,0xd1c9bb)
  for(let i=0;i<16;i++)box(.63+i*.222,1.24,-.203,.215,2.45,.082,0x995c4b,'door')
  box(2.29,2.58,-.26,4,.083,.177,frame,'metal')
  box(2.29,1.23,-.27,.048,2.49,.059,frame,'metal')
  for(const r of [2.1,5.06,7.52]){
   box(-.05,1.69,r,.12,1.42,1.74,white,'joinery')
   for(const j of [-1,0,1])box(-.14,1.69,r+j*.52,.06,1.27,.45,0x667675,'glass')
  }
  apron(2.29,-1.39,4.26,2.81,0x827e77,22)
 })

 // 8. května. The grade drops by two metres towards the garden. One gallery
 // on the street and an exposed plinth at the back, not two stacked galleries.
 model(14546451,1205.06,823.89,-.207,-16.04,({part,box,light,shell,gable,solid,apron})=>{
  shell(5.64,0xd7cfb9,false)
  part('roof')
  gable(-.29,15.57,-1.34,6.42,5.64,2.52,0x514f4d,0xcac1ae)
  for(const x of [.08,4.78,9.52,14.98]){
   light(x+.12<1?1.64:x-.63,1.58,0,1.67,1.55,3,-1,white)
   light(x+.12<1?1.64:x-.63,4.44,0,1.32,1.67,2,-1,white)
  }
  for(const x of [1.71,5.72,10.06,13.58])
   for(const y of [-.7,1.49,4.38])light(x,y,6.07,1.37,1.18,2,1,white)
  part('entry')
  box(6.76,1.19,-.09,1.24,2.46,.21,frame,'door')
  box(6.76,1.52,-.216,.91,1.41,.054,glass,'glass')
  apron(6.76,-1.27,2.21,2.61,0xb7af9d)
  part('gallery')
  box(7.31,2.93,-.62,14.59,.195,1.52,0xb8b3a5,'base')
  box(7.3,3.98,-1.32,14.39,.082,.084,frame,'metal')
  for(let i=0;i<86;i++)box(.19+i*.167,3.48,-1.31,.153,.92,.061,0x275b4b,'balustrade')
  for(const x of [.18,4.85,9.57,14.42]){
   box(x,4.25,-1.25,.126,2.83,.13,frame,'metal')
   box(x,1.34,-1.21,.163,3.18,.16,stone,'base')
   solid(x,-1.21,.23,.23)
  }
  for(const x of [.19,14.41])box(x,3.51,-.66,.08,.91,1.32,0x275b4b,'balustrade')
 })
 // Ke Školce. Segment the wall at grade changes; open gate clear to the path.
 model('MS-parcela',1402.9,1019.35,1.9,0,({part,box,solid,ground,m})=>{
  part('piers')
  for(let j=-5;j<=6;j++){
   const t=2.75*j-1.375,h=ground(t,0)
   box(t,h+.86,0,.4,2.05,.42,stone,'masonry')
   for(let k=1;k<7;k++)box(t,h+.261*k,0,.425,.026,.441,0x716f68,'mortar')
   box(t,h+1.86,0,.51,.102,.51,0xb4b0a7,'masonry')
   solid(t,0,.47,.47)
   if(j===6||j===0)continue
   const c=t+1.375,y=ground(c,0)
   box(c,y+.083,0,2.41,.49,.28,stone,'masonry')
   for(const k of [.31,1.47])box(c,y+k,0,2.41,.05,.058,frame,'metal')
   for(let k=-8;k<=8;k++)box(c+k*.135,y+.88,0,.014,1.14,.026,frame,'metal')
   solid(c,0,2.41,.29)
  }
  part('gate')
  for(const t of [-1.23,1.23]){
   for(const k of [.14,1.47])box(t,ground(t,0)+k,-.62,.06,.053,1.25,frame,'metal')
   for(let j=1;j<=9;j++)box(t,ground(t,0)+.81,-j*.136,.032,1.35,.032,frame,'metal')
   solid(t,-.62,.13,1.28)
  }
  frontage(m,1402.9,1019.35,1.9).label('MŠ STRANČICE',2.76,.08,ground(2.76,0)+1.06,1.53,.47,white,frame)
 })
 // Passage between the station and the western annex, views 211–220.
 model(-367956645,865.77,895.09,-1.554, -14.18,({part,box,light,apron})=>{
  part('alley')
  box(5.06,2.75,.116,10.12,4.38,.096,0xdfdcd4)
  box(5.06,.27,.12,10.12,.96,.16,0xba9d96,'base')
  for(const y of [1.72,2.92])box(5.06,y,.169,10.12,.018,.02,stone,'joint')
  for(const t of [3.05,4.24,8.48])box(t,t>8?.57:4.48,.184,.71,.29,.082,frame,'vent')
  light(7.1,2.42,.16,.87,1.39,2,1)
  for(let j=0;j<7;j++)box(6.67+j*.145,2.42,.39,.026,1.51,.026,slate,'metal')
  box(8.67,3.89,.38,.99,.69,.5,white,'equipment')
  for(let j=0;j<7;j++)box(8.67,3.65+.08*j,.643,.83,.038,.033,stone,'vent')
  apron(5,1.64,10.22,3.11,0xa39e92)
 })
 model('14544679-passage',869.12,896.76,-1.568,-13.95,({part,box,light})=>{
  part('quoins')
  for(const t of [.29,11.83]){
   for(let j=0;j<18;j++)box(t,1.36+j*.361,-.19,j%2?.65:.86,.315,.24,0xb6aaa0,'masonry')
   box(t,1.06,-.2,1.02,.16,.42,stone,'sill')
  }
  box(1.13,3.67,-.39,.115,7.74,.116,0x81928c,'gutter')
  box(1.13,.14,-.38,.175,.84,.19,0x646e6a,'gutter')
  part('plinth')
  box(6.07,.3,-.155,12.19,1.56,.31,0xb0a2a3,'base')
  box(6.07,1.12,-.224,12.22,.16,.38,stone,'sill')
  for(const t of [3.03,8.98]){
   light(t,2.48,-.16,1.07,2.03,2,-1,frame)
   for(let j=-3;j<=3;j++)box(t+.142*j,2.47,-.39,.024,2.02,.026,frame,'metal')
   for(let j=-2;j<=2;j++)box(t+j*.31,3.73-.023*j*j,-.215,.289,j?.29:.46,.238,stone,'masonry')
  }
 })
 // Sokolská wing. Recessed windows, raised central bay, transverse gable.
 model('14548020-front',901.15,906.76,-.483,-13.65,({part,box,face,light,gable})=>{
  part('cornice')
  box(12.05,3.48,-.45,24.32,7.27,.91,plaster)
  box(12.05,.47,-.93,24.57,1.47,.31,stone,'base')
  box(12.05,1.24,-1.02,24.63,.19,.38,white,'sill')
  box(12.05,6.98,-.84,24.74,.25,.68,stone,'sill')
  part('risalit')
  box(12.02,3.71,-1.09,7.03,7.82,.83,white)
  face('render',white,[8.5,7.59,-1.5],[12.02,9.61,-1.5],[15.54,7.59,-1.5])
  for(const s of [-1,1]){
   const a=12.02+s*3.87
   const p=[[12.02,9.69,-1.88],[12.02,9.69,3.8],[a,7.48,3.8],[a,7.48,-1.88]]
   face('roof',tile,...(s===1?p:p.reverse()))
   box(a,7.44,.85,.138,.17,5.68,brass,'gutter')
  }
  part('windows')
  for(const t of [1.9,4.24,6.64,17.4,19.8,22.17]){
   light(t,3.48,-.92,1.47,2.21,3,-1,brass)
   box(t,.63,-1.105,1.26,.58,.11,frame,'vent')
  }
  for(const h of [3.57,6.75])light(12.02,h,-1.53,3.55,1.82,4,-1,brass)
  part('pitch')
  gable(-.36,24.49,-1.27,10.44,7.19,2.67,tile)
  for(const t of [5.89,18.42]){
   box(t,9.88,4.24,.67,1.55,.61,0xa57158,'brick')
   box(t,10.69,4.24,.81,.149,.76,stone,'flashing')
  }
 })
})()
