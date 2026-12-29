for(const panel of spec.gardens){
 const t=bucket(panel[0],panel[1])
 ;(t.panels??=[]).push(panel)
 t.props.push(panel.slice(0,6))
}
function verges(m,tile,near){
 for(const [x,z,u,v,w,d,kind,gate] of tile.panels||[]){
  const yaw=Math.atan2(v,u),W=2*w-.232
  const ground=t=>earth(x+t*u,z+t*v,1009)
  const h=[1.31,1.42,1.25,1.86,1.01,.76,1.55,1.71,1.68,1.49][kind]
  const color=[0x865c40,0x44664e,0x484f51,0xb0aaa2,0x8b877d,0xbcaa93,0x4c7036,0x505150,0x75503d,0x704f3c][kind]
  const foundation=[.21,.05,.22,.02,.02,.02,0,.24,.21,.51][kind]
  const A=ground(-W/2),B=ground(W/2),base=(A+B)*.5,slope=(B-A)/W
  const part=(t,y,l,H,D,c,k=0)=>m.module(x+t*u,base+t*slope+y,z+t*v,l,H,D,c,yaw,slope,k)
  // Toe extends below the lowest of the intermediate ground samples.
  const tuck=.09+Math.max(0,...[-.35,0,.35].map(t=>base+t*slope-ground(t)))
  part(0,(foundation-tuck)/2,W+.008,foundation+tuck,kind===6?.47:.21,kind===6?color:0x968e83)
  const H=h-foundation
  if(kind!==6)for(const sign of [-1,1]){
   const t=sign*W/2,strong=gate===sign||kind===9
   const D=strong?.2:kind===1?.054:.11
   part(t,h/2,D,h+.19,D,strong?0xb7afa4:kind===1?color:0x56595a)
   if(near&&strong)part(t,h+.106,D+.052,.067,D+.058,0x747573)
   if(near&&gate===sign)part(t,h*.64,.232,.25,.277,0x384950)
  }
  if(!near||[4,5,6].includes(kind)){
   part(0,foundation+H/2,W,H,kind===6?.56:kind===4?.4:kind===5?.26:.067,color,kind===6?6:kind===4?29:kind===1?7:24)
   if(kind===4&&near)for(let i=1;i<=5;i++)part(0,i*h/6,W,.014,.418,0x535656)
   if(kind===5)part(0,h,W,.065,.33,0x837d73)
   if(kind===6&&near)for(let j=-1;j<=1;j++)part(j*W/3,h,.77,.24+.092*Math.cos(x+j),.44,0x5c773b,6)
  }else if(kind===7||kind===3){
   const n=kind===7?11:4
   for(let j=0;j<n;j++)part(0,foundation+H*(j+.5)/n,W-.033,H/n-(kind===7?.022:.005),.12,color)
  }else if(kind===1){
   part(0,foundation+H/2,W,H,.018,color,30)
   for(let t of [.22,h-.033])part(0,t,W,.029,.041,0x46584b)
  }else{
   const n=kind===2?14:12
   for(let j=0;j<n;j++)part(W*((j+.5)/n-.5),foundation+H/2,kind===2?.031:W/n*.78,H,.071,color)
   for(let t of [.17,.88])part(0,foundation+H*t,W,.052,.054,0x474949)
  }
 }
}
