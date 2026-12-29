// Coordinates [x,z,rail head,heading,separation from the adjacent alignment].
for(const [id,path] of spec.railways.entries()){
 let s0=0
 for(let j=1;j<path.length;j++){
  const p=path[j-1],q=path[j],L=Math.hypot(q[0]-p[0],q[1]-p[1])
  const t=bucket((p[0]+q[0])/2,(p[1]+q[1])/2)
  ;(t.rails??=[]).push([p,q,id,s0,L])
  s0+=L
 }
}
function railAt(x,z){
 let d=10,y=0
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
  for(const [a,b,id,s,L] of buckets.get(tileId(x,z)+128*i+j)?.rails||[]){
   const u=b[0]-a[0],v=b[1]-a[1]
   const f=clamp(((x-a[0])*u+(z-a[1])*v)/(L*L),0,1)
   const gap=Math.hypot(x-a[0]-u*f,z-a[1]-v*f)
   if(gap<d){d=gap;y=a[2]+(b[2]-a[2])*f}
  }
 }
 return [d,y]
}
function drawWays(m,tile,near){
 for(const [p,q,id,S,L] of tile.rails||[]){
  const cx=(p[0]+q[0])*.5,cz=(p[1]+q[1])*.5
  const cross=Math.abs(cx-1272)<6,bridge=Math.abs(cx-1966)<11
  const sep=(p[4]+q[4])/2
  const pt=([x,z,y,a],r,h)=>[x-r*Math.sin(a),y+h,z+r*Math.cos(a)]
  const band=(l,h,r,k,col,mat=0)=>m.quad(pt(p,l,h),pt(q,l,h),pt(q,r,k),pt(p,r,k),col,mat)
  const bar=(r,y,w,h,col,side=col)=>{
   const a=r-w/2,b=r+w/2
   band(a,y,b,y,col)
   band(a,y,a,y-h,side);band(b,y,b,y-h,side)
   if(y>0)band(a,y-h,b,y-h,side)
  }
  // 70 mm rail heads on 1505 mm centres. Slight variation prevents z-fighting on turnouts.
  const bed=-.253-id*.001
  band(-1.54,bed,1.54,bed,0x848382,29)
  for(const sign of [-1,1]){
   band(1.54*sign,bed,2.25*sign,-.491,0x737372,29)
   if(!bridge&&!cross){
    const edge=(p,r)=>{const a=pt(p,r,0);a[1]=Math.min(earth(a[0],a[2],1009)-.035,a[1]-.56);return a}
    m.quad(pt(p,2.25*sign,-.49),pt(q,2.25*sign,-.49),edge(q,3.54*sign),edge(p,3.54*sign),0x766f61,26)
    if(near&&sep>3.7)band(sign*2.35,-.472,sign*2.65,-.467,0x504f49,26)
   }
   const r=.7525*sign
   bar(r,0,.07,near?.049:.161,0xc0c0ba,0x59463c)
   if(near){
    bar(r,-.049,.021,.094,0x7d5140,0x684638)
    bar(r,-.143,.144,.021,0x675349)
    if(cross)bar(r-sign*.095,-.011,.052,.11,0x47474a)
    if(sep>1.17&&sep<2.1)bar(r-sign*.139,-.012,.059,.139,0x68544d)
   }
   if(bridge){
    bar(sign*2.49,-.31,.28,.84,0xc8c6b7,0x797977)
    bar(sign*2.49,.77,.07,.07,0x506062)
   }
  }
  if(bridge)bar(0,-.478,4.78,.65,0x848480)
  if(near)for(let s=Math.ceil(S/.60)*.60;s<S+L-1e-6;s+=.60){
   const f=(s-S)/L
   const [x,z,y,a,d]=p.map((v,i)=>v+(q[i]-v)*f)
   if(d<2.7&&id>1)continue
   const yaw=a+Math.PI/2
   m.module(x,y-.22,z,2.62,.112,.257,id===9?0x695447:0xa9a292,yaw)
   for(const side of [-1,1])if(!cross){
    const [u,h,v]=pt([x,z,y,a],side*.7525,-.156)
    m.module(u,h,v,.342,.041,.19,0x403b36,yaw)
   }
   if(bridge)for(const side of [-1,1])m.module(x-side*Math.sin(a)*2.49,y+.2,z+side*Math.cos(a)*2.49,.074,1.14,.074,0x506062,a)
  }
  if(id>7)continue
  bar(0,5.817,.027,.02,0x373a38)
  if(near&&Math.abs(cx-173)>8){
   const sag=s=>6.13+.48*Math.pow((s%46)/23-1,2)
   m.quad(pt(p,-.012,sag(S)),pt(q,-.012,sag(S+L)),pt(q,.012,sag(S+L)+.021),pt(p,.012,sag(S)+.021),0x474848)
   if(Math.floor(S/9.2)!==Math.floor((S+L)/9.2))
    m.module(cx,(p[2]+q[2])/2+(5.817+sag(S))/2,cz,.021,sag(S)-5.817,.021,0x454947,0)
  }
  if(id===0&&Math.floor(S/46)!==Math.floor((S+L)/46)&&!bridge&&!cross&&Math.abs(cx-173)>11&&Math.abs(cx-916)>10){
   const offsets=[0]
   for(const path of spec.railways.slice(1,8)){
    const j=path.findIndex(r=>r[0]>=cx)
    if(j>0){
     const u=path[j-1],v=path[j]
     offsets.push(u[1]+(v[1]-u[1])*(cx-u[0])/(v[0]-u[0])-cz)
    }
   }
   let l=Math.min(...offsets)-3.75,r=Math.max(...offsets)+3.75
   const y=(p[2]+q[2])/2
   for(const t of [l,r]){
    const bottom=Math.min(earth(cx,cz+t,1009)-.45,y-.55)
    m.box(cx,(bottom+y+6.97)/2,cz+t,.21,y+6.97-bottom,.21,0x586165)
    m.box(cx,y-.28,cz+t,.48,.69,.52,0xa7a19a)
   }
   for(const h of [6.64,6.96])m.box(cx,y+h,cz+(l+r)/2,.22,.11,r-l+.28,0x42494b)
   for(let z=l;z<r;z+=.91)m.box(cx,y+6.8,cz+z,.105,.32,.067,0x616362)
   for(const t of offsets)m.box(cx,y+6.22,cz+t,.064,.814,.05,0x393d3f)
  }
 }
}
