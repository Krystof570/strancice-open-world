// V0.8.1 details in project coordinates.
// Ribbons use a common surface sampler, with separate materials for setts,
// tactile strips and paths. No decal modifies the player's height.
function ribbon(m,a,b,w,col,k=0,raise=.019){
 const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz)
 const pt=(f,d)=>[a[0]+dx*f-dz*d/L,0,a[1]+dz*f+dx*d/L]
 const n=Math.ceil(L/2.5),level=(x,z)=>height(x,z)-earth(x,z)+raise
 for(let j=0;j<n;j++)drape(m,[pt(j/n,-w/2),pt(j/n,w/2),pt((j+1)/n,w/2),pt((j+1)/n,-w/2)],level,col,k)
}
function zebra(m,x,z,yaw,count=7){
 const {at}=frontage(m,x,z,yaw)
 for(let i=0;i<count;i++){
  const t=(i-(count-1)/2)*.815
  ribbon(m,at(-1.43,t),at(1.43,t),.424,0xeae8dc,0,.026)
 }
}
function railings(m,a,b,h,col,thick=false){
 const dx=b[0]-a[0],dz=b[1]-a[1],n=Math.ceil(Math.hypot(dx,dz)/2.21)
 const L=Math.hypot(dx,dz)/n
 const {box,base,wall}=frontage(m,...a,Math.atan2(dz,dx))
 for(let i=0;i<n;i++){
  const t=L*(i+.5),y=base(t,0)
  box(t-L/2,0,y+h/2,.095,h+.13,.1,col)
  if(thick){
   box(t,0,y+.34,L,.91,.27,0x985e49,28)
   box(t,0,y+.78,L,.1,.32,0xad9890)
   box(t,0,y+h/2+.34,L-.05,h-.82,.13,col,24)
  }else{
   for(let j=1;j<=6;j++)box(t+(j/7-.5)*L,0,y+h*.54,.027,h*.8,.028,col)
   box(t,0,y+.19,L,.061,.055,col)
  }
  box(t,0,y+h,L+.03,.086,.084,col)
  wall(t,0,L,.09)
 }
}
function lamp(m,x,z,yaw){
 const {box,base}=frontage(m,x,z,yaw),y=base(0,0)
 box(0,0,y+2.89,.11,5.78,.11,0x555d5c)
 box(0,0,y+.42,.23,.87,.23,0x90938a)
 box(.47,0,y+5.68,1.04,.082,.084,0x535e61)
 box(1.09,0,y+5.65,.67,.154,.29,0x434a4e)
 box(1.09,0,y+5.56,.54,.04,.22,0xffefbf)
}
district(1252,829,28,(m,post,bench)=>{
 // Two paths between 8. května and Hrdinů, from the orthophoto.
 for(const [a,b] of [[[1246,814],[1259,849]],[[1235,846],[1269,813]]]){
  ribbon(m,a,b,1.62,0xaba395,23)
 }
 const x=1257.6,z=830.6,y=height(x,z)
 m.box(x,y+.13,z,2.38,.29,2.38,0x918479,.32,23)
 m.box(x,y+.36,z,1.14,.28,1.14,0x756c61,.32)
 const steel=0x343b3e
 const ring=(f,g,w)=>{
  for(let i=0;i<24;i++)m.quad(f(i),g(i),g(i+1),f(i+1),w)
 }
 for(const a of [.62,2.19]){
  const loop=r=>i=>[x+Math.cos(a)*r*Math.sin(i*Math.PI/12),y+1.09+r*Math.cos(i*Math.PI/12),z+Math.sin(a)*r*Math.sin(i*Math.PI/12)]
  ring(loop(.65),loop(.5),steel)
 }
 for(const s of [-1,1]){
  const wing=r=>i=>{const t=i/24;return [x+s*Math.sin(1.46*t)*r,y+1.67+1.41*(1-Math.cos(t*1.46)),z+.46*t+.21*r]}
  ring(wing(1.39),wing(1.17),steel)
 }
 post(x,z,3.54,.064,steel)
 for(const [a,b,t] of [[1259,827,.82],[1256,835,2.4],[1248,830,1.21],[1265,819,-.7],[1243,833,.32]]){
  for(let j=0;j<4;j++){
   const u=a+Math.cos(t)*j*.81,v=b+Math.sin(t)*j*.81
   if(Math.min(Math.abs((u-1246)*.94-(v-814)*.348),Math.abs((u-1235)*.696+(v-846)*.718))<1.38)continue
   m.box(u,height(u,v)+.3,v,1.03,.86+.13*Math.cos(j),.92,j%2?0x556533:0x61723b,t,6)
  }
 }
 for(const q of [[1260.5,827.2,-.77],[1249.2,836.5,-.77]])bench(...q)
 for(const [a,b,h] of [[1241,829,7],[1247,845,6],[1269,838,5],[1253,818,7]])broadleaf(m,a,b,h,3)
 for(let j=0;j<4;j++)m.box(1261+j*.74,height(1261+j*.74,833)+.35,833,.81,.82,.82,0x637439,.13,6)
})
district(1180,965,42,(m,post,bench)=>{
 zebra(m,1178.28,950.48,.46)
 const {at}=frontage(m,1178.28,950.48,.46)
 for(const t of [-1,1]){
  const [a,b]=at(t*2.52,t*4.68)
  post(a,b,2.23,.068,0x606866)
  const {box,point:p}=frontage(m,a,b,1.571+.46)
  const h=height(a,b)+2.23
  box(0,0,h,.68,.68,.054,0x2053a3)
  for(const s of [-1,1]){
   m.tri(p(0,.031*s,h+.279),p(-.274,.031*s,h-.22),p(.274,.031*s,h-.22),0xf4f5ef)
   box(0,.037*s,h+.085,.058,.06,.008,0x242631)
   box(.01,.037*s,h-.004,.048,.118,.008,0x242631)
   for(const k of [-1,1]){
    box(.053*k,.04*s,h-.098,.041,.087,.009,0x242631)
    box(.066*k,.04*s,h+.006,.081,.027,.009,0x242631)
   }
   for(let j=-2;j<=2;j++)box(j*.071,.04*s,h-.18,.039,.037,.01,0x202530)
  }
  ribbon(m,at(-1.5,t*3.59),at(1.5,t*3.59),.74,0xb26450,23,.031)
 }
 railings(m,[1156,952],[1183,967],1.16,0x495959)
 for(const [a,b] of [[1164,954],[1175,960],[1148,948]])broadleaf(m,a,b,6.6,4)
 bench(1153,948.25,.455)
 ribbon(m,[1145.7,943.56],[1186.2,964.02],1.53,0xb7aba0,23,.026)
 for(const [a,b] of [[1160,956],[1180,966],[1153,954]])broadleaf(m,a,b,8.5,2)
 const {box,base}=frontage(m,1163,966,.48)
 const y=base(0,0)
 for(const t of [-1,1]){
  box(t*1.81,0,y+1.12,.1,2.39,.1,0x778484)
  for(const u of [-.32,.32])box(t*.78+u,0,y+1.28,.031,1.82,.031,0x555957)
  box(t*.78,0,y+.38,.73,.081,.33,0x9f4433)
 }
 box(0,0,y+2.25,3.77,.12,.12,0x7d8b8b)
 // The garden is visible from the street. Its institutional use is unconfirmed.
 for(const [a,b,c] of [[1167,972,0xb34330],[1170,975,0xd4a938],[1160,970,0x558048]]){
  m.box(a,height(a,b)+.36,b,1.15,.095,.35,c,.37)
  post(a,b,.36,.19,0x7e7772)
 }
})
district(1055,853,78,m=>{
 // Project the noise barrier onto the rail side only and leave the station approach open.
 for(let j=0;j<30;j++){
  const x=1005.5+3*j,z=855.7+.023*(x-1005.5),y=height(x,z)
  if(j===5||j===6)continue
  m.box(x,y+1.68,z,3.03,3.64,.18,0x81a692,.023,29)
  m.box(x-1.49,y+1.75,z,.13,3.61,.25,0x585f60)
  m.box(x,y+.36,z,3.03,.82,.29,0x90887a,.023)
  fixedWalls.push([x,z,.9997,.023,1.51,.3])
 }
 railings(m,[1014,847.37],[1036,847.66],1.05,0x455356)
 railings(m,[1042,847.83],[1051,848.04],1.05,0x455356)
})
district(875,774,49,m=>{
 // North-facing industrial wall. The long roof and lantern already exist.
 const {box,base}=frontage(m,872.56,772.77,-3.13)
 const y=base(0,0)
 for(let i=-6;i<=6;i++){
  const t=i*3
  box(t,.16,y+1.69,2.94,3.58,.23,0xbab9af,29)
  box(t-1.45,.32,y+1.76,.11,3.7,.16,0x686b67)
  if(i===-3||i===-2){
   box(t,.34,y+1.44,2.92,2.98,.16,0x345778,24)
   box(t,.46,y+1.39,.085,2.74,.07,0x1d3d53)
  }else{
   box(t,.34,y+2.57,2.06,.76,.14,0x465964,2)
   for(let j=-1;j<=1;j++)box(t+j*.51,.42,y+2.57,.034,.77,.033,0x848682)
  }
 }
 box(0,.37,y+3.46,39.58,.2,.26,0x776b61)
})
district(941,761,53,(m,post,bench)=>{
 // Park branches follow the visible paths. Avoid a new route across the tracks.
 for(const [a,b,w] of [[[910,771],[937,754],1.12],[[937,754],[949,740],1.13],[[937,754],[965,772],1.2],[[965,772],[980,781],1.22],[[946,730],[953,718],1.13]]){
  ribbon(m,a,b,w,0x7b6e5e,26,.046)
 }
 for(const [a,b,h] of [[922,770,8],[925,757,9],[933,749,7],[946,750,7],[942,740,8],[958,742,8],[959,765,6],[949,763,7],[929,772,7],[943,770,8],[957,779,6]]){
  if(passable(a,b)&&roadType(a,b)<0)broadleaf(m,a,b,h,Math.floor(a)%5)
 }
 railings(m,[950.78,720.12],[957.08,693.08],1.66,0x56403b,true)
 for(let i=0;i<10;i++){
  const x=950.78+i*.70,z=720.12-i*3
  m.box(x,height(x,z)+.91,z,.37,2.12,.4,0xa54a3d,.22)
 }
 for(const [a,b,h] of [[918,768,11],[924,773,12],[931,756,13],[946,766,10],[938,777,11],[954,734,10],[957,717,10],[960,709,12]])broadleaf(m,a,b,h,4)
 bench(945.5,757.28,.572)
 post(938.8,752.13,.91,.33,0x436955)
 lamp(m,941.6,748.6,2.16)
})
district(830,918,58,m=>{
 // The high wall breaks before the approach to the junction.
 const {base,box,wall}=frontage(m,836,905,2.40)
 for(let j=0;j<14;j++){
  const t=2.2*j,y=base(t,0),h=1.02+Math.sin(j*.21)*.87
  box(t,0,y+h/2-.08,2.22,h+.32,.42,0x877b6b,28)
  box(t,0,y+h+.09,2.24,.104,.52,0xa69e8f)
  wall(t,0,2.21,.38)
 }
 lamp(m,817.8,921.51,1.1)
})
district(765,977,32,m=>{
 zebra(m,761.04,972.87,.97)
 zebra(m,771.55,971.02,-.807,5)
 const {at}=frontage(m,756,965,.944)
 for(let j=0;j<7;j++)ribbon(m,at(-2-j*.86,-2.3),at(-1.46-j*.86,-1.47),.12,0xe1dfd5,0,.038)
 ribbon(m,at(-7.9,-1.37),at(-1.3,-1.37),.12,0xeeeadd,0,.038)
 lamp(m,768.3,975.1,2.53)
})
district(825,998,33,m=>{
 railings(m,[818,990.1],[834,998.51],1.49,0x6a5246,true)
 ribbon(m,[813.4,988.79],[834,999.7],.18,0x847b70,27,.032)
 for(let j=0;j<3;j++){
  const {at}=frontage(m,826+j*3,999+j*1.52,.47)
  ribbon(m,at(-.52,0),at(.91,0),.24,0xaaa090,0,.02)
 }
})
district(896,1014,28,(m,post)=>{
 // The grass island is kept clear of both branches.
 for(const [x,z,r] of [[892.8,1015.8,1.29],[892.9,1018.6,1.42],[891,1018.5,1.09]]){
  m.box(x,height(x,z)+.39,z,1.7*r,.95,r,0x536731,.54,6)
 }
 post(894.58,1014.16,2.27,.063,0x595c5e)
 m.box(894.58,height(894.58,1014.16)+2.14,1014.16,.54,.51,.051,0x295a84,.2)
 ribbon(m,[884.5,1029.9],[900.4,1044.4],.28,0xb1a896,27)
})
district(991,1082,35,(m,post)=>{
 // Longitudinal repairs and a bin, without bumps.
 ribbon(m,[964,1096],[980.65,1087.49],.38,0x494944,22)
 ribbon(m,[986.4,1083.17],[1008.91,1072.29],.65,0x474846,22)
 post(1005.72,1078.68,.94,.39,0x316241)
 const y=height(1005.72,1078.68)
 m.box(1005.72,y+.91,1078.68,.44,.12,.43,0x184232)
 m.box(1005.72,y+.72,1078.47,.31,.095,.024,0x202c2b)
})
district(708,1099,40,m=>{
 zebra(m,713.27,1095.87,.68,5)
 zebra(m,685.76,1109.23,-.529)
 lamp(m,708.7,1086.4,1.3)
})
district(903,910,37,(m,post)=>{
 zebra(m,894.43,903.32,.08,5)
 for(let i=0;i<9;i++){
  const x=873.8+i*2.43
  ribbon(m,[x,898.92],[x-.55,900.85],.097,0xdddbd0,0,.031)
 }
 for(const x of [875.0,881.56,888.38]){
  post(x,898.21,.62,.12,0x384343)
  m.box(x,height(x,898.21)+.53,898.21,.126,.06,.126,0xf2eee6)
 }
})
district(927,963,33,m=>{
 zebra(m,917.91,942.27,-.88)
 zebra(m,893.36,988.04,-1.318)
 // Thin pale outer stones and metal insets follow the approach to the square.
 ribbon(m,[924.6,974.1],[929.65,967],.13,0xb7a998,27,.028)
 for(const [a,b] of [[929.4,967.3],[925.3,973.16]]){
  const y=height(a,b)
  m.box(a,y+.036,b,.51,.04,.27,0x847a70,.63)
  for(let j=-3;j<=3;j++)m.box(a+j*.046,y+.065,b+j*.034,.026,.014,.21,0x404846,.63)
 }
})
