
 // Ke Školce, bend north of the school. Footprint anchors follow the MP4
 // sequence from 446 to 460 s. Heights, rear details and bays are estimates.
 {
  const x=1403.22,z=953.58,y=height(x,z)-.13
  model(14546485,x,z,.279,y,({shell,part,gable,face,box,light})=>{
   const wall=0xc8c5b7, red=0x934740
   shell(3.43,wall,true)
   part('main-roof')
   gable(-12.64,.24,-6.42,.25,3.54,2.77,red,wall)
   part('street-gable')
   const a=-9.92,b=-5.32,t=(a+b)/2,r=.285
   face('render',wall,[a,3.44,r],[b,3.44,r],[b,4.38,r],[t,6.12,r],[a,4.38,r])
   for(const [u,v,h,H] of [[a,t,4.36,6.13],[t,b,6.13,4.36]]){
    face('roof',red,[u,h,.43],[u,h,-3.62],[v,H,-3.62],[v,H,.43])
   }
   for(const [u,h,w,H,n] of [[t,4.49,1.35,1.37,2],[t,1.56,1.42,1.36,2],[-2.65,1.76,1.38,1.43,2]]){
    light(u,h,.31,w,H,n,1,white,false)
   }
   box(-4.84,1.04,.061,.9,2.13,.14,0xb7af97,'door')
   part('side-gable')
   for(const [h,r] of [[4.5,-3.05],[1.57,-1.98],[1.58,-4.41]]){
    box(.074,h,r,.12,1.26,1.04,white,'joinery')
    box(.157,h,r,.055,1.08,.88,glass,'glass')
    box(.189,h,r,.032,1.1,.051,white,'joinery')
   }
   part('chimney')
   box(-1.86,5.51,-3.29,.49,1.72,.47,0xd1c4b8,'masonry')
   box(-1.86,6.41,-3.29,.623,.118,.59,stone,'coping')
  })
 }
 {
  const x=1372.91,z=935.05,y=height(1376.5,944.9)-.035
  model(14546523,x,z,.279,y,({shell,part,face,box,light})=>{
   const wall=0xd4d3c7
   shell(6.13,wall)
   part('hip-roof')
   const A=[-.28,6.19,-.43],B=[13.21,6.19,-.43],C=[13.21,6.19,9.7],D=[-.28,6.19,9.7]
   const E=[3.03,8.72,4.49],F=[9.72,8.72,4.49]
   for(const p of [[A,E,F,B],[B,F,C],[C,F,E,D],[D,E,A]])face('roof',0x945044,...p)
   for(const [r,w] of [[-.43,13.49],[9.7,13.49]])box(6.465,6.147,r,w,.162,.13,frame,'gutter')
   const yRoof=r=>8.72-(r-4.49)*(8.72-6.19)/5.21
   const dormer=(t,r)=>{
    const y=yRoof(r)
    box(t,y-.011,r-.61,1.78,1.18,1.43,wall,'render')
    box(t,y+.614,r-.63,1.97,.128,1.64,slate,'flashing')
    light(t,y+.059,r+.129,1.26,.782,2,1,frame,false)
   }
   part('dormer')
   dormer(9.2,7.59)
   part('street')
   const top=[1.52,4.75,8.19,11.44],bottom=[1.52,5.47,8.37,11.44]
   for(const t of top)light(t,4.63,9.43,1.48,1.45,2,1,0x35483f,false)
   for(const t of bottom)light(t,1.62,9.43,1.29,1.21,2,1,0x35483f,false)
   box(3.38,1.01,9.477,1.18,2.12,.148,frame,'door')
   box(3.38,1.46,9.56,.74,.96,.071,glass,'glass')
   box(3.38,2.23,9.82,1.72,.111,.82,slate,'flashing')
   for(const t of [.29,12.59])box(t,3.08,9.48,.112,6.28,.116,frame,'gutter')
   part('side')
   for(const [r,h] of [[2.32,1.61],[6.91,1.61],[2.32,4.65],[6.91,4.65]]){
    box(12.94,h,r,.14,1.32,1.47,0x303a33,'joinery')
    box(13.033,h,r,.07,1.15,1.29,glass,'glass')
    box(13.076,h,r,.035,1.16,.058,frame,'joinery')
   }
   part('chimney')
   box(4.23,8.25,4.21,.55,1.8,.51,wall,'render')
   box(4.23,9.17,4.21,.66,.132,.631,stone,'coping')
  })
 }
 {
  const x=1401.98,z=973.34,y=height(x,z)-.27
  model(25532529,x,z,.292,y,({shell,gable,box,part,light,face})=>{
   const wall=0xe0ded2
   shell(4.67,wall)
   part('roof')
   gable(-15.43,.26,-.37,8.41,4.73,2.28,0x4b4945,wall)
   part('street-end')
   for(const [h,r,w,H] of [[1.45,2.04,1.13,1.13],[2.58,5.78,1.42,1.19],[4.58,4.02,1.47,1.48]]){
    box(.075,h,r,.14,H+.12,w+.13,0x686457,'joinery')
    box(.16,h,r,.052,H,w,glass,'glass')
    box(.194,h,r,.033,H,.057,frame,'joinery')
   }
   part('glazed-veranda')
   box(.51,3.69,4.03,1.24,.17,4.14,0xbab4a7,'base')
   box(1.11,4.18,4.03,.095,.85,4.04,0x645649,'wood')
   box(1.153,4.795,4.03,.058,.438,3.91,glass,'glass')
   for(const r of [2.05,2.7,3.37,4.03,4.69,5.35,6.02])
    box(1.18,4.46,r,.099,1.536,.093,0x5b5146,'wood')
   for(const h of [4.57,5.15])box(1.183,h,4.04,.121,.065,4.098,0x584a40,'wood')
   for(const r of [2.045,6.026]){
    box(.559,4.3,r,1.16,1.18,.107,0x62574b,'wood')
    box(.573,4.88,r,1.05,.378,.122,glass,'glass')
    box(.572,4.91,r,.071,.503,.154,0x5b5146,'wood')
   }
   face('roof',0x53504a,[.02,5.62,1.843],[.02,5.62,6.213],[1.359,5.21,6.213],[1.359,5.21,1.843])
   box(1.342,5.18,4.03,.155,.145,4.39,slate,'gutter')
   part('garden-side')
   for(const t of [-12.11,-7.3,-2.62])light(t,3.57,-.104,1.32,1.31,2,-1,0xa7a299,false)
   box(-9.01,6.25,4.23,.54,1.69,.55,stone,'masonry')
  })
 }

 // Light metal fence on top of a concrete plinth. Reuse the pre-existing
 // panel positions, gaps and collision bounds to retain the entrances.
 for(const [x,z,u,v,w,d] of spec.arch84.fence09){
  model('Ke-Skolce-plot-'+x,x,z,Math.atan2(v,u),height(x,z),({part,box,solid,ground,face})=>{
   const clear=2*w-.19, edge=clear/2
   const dy=ground(edge,0)-ground(-edge,0)
   const Y=(t,h,r)=>[t,h+dy*t/clear,r]
   part('base')
   box(0,.075,0,clear,.39,.255,stone,'base')
   part('fence')
   for(const t of [-edge,edge])box(t,.67+ground(t,0),0,.09,1.37,.108,0xd4d7d3,'metal')
   for(const [h,S] of [[.285,.31],[1.13,1.17]]){
    face('metal',0xcdd1cf,Y(-edge,h,-.041),Y(edge,h,-.041),Y(edge,S,-.041),Y(-edge,S,-.041))
   }
   for(let j=0;j<23;j++){
    const t=-edge+(j+.5)*clear/23
    box(t,.712+dy*t/clear,0,.022,.863,.025,0xb7bbb8,'metal')
   }
   solid(0,0,2*w,2*d)
  })
 }
 district(1416,968,21,m=>{
  // Coloured apron follows the outside of the bend. The paved finish
  // is sampled on the same height field as the adjoining roadway.
  const path=[[1411.88,964.04],[1413.14,962.58],[1416.62,963.14],[1417.45,969.67],
              [1416.02,971.86],[1414.38,971.29],[1414.19,967.15],[1411.88,964.04]]
  roof({tri:(a,b,c)=>drape(m,[a,b,c],(x,z)=>height(x,z)-earth(x,z)+.017,0x9e514a,23)},path,0,0)
  for(const [x,z,size,seed] of [[1421.8,969.96,9.1,4],[1419.29,964,7.8,5],[1417.14,960.74,9.2,5]]){
   if(passable(x,z)&&!blocked(x,z)&&!overlapsPaving(x,z,1,0,.5,.5))tree(m,x,z,size,seed)
  }
 })
