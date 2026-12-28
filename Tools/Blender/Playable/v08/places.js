const extraStops=[
 ['Ke Školce • mateřská škola',1396,1017,1413,1021,.085],
 ['Průmyslová • chodník',601,573,626,598,-.11],
 ['Úzká • u Topolové',674,477,668,458,-.06],
 ['Partyzánská',979,1088,959,1099,-.08],
 ['Revoluční • východ',1357,1052,1380,1063,-.06],
 ['8. května',1247,811,1318,806,-.06],
 ['Hrdinů • přejezd',1270,863,1273,889,-.05],
 ['Dolejšák • okolí',1355,805,1362,828,-.29,null,9],
 ['Na Vráž',1130,1321,1178,1390,-.05],
 ['K Pískovně',1052,1597,1010,1570,.01],
 ['Spojovací',955,580,912,580,-.05],
 ['U Parku',960,627,948,695,-.04],
 ['Rudé armády • nároží',754,989,743,982,.04],
 ['Průmyslová • areál',851,744,878,810,.018],
 ['Stanice • autobusy',948,837,931,847,.03],
 ['Strančice • sever',1200,565,1170,645,-.92,null,38]
]
for(const row of extraStops){
 const [,a,b]=row
 let best=Infinity
 for(const [p,q,name] of geoData.lines){
  if(!row[0].startsWith(name)||!name)continue
  const dx=q[0]-p[0],dz=q[1]-p[1]
  const t=clamp(((a-p[0])*dx+(b-p[1])*dz)/(dx*dx+dz*dz),0,1)
  const X=p[0]+t*dx,Z=p[1]+t*dz,d=Math.hypot(a-X,b-Z)
  if(d<best&&d<6&&clear(X,Z)){row[1]=X;row[2]=Z;best=d}
 }
 if(!clear(row[1],row[2])){
  let ok=false
  for(let n=1;n<22&&!ok;n++)for(let j=0;j<20;j++){
   const X=a+.4*n*Math.cos(j*.31416),Z=b+.4*n*Math.sin(j*.31416)
   if(clear(X,Z)){row[1]=X;row[2]=Z;ok=true;break}
  }
 }
 places.push(row)
}
let radarTile=-1,nearbyWays=[]
function localWays(x,s){
 const current=tileId(x,s)
 if(current!==radarTile){
  radarTile=current;nearbyWays=[]
  for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++){
   for(const l of buckets.get(current+i+j*128)?.lines||[])
    if(l[3]!=='rail'&&l[3]!=='paths')nearbyWays.push(l.slice(0,2))
  }
 }
 return nearbyWays
}
