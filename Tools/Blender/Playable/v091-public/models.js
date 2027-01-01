 // Revoluční, RÚIAN 93906404. A low flat commercial volume with the roof
 // equipment visible in orthophoto. Place no inferred brand or shop windows.
 model(93906404,309.01,1211.15,-.00046,height(337,1212)-.08,
  ({part,shell,box,apron})=>{
   const facade=0xbcb9af,roofGrey=0x9d9f9e
   shell(5.43,facade,false)
   part('flat-roof')
   box(32.52,5.49,12.49,65.02,.16,25,roofGrey,'base')
   for(const z of [.05,24.93])box(32.52,5.67,z,65.02,.43,.28,0xbfbeb7,'base')
   for(const t of [.09,64.99])box(t,5.67,12.49,.28,.43,25.05,0xbfbeb7,'base')
   part('roof-equipment')
   box(25.24,5.76,9.74,5.33,.46,4.35,0x7d817e,'metal')
   for(const t of [23.68,25.1,26.49]){
    box(t,6.12,9.51,1.15,.42,2.4,0xa0a5a3,'equipment')
    for(let i=0;i<5;i++)box(t,6.338,8.52+.47*i,1.04,.037,.14,0x555b59,'vent')
   }
   for(const [t,z] of [[11.7,4.2],[27.58,4.1],[43.52,4.1],[57.38,4.2],[30.88,12.2]]){
    box(t,5.67,z,1.19,.25,1.16,white,'masonry')
    box(t,5.808,z,.96,.035,.92,0xb9c2c1,'glass')
   }
   part('north-eave')
   box(32.52,5.13,-.31,65.05,.264,.72,0x696b69,'metal')
   box(32.52,.23,-.067,64.88,.45,.116,0xaaa79c,'base')
   // The orthophoto resolves the front awning; the covered door layout
   // remains schematic under it.
   box(42.59,2.85,-.56,6.04,.188,1.2,0x686966,'metal')
   box(42.59,1.24,-.078,3.54,2.45,.14,frame,'joinery')
   box(42.59,1.37,-.163,3.21,2.05,.059,glass,'glass')
   for(const x of [41.09,42.59,44.08])box(x,1.29,-.204,.063,2.33,.056,frame,'joinery')
  })

 // Station kiosk and shelter, sequence 0039 at 247–269 s. The lift and
 // the track remain the position references. The small buildings carry
 // no commercial signs or guessed interior.
 model('station-kiosk',899.78,891.62,-.51,height(899.78,891.62),({part,box,face,solid})=>{
  part('wooden-shell')
  box(0,.086,0,2.77,.23,2.63,0x737167,'base')
  box(0,1.255,0,2.45,2.47,2.37,0x79523a,'wood')
  for(const z of [-1.189,1.189])for(let i=0;i<15;i++)
   box(0,.17+i*.159,z,2.43,.144,.032,i%3===0?0x8c633f:0x9a6e49,'wood')
  for(const x of [-1.242,1.242])for(let i=0;i<15;i++)
   box(x,.17+i*.159,0,.033,.146,2.34,0x8a603e,'wood')
  part('roof')
  const a=[-1.48,2.46,-1.45],b=[1.48,2.46,-1.45]
  const c=[1.48,2.46,1.45],d=[-1.48,2.46,1.45],e=[-.81,2.91,0],f=[.81,2.91,0]
  for(const polygon of [[a,e,f,b],[b,f,c],[c,f,e,d],[d,e,a]])face('roof',0x444642,...polygon)
  part('service-window')
  box(.22,1.57,1.231,1.32,1.12,.139,frame,'joinery')
  box(.22,1.64,1.315,1.12,.79,.032,glass,'glass')
  box(.22,1.15,1.383,1.43,.085,.38,slate,'flashing')
  box(-.71,1.15,-1.222,.69,2.14,.083,0x514037,'door')
  solid(0,0,2.52,2.44)
 })
 model('station-shelter',911.3,884.28,.034,height(911.3,884.28),({part,box,face,solid,ground})=>{
  part('frame')
  for(const t of [-1.92,1.92])for(const r of [-.7,.74]){
   const h=r>0?2.36:2.56
   box(t,(h+ground(t,r))/2,r,.083,h-ground(t,r),.083,frame,'metal')
   solid(t,r,.12,.12)
  }
  for(const r of [-.77,.82])box(0,r>0?2.38:2.56,r,4.14,.113,.108,frame,'metal')
  part('polycarbonate')
  face('roof',0xa3a59b,[-2.08,2.64,-.91],[-2.08,2.43,.93],[2.08,2.43,.93],[2.08,2.64,-.91])
  for(const t of [-1.33,0,1.33]){
   face('joinery',frame,[t-.024,2.65,-.91],[t-.024,2.44,.93],[t+.024,2.44,.93],[t+.024,2.65,-.91])
  }
 })
 district(942,836,24,m=>{
  for(const [x,z,h,i] of [[936.85,833.32,8.4,1],[947.3,839.27,8.8,4],[952.4,837.15,7.23,2],[944.5,818.55,9.2,3]])
   if(!blocked(x,z))broadleaf(m,x,z,h,i)
 })
