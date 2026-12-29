// Four measured footprints. The roof sections and heights are interpretations
// of the ortho, in metres relative to the baked eaves. No image textures.
function capRoof(m,id,eave,clay,sections){
 const p=geoData.homes.find(h=>h[1]==id)[0]
 roof(m,p,eave-.013,clay)
 const at=([x,z,h=0])=>[x,eave+h,z]
 const rail=(a,b,w,h,c)=>m.beam([...a.slice(0,2),eave+(a[2]||0)],[...b.slice(0,2),eave+(b[2]||0)],w,h,c)
 for(let j=1;j<p.length;j++)rail(p[j-1],p[j],.235,.189,0x645b55)
 for(const [a,b,c,d,l,r,color=clay] of sections){
  m.quad(at(a),at(b),at(r),at(l),color)
  m.quad(at(d),at(l),at(r),at(c),color)
  m.tri(at(a),at(l),at(d),color)
  m.tri(at(c),at(r),at(b),color)
  rail(l,r,.21,.157,color)
  // Recessed rooflights in the street-facing pitch. The visible roof quad
  // is triangulated on d-r, so project each corner to its own exact facet.
  if((id===14545101&&color===clay)||id===26715023){
   const pitch=(s,t,h)=>{
    const A=at(d),B=at(c),C=at(r),D=at(l)
    return A.map((a,j)=>a+(s>=t?(B[j]-a)*s+(C[j]-B[j])*t:(D[j]-a)*t+(C[j]-D[j])*s)+(j===1?h:0))
   }
   for(const f of [.41,.69]){
    const pane=(w,h,offset,col,k)=>m.quad(pitch(f-w,.36-h,offset),pitch(f+w,.36-h,offset),pitch(f+w,.36+h,offset),pitch(f-w,.36+h,offset),col,k)
    pane(.038,.081,.063,0xa29589,0)
    pane(.032,.068,.084,0x354956,2)
    pane(.002,.07,.092,0xab9d91,0)
   }
  }
  for(const [p,q] of [[a,l],[d,l],[b,r],[c,r]]){
   const dx=q[0]-p[0],dz=q[1]-p[1],L=Math.hypot(dx,dz)
   const edge=(t,f)=>[p[0]+t*dx-f*dz/L,eave+t*q[2]+.045,p[1]+t*dz+f*dx/L]
   m.quad(edge(0,-.074),edge(1,-.074),edge(1,.074),edge(0,.074),color)
  }
 }
}
function vent(m,x,z,y,yaw){
 m.box(x,y-.51,z,.62,1.66,.47,0x856254,yaw,28)
 m.box(x,y+.34,z,.77,.13,.61,0xbcb1a3,yaw)
 m.box(x,y+.47,z,.26,.23,.26,0x464543)
}
district(728,978,37,m=>{
 capRoof(m,14545101,5.26,0x754942,[
  [[726.89,978.62],[744.85,963.99],[754.19,976.48],[737.46,990.03],[736.31,979.02,3.54],[748.17,969.5,3.54]],
  [[726.89,978.62],[735.68,971.32],[745.08,983.67],[737.46,990.03],[732.41,978.94,3.02],[738.72,986.71,3.02],0x83534a],
  [[700.91,965.85],[707.69,960.92],[728.78,991.11],[722.98,997.62],[706.22,966.47,1.32],[724.79,992.74,1.32],0xc3bdb3],
  [[719.34,977.12],[723.13,973.98],[737.46,990.03],[722.98,997.62],[723.05,978.75,1.72],[729.24,990.26,1.72],0xb7b2ae]
 ])
 vent(m,741.24,977.3,8.35,-.67)
 vent(m,714.21,979.26,7.23,.944)
 const {box,base,at}=frontage(m,748,981.5,-.677)
 const y=base(0,1.05)
 box(0,.9,y+3.03,14.73, .13,1.48,0x485b4e)
 for(let j=-4;j<=4;j++){
  const d=j*1.53
  box(d,1.53,y+2.865,1.51,.21,.116,j%2?0x356749:0x45785b)
  box(d,.91,y+2.69,.062,.27,1.27,0x455b52)
  box(d,.85,y+.21,1.51,.145,.16,0x817870)
 }
 for(const d of [-7,6.98])box(d,.84,y+1.39,.24,2.88,.27,0x3c5351)
 for(const d of [-6.1,-3.05,3.05,6.1])box(d,1.38,y+2.736,.65,.056,.11,0xf3ebcd)
 ribbon(m,at(-7.3,2.51),at(7.5,2.51),.21,0xc0bdb3,27)
})
district(948,982,46,m=>{
 capRoof(m,27498506,-1.12,0x625754,[
  [[930.49,956.28],[940.77,948.83],[947.26,957.61],[936.98,965.15],[936.47,958.69,2.84],[943.41,953.55,2.84]],
  [[938.95,946.18],[945.84,940.48],[954.76,952.63],[947.51,957.94],[943.94,945.69,2.63],[949.51,953.31,2.63]]
 ])
 capRoof(m,26715023,-.01,0x78554b,[
  [[942.82,973.37],[955.23,965.26],[961.6,973.21],[950.74,979.99],[948.42,974.1,2.65],[956.24,969.02,2.65]],
  [[955.23,965.26],[970.56,976.79],[963.38,986.38],[951.33,977.33],[955.46,972.44,2.94],[964.47,979.21,2.94]]
 ])
 capRoof(m,26715031,1.63,0xac573e,[
  [[926.4,977.61],[961.7,1004.04],[959.36,1017.48],[920.43,988.08],[926.58,984.91,3.17],[961.42,1011.01,3.17]],
  [[961.7,1004.04],[975,993.61],[982.56,1002.96],[965.29,1016.5],[961.42,1011.01,3.17],[975.92,999.7,3.17]]
 ])
 // The original transverse gable faces are retained. Individual return
 // pitches die into the new longitudinal plane.
 const {point,box}=frontage(m,926.4,977.61,.643)
 for(const t of [3.77,18.42,25.79,40.31]){
  const a=point(t-3.63,-.18,1.65),b=point(t+3.63,-.18,1.65)
  const c=point(t,-.18,3.34),end=point(t,4.87,3.78)
  m.tri(a,b,c,0xe3c9a6)
  m.tri(a,c,end,0xb55a40)
  m.tri(c,b,end,0xad533a)
  box(t,-.24,2.37,1.24,.58,.084,0xe9dec7)
  for(const o of [-.265,.265])box(t+o,-.3,2.36,.436,.416,.062,0x36464c,2)
 }
 vent(m,950.08,1003.41,4.95,.643)
 vent(m,933.17,991.43,4.98,.643)
 vent(m,959,973.98,3.08,.643)
 vent(m,940.17,954,1.9,-.626)
 // Highlight the three existing arch reveals without closing the walkway.
 const front=frontage(m,936.98,965.15,-2.202)
 for(let j=0;j<3;j++){
  const d=1.832+3.664*j
  for(let k=0;k<12;k++){
   const curve=(i,r)=>front.point(d+Math.cos(i*Math.PI/12)*r,-.15,-9.18+.296*r*Math.sin(i*Math.PI/12))
   m.quad(curve(k,1.56),curve(k,1.73),curve(k+1,1.73),curve(k+1,1.56),0xf3e7d2)
  }
 }
})
district(924,955,29,m=>{
 zebra(m,926.19,953.53,-1.052,5)
 const {at}=frontage(m,926.44,956.88,-1.053)
 for(const i of [-5,-4,-3,-2,-1,0,2,3,4,5]){
  const d=i*2.52
  ribbon(m,at(d,-1.84),at(d+.39,-6.14),.089,0xe6e1d6,0,.033)
 }
 for(const i of [-4,0,4]){
  const [a,b]=at(i*2.52,-6.32)
  if(roadType(a,b)<0)lamp(m,a,b,.53)
 }
})
// Infill volumes with explicit ground contact. No occupation or interiors inferred.
for(const [id,p,h,tile] of spec.annex){
 const [a,b,c,d]=bounds(p)
 district((a+c)/2,(b+d)/2,16,m=>{
  const z=p.slice(1).map(([x,s])=>height(x,s)),base=z.reduce((s,n)=>s+n,0)/z.length
  const west=id==-367956645,wall=west?0xd4cbb4:0xbeb49e
  const top=base+h,foot=Math.min(...z)-.48
  for(let i=1;i<p.length;i++){
   const [x,y]=p[i-1],[u,v]=p[i],L=Math.hypot(u-x,v-y)
   const {box}=frontage(m,x,y,Math.atan2(v-y,u-x))
   box(L*.5,0,(top+foot)*.5,L,top-foot,.19,wall)
   box(L*.5,0,base+.14,L,.69,.25,0x928477)
   box(L*.5,0,top-.12,L+.15,.245,.37,0x675f56)
   box(L*.5,0,top-.348,L+.15,.1,.28,0xefe9d9)
   if(L<3.6)continue
   const n=west?Math.floor(L/2.42):Math.floor(L/3.62)
   for(let j=0;j<n;j++){
    const t=(j+.5)*L/n
    if(j===(n>>1)&&(west?i===3:i===2)){
     box(t,0,base+1.23,1.98,2.77,.25,0xeadcc3)
     box(t,0,base+1.22,1.67,2.58,.29,0x56493f,24)
     box(t,0,base+1.95,1.43,.68,.32,0x394751,2)
     box(t,0,base+1.24,.058,2.48,.35,0x827466)
     box(t,0,base+2.67,2.31,.174,1.44,0x574e46)
    }else{
     const y=base+(west?2.16:1.75),H=west?1.83:1.13
     box(t,0,y,1.36,H+.23,.25,0xf0e8d4)
     box(t,0,y,1.16,H,.29,0x394e58,2)
     box(t,0,y,.054,H,.339,0xd3caba)
     box(t,0,y+.19,1.18,.064,.339,0xd3caba)
     box(t,0,y-H*.5-.09,1.43,.101,.39,0x847970)
    }
   }
   if(west){
    box(.32,0,base+h*.5,.11,h,.39,0x646363)
    box(L*.5,0,top-.82,L,.114,.26,0xeee2cb)
   }
  }
  if(west){
   const f=frontage(m,857.17,889.88,.0173)
   const at=(a,b,y)=>f.point(a,b,top+y)
   for(const s of [-1,1]){
    m.quad(at(-8.99,s*5.42,0),at(8.99,s*5.42,0),at(8.99,0,1.69),at(-8.99,0,1.69),s<0?0x505054:0x968985)
    m.tri(at(s*8.68,5.08,0),at(s*8.68,-5.08,0),at(s*8.68,0,1.69),wall)
   }
   f.box(0,0,top+1.69,18.05,.14,.21,0x615855)
   for(let j=-11;j<=11;j++){
    const x=j*.769
    for(const s of [-1,1])m.quad(at(x,0,1.715),at(x+.034,0,1.715),at(x+.034,s*5.42,.022),at(x,s*5.42,.022),0x726e69)
   }
  }else pitchedRoof(m,p,top,tile,wall)
 })
}
district(867,896,31,(m,post,bench)=>{
 for(const [x,z] of [[850.1,897.66],[867.82,897.9]]){
  lamp(m,x,z,1.67)
  fixedWalls.push([x,z,1,0,.18,.18])
 }
 ribbon(m,[848.56,897.74],[873.91,898.18],.29,0xd3c3a9,27,.03)
 ribbon(m,[848.56,896.98],[873.9,897.42],.24,0xb7a06e,23,.031)
 bench(862.27,895.72,.017)
 fixedWalls.push([862.27,895.72,1,.017,.98,.34])
 for(let i=0;i<4;i++){
  const x=868.2+i*.8
  post(x,896.3,.77,.069,0x515c60)
  post(x,895.55,.77,.069,0x515c60)
  m.box(x,height(x,896.3)+.77,895.925,.069,.074,.81,0x535e5e)
  fixedWalls.push([x,895.925,1,0,.085,.45])
 }
})
district(917,866,68,m=>{
 const {box}=frontage(m,928,867.956,.01594)
 for(const d of [-13.2,-4.37,0,10.84]){
  for(let j=-5;j<4;j++){
   const t=j*14
   box(t,d,-15.253-t*.00026,14.01,.137,3.8,0x797064,26)
   for(const side of [-1,1])box(t,d+1.94*side,-15.181-t*.00026,14,.118,.24,0x968f80,27)
  }
 }
})
district(892,1021,27,(m,post,bench)=>{
 const ring=[[882.4,1024.6],[887.1,1018.6],[892.9,1011.82],[894.87,1011.45],[895.88,1013.64],
  [897.52,1024.51],[898.51,1032.14],[896.66,1035.73],[893.65,1035.44],[884.05,1028.12],[882.4,1024.6]]
 roof({tri:(a,b,c)=>drape(m,[a,b,c],(x,z)=>height(x,z)-earth(x,z)+.047,0x778853,1)},ring,0,0)
 for(let i=1;i<ring.length;i++)ribbon(m,ring[i-1],ring[i],.32,0xc0ad8e,27,.074)
 ribbon(m,[894.16,1012.7],[892.63,1024.53],1.61,0xb7ab91,23,.069)
 ribbon(m,[892.63,1024.53],[895.76,1034.73],1.44,0xb7ab91,23,.069)
 for(const [x,z,h,k] of [[893.62,1028.64,10.71,7],[887.41,1024.22,6.65,3],[895.81,1022.93,5.97,12],[891.36,1030.45,4.24,6]]){
  broadleaf(m,x,z,h,k)
  fixedWalls.push([x,z,1,0,.19,.19])
 }
 for(let i=0;i<26;i++){
  const x=890+4.4*Math.cos(i*2.4),z=1025+3.1*Math.sin(i*.94)+i*.19
  if(Math.abs(x-893)<1.17||!contains(ring,x,z))continue
  shrub(m,x,z,1.09+.44*Math.cos(i*.72),i)
 }
 bench(891.36,1021.31,-1.42)
 fixedWalls.push([891.36,1021.31,.15,-.989,1.02,.37])
 lamp(m,894.94,1019.21,-.5)
 fixedWalls.push([894.94,1019.21,1,0,.18,.18])
})
function shrub(m,x,z,r,k){
 const y=height(x,z)
 for(let i=0;i<8;i++){
  const p=(j,f)=>[x+r*Math.cos(.7854*j+f*.23)*(1-.24*f),y+r*(f*.69+.056*Math.sin(2.3562*j+k)),z+.78*r*Math.sin(.7854*j+f*.23)]
  const color=[0x476237,0x496832,0x637738,0x556f3c][k%4]
  m.quad(p(i,0),p(i,1),p(i+1,1),p(i+1,0),color,6)
  m.tri(p(i,1),[x+.19*r,y+1.03*r,z],p(i+1,1),color,6)
 }
}
district(1361,829,49,m=>{
 const ring=geoData.ponds.find(r=>contains(r,1361,829))
 for(let i=0;i<ring.length-1;i++){
  const [a,b]=ring[i],[c,d]=ring[i+1],L=Math.hypot(c-a,d-b)
  for(let j=0;j<L;j+=1.67){
   const f=j/L,seed=i*31+Math.floor(j*7),dist=2.1+Math.cos(seed*.44)*1.17
   const x=a+(c-a)*f,z=b+(d-b)*f
   if(z<818||seed%5===1)continue
   const sign=contains(ring,x+(d-b)/L,z-(c-a)/L)?-1:1
   const u=x+sign*(d-b)*dist/L,v=z-sign*(c-a)*dist/L
   if(passable(u,v)&&!overlapsPaving(u,v,1,0,.79,.79))shrub(m,u,v,.53+.11*(seed%9),seed)
  }
 }
})
