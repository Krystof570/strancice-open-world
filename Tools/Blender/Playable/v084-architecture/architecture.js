// Coordinates are in metres, Y up. The same faces feed the game and GLB.
;(()=>{
 const homes=new Map(geoData.homes.map(([p,id])=>[+id,p]))
 const plaster=0xe6e3da, stone=0x938e85, slate=0x43484f, brass=0x99754c
 const glass=0x354858, frame=0x38393a, white=0xf5f3ed, tile=0xa55239
 // Keep export components independent. The game uploads adjacent models
 // together, with one conservative radius per continuous frontage.
 const batches=new Map()
 function place(id,X,Z,draw){
  const key=String(id)
  let group=id,center=[X,Z,42]
  if(key.startsWith('Prumyslova-')){
   group='Prumyslova';center=[602,580,26]
  }else if(key.startsWith('Ke-Skolce-plot-')||[14546485,14546523,25532529].includes(id)){
   group='Ke-Skolce';center=[1392,954,32]
  }else if(spec.arch84.row.includes(id)){
   group='K-Piskovne';center=[1013,1554,48]
  }else if(key.startsWith('14544679-')||id===-367956645){
   group='station';center=[876,890,35]
  }else if(id===14546574||id==='MS-parcela'){
   group='MS';center=[1439,1027,61]
  }else if(id==='14545942-gym')center=[725,1134,45]
  if(!batches.has(group))batches.set(group,{center,draws:[]})
  batches.get(group).draws.push(draw)
 }
 function model(id,X,Z,yaw,Y,build){
  const u=Math.cos(yaw),v=Math.sin(yaw)
  const pt=(t,h,r)=>[X+t*u-r*v,Y+h,Z+t*v+r*u]
  const at=(t,r)=>[X+t*u-r*v,Z+t*v+r*u]
  const local=([a,b])=>[(a-X)*u+(b-Z)*v,(b-Z)*u-(a-X)*v]
  const ring=homes.get(id)?.map(local)
  place(id,X,Z,m=>{
   let component='shell'
   const part=name=>{component=name}
   function face(slot,c,...p){
    const verts=p.map(a=>pt(...a))
    globalThis.capture84?.(String(id),component,slot,c,verts,[X,Y,Z])
    let material=spec.arch84.materials?.[slot]??(slot==='glass'?2:0)
    if(material===44&&(c>>16)>1.24*(c&255))material=43
    for(let i=2;i<p.length;i++)m.tri(verts[0],verts[i-1],verts[i],c,material)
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


 // K Pískovně, sections 52–53. Individual floor offsets follow the six plots.
 const ends=[-9.02,0,9.01,18,27.01,36,45.01]
 spec.arch84.row.forEach((id,i)=>{
  const t=ends[i],yaw=.6146
  const X=998.27+t*Math.cos(yaw),Z=1543.26+t*Math.sin(yaw)
  const Y=height(X+3.68,Z+2.6)
  model(id,X,Z,yaw,Y,({part,box,face,light,shell,gable,apron,ground,solid})=>{
   const end=i===0||i===5
   shell(5.96,plaster,end)
   part('standing-seam')
   gable(0,9,-9.16,.12,5.97,2.77)
   // Daylight to the attic, framed in the plane of the street roof.
   const pitch=r=>6.042+(.12-r)*2.77/4.64
   const dormer=i<3?2.33:6.67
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
   const a=gate-1.645,b=gate+1.645
   apron(a/2,length/2,a,length,0xb6aea1)
   apron((b+9)/2,length/2,9-b,length,0xb6aea1)
   apron(gate,length/2,3.29,length,0x938e86)
   // Low boundary between forecourts. Stop well short of the through path.
   if(i<5){
    part('divider')
    for(let j=0;j<4;j++){
     const r=1.38+2.35*j
     box(8.97,ground(8.97,r)+.121,r,.17,.46,2.35,stone,'base')
     box(8.97,ground(8.97,r)+.37,r,.199,.067,2.35,slate,'coping')
     solid(8.97,r,.19,2.35)
    }
   }
  })
 })
 // Ke Školce, section 65. The street bay is the first RÚIAN edge.
 model(14546574,1409.49,1023.32,-1.2372,-6.18,({part,box,light,shell,ring})=>{
  shell(8.68,plaster)
  part('flat-roof')
  box(4.14,8.68,1.79,9.12,.32,4.94,slate,'flashing')
  box(4.14,8.46,-.22,8.79,.16,.61,white)
  part('plinth')
  box(4.14,1.11,0,8.29,2.63,.16,0x887f73,'base')
  light(4.12,1.84,-.09,6.42,.88,6,-1,white,false)
  for(const [y,panels] of [[3.89,[0xba405c,0x809972]],[6.93,[0x769abc,0xdfc435]]]){
   part('ribbon-'+y)
   box(4.14,y,-.045,8.55,1.78,.175,0x67696a,'reveal')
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
   box(4.14,y-.907,-.128,8.62,.086,.39,white,'sill')
   box(4.14,y-1.54,-.048,8.72,1.12,.158,plaster)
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
 model('MS-parcela',1402.9,1019.35,1.9,0,({part,box,solid,ground,m,at})=>{
  part('piers')
  for(let j=-3;j<=6;j++){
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
  for(const [a,b] of [[-5.22,-2.14],[4.07,-2.52],[7.74,-3.14]]){
   const [x,z]=at(a,b)
   if(passable(x,z)&&!overlapsPaving(x,z,1,0,.41,.41))broadleaf(m,x,z,a>6?6.24:4.84,4)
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
  for(const t of [8.98]){
   light(t,2.48,-.16,1.07,2.03,2,-1,frame)
   for(let j=-3;j<=3;j++)box(t+.142*j,2.47,-.39,.024,2.02,.026,frame,'metal')
   for(let j=-2;j<=2;j++)box(t+j*.31,3.73-.023*j*j,-.215,.289,j?.29:.46,.238,stone,'masonry')
  }
 })
 // Station door on the track side. Align the landing to the surveyed
 // middle bay, not the track axis. A separate path remains beside the steps.
 model('14544679-platform',879.72,884.64,.002,-13.93,({part,box,ground,solid,apron,face})=>{
  part('platform')
  apron(.78,-1.96,22.72,3.62,0xa69d91)
  const door=2.58,foot=ground(door,-1.41)
  for(let i=0;i<3;i++){
   const h=.173*(i+1),d=1.64-.32*i
   box(door,foot+h-.089,-d/2,1.76,.18,d,0x848382,'steps')
   box(door,foot+h,-d,1.78,.036,.079,0xb8b3a5,'nosing')
  }
  solid(door,-.81,1.84,1.66)
  part('handrails')
  for(const x of [door-.852,door+.852]){
   for(const [z,y] of [[-1.57,.14],[-.92,.52],[-.07,.52]])
    box(x,foot+y+.425,z,.053,.91,.054,frame,'metal')
   for(const h of [.46,.91]){
    box(x,foot+h+.52,-.5,.049,.048,.91,frame,'metal')
    const p=(s,d)=>[x+d,foot+h+.14+.38*s,-1.57+.65*s]
    face('metal',frame,p(0,-.032),p(1,-.032),p(1,.032),p(0,.032))
   }
  }
  part('window-heads')
  for(const t of [-8.85,-6.28,8.24,10.82]){
   for(let j=-2;j<=2;j++)box(t+j*.253,3.37-.023*j*j,-.196,.237,j?.247:.364,.095,stone,'masonry')
   for(let j=-3;j<=3;j++)box(t+j*.13,1.89,-.206,.021,1.94,.027,frame,'metal')
   for(const h of [1.47,2.24])box(t,h,-.208,1.01,.026,.036,frame,'metal')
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

 // CP alignment at U Parku offset to the observed edge behind the verge.
 model('U-Parku',952.87,714.82,-1.4722,0,({part,box,solid,ground,at})=>{
  const L=38.7/14
  for(let i=0;i<14;i++){
   const t=i*L,c=t+L/2
   const x=at(c,0)
   if(overlapsPaving(...x,.09844,-.99514,L/2+.18,.26))continue
   const y=ground(c,0)
   part('brick')
   box(c,y+.27,0,L,.84,.285,0xab554e,'masonry')
   box(c,y+.708,0,L,.085,.34,0xb28c81,'coping')
   box(t,ground(t,0)+.78,0,.382,1.98,.392,0xa54a43,'masonry')
   box(t,ground(t,0)+1.78,0,.467,.096,.47,0x844743,'coping')
   part('pickets')
   for(let j=0;j<15;j++)box(t+.225+j*(L-.45)/14,y+1.17,0,.105,.92,.058,0x4a3731,'wood')
   for(const h of [.84,1.48])box(c,y+h,.054,L,.067,.067,frame,'metal')
   solid(c,0,L,.36)
  }
 })
 // Preserve driveway clearances from the CP/road intersection step.
 for(const [x,z,u,v,w,d,kind,gate] of spec.arch84.panels){
  model('Prumyslova-'+x,x,z,Math.atan2(v,u),height(x,z),({part,box,solid,ground})=>{
   const W=2*w-.232
   part('plinth')
   box(0,.039,0,W,.33,.23,stone,'base')
   solid(0,0,W,.24)
   part('steel')
   for(const s of [-1,1]){
    const t=W*s/2
    box(t,.71+ground(t,0),0,gate===s?.165:.085,1.73,.14,0x838991,'metal')
   }
   for(const y of [.23,1.45])box(0,y,0,W,.083,.086,0x999d9e,'metal')
   const n=kind===1?10:21
   for(let i=0;i<n;i++)box(W*((i+.5)/n-.5),.85,0,kind===1?.021:.085,1.17,.029,0x484e52,'metal')
  })
 }
 model('Revolucni-40',818,990.1,.489,0,({part,box,solid,ground})=>{
  part('brick-wall')
  for(let i=0;i<12;i++){
   const t=(i+.5)*1.51,h=ground(t,0)
   box(t,h+.78,0,1.515,1.93,.31,0xa25d45,'brick')
   box(t,h+1.765,0,1.515,.113,.415,0x79594b,'coping')
   box(t,h+.093,0,1.515,.25,.355,0x756d61,'base')
   solid(t,0,1.51,.35)
  }
 })
 // K1: tapered arch blocks follow the retained openings, with proper soffits.
 model('27498506-arcade',936.98,965.15,-2.202,-9.18,({part,box,face})=>{
  for(let i=0;i<=3;i++){
   const t=3.664*i
   part('pilasters')
   box(t,-1.18,-.204,.295,2.38,.29,0xd1ae9b,'masonry')
   box(t,-2.31,-.223,.43,.45,.37,stone,'base')
   box(t,-.065,-.25,.48,.175,.44,0xe8cdb5,'capitals')
   if(i===3)break
   part('arch-'+i)
   for(let j=0;j<13;j++){
    const a=(j+.028)*Math.PI/13,b=(j+.972)*Math.PI/13
    const l=j===6?1.47:1.55,h=j===6?1.98:1.774,d=j===6?-.485:-.39
    const p=(u,r,z)=>[t+1.832+Math.cos(u)*r,.296*r*Math.sin(u),z]
    const A=p(a,l,d),B=p(b,l,d),C=p(b,h,d),D=p(a,h,d)
    const E=p(a,l,-.11),F=p(b,l,-.11),G=p(b,h,-.11),H=p(a,h,-.11)
    const c=j===6?0xf8ead4:0xe9d2b9
    for(const quad of [[A,B,C,D],[H,G,F,E],[A,E,F,B],[C,G,H,D],[A,D,H,E],[B,F,G,C]])
     face('masonry',c,...quad)
   }
  }
 })
 model('26715031-gables',926.4,977.61,.643,1.63,({part,box,face})=>{
  for(const t of [3.77,18.42,25.79,40.31]){
   part('verge-'+t)
   for(const a of [-1,1]){
    const e=t+3.68*a
    const f=[[t,1.73,-.37],[e,.035,-.37],[e,.21,-.37],[t,1.916,-.37]]
    const g=[f[3],f[2],[e,.21,.17],[t,1.916,.17]]
    face('bargeboard',plaster,...(a>0?f.reverse():f))
    face('flashing',tile,...(a>0?g.reverse():g))
   }
   box(t,.38,-.29,1.42,.105,.32,plaster,'sill')
   box(t,.714,-.361,.065,.515,.066,white,'joinery')
  }
 })
 // K5–K7: retain V083 roof planes. Add physical end courses and panel supports.
 model('14544661-hall',838.1,935.04,-.733,0,({part,box,face})=>{
  for(const side of [-1,1]){
   const t=side*15.46
   part('end-bay')
   for(const sign of [-1,1]){
    const p=[[t,-.49,0],[t,-2.267,sign*7.61],[t,-2.46,sign*7.61],[t,-.68,0]]
    face('flashing',stone,...(side*sign>0?p:p.reverse()))
   }
   box(t,-1.73,0,.175,.092,15.46,plaster,'cornice')
   part('rainwater')
   box(0,-2.23,7.66*side,31.12,.158,.183,0x5d686d,'gutter')
   for(const x of [-14.45,14.45])for(let i=0;i<5;i++)
    box(x,-2.61-1.64*i,7.52*side,.204,.063,.193,slate,'metal')
  }
 })
 model('14545942-gym',695.4,1115.8,-.452,0,({part,box})=>{
  for(const [x,z,w,d] of [[8.83,13.07,17.33,25.89],[28.09,43.32,7.87,19.65],
      [19.34,37.31,7.77,10.48],[10.43,49.12,7.73,10.11]]){
   part('solar-'+x)
   for(const a of [-1,1]){
    box(x,12.359,z+a*d/2,w,.26,.133,0xb7b8b2,'coping')
    box(x+a*w*.31,12.324,z,.07,.07,d-1.61,frame,'mounts')
    box(x+a*w*.5,12.52,z,.22,.077,d+.23,0xcacbc6,'flashing')
   }
  }
  part('gym-front')
  for(const x of [1.4,5.75,10,14.37]){
   box(x,5.44,-.22,.31,.29,.26,stone,'base')
   for(const y of [6.22,8.75,11.38])box(x,y,-.269,.235,.085,.114,slate,'metal')
  }
 })
 district(742,1119,46,m=>{
  const {at}=frontage(m,715.69,1097.92,.5745)
  // Two groups of angled parking spaces separated by the visible entrance.
  for(const [start,n] of [[5,5],[27.2,9]]){
   const end=start+n*2.83
   ribbon(m,at(start,6.35),at(end+1.13,6.35),5.02,0xa49d94,23,.045)
   for(let j=0;j<=n;j++){
    const t=start+j*2.83
    ribbon(m,at(t,3.98),at(t+1.13,8.68),.092,0xe6e1d3,0,.068)
   }
  }
 })
 // Two paved forecourts traced from ČÚZK orthophoto. The western part
 // already exists in the baked core. Sample both triangles of each terrain
 // cell so walking height and drive lanes remain unchanged.
 for(const {ring,surface} of spec.arch84.parking){
  const [a,b,c,d]=bounds(ring)
  district((a+c)/2,(b+d)/2,Math.hypot(c-a,d-b)/2,m=>{
   const paved=surface==='paved'
   roof({tri:(p,q,r)=>drape(m,[p,q,r],
    (x,z)=>height(x,z)-earth(x,z)+.018,
    paved?0x9d9890:0x787777,paved?23:22)},ring,0,0)
  })
 }
 for(const {center,draws} of batches.values())district(...center,m=>{
  for(const draw of draws)draw(m)
 })
})()
