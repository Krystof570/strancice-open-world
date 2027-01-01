// The survey records use metres in the same frame as the regional tiles.
 const surveyedRoofs=spec.environment092.buildings
 function surveyedWalls(m,building,bottom,facade){
  for(const [a,b] of building.wall){
   const low=p=>[p[0],bottom,p[2]]
   const edge=p=>[p[0],Math.min(p[1]-.02,building.origin+.34),p[2]]
   m.quad(low(a),edge(a),edge(b),low(b),0x9a9287,46)
   m.quad(edge(a),a,b,edge(b),facade,42)
  }
  const cover=building.cover
  const material=building.shape==='flat'||building.shape==='shed'?44:
      ((cover>>16)>1.24*(cover&255)?43:44)
  for(const [a,b,c] of building.roof)m.tri(a,b,c,cover,material)
  for(const tile of building.panels||[])m.quad(...tile,0x334557,2)
  for(const [x,y,z] of building.chimneys||[]){
   m.box(x,y+.22,z,.46,.74,.43,0x877871,45)
   m.box(x,y+.619,z,.55,.09,.52,0xa9a098,46)
  }
  for(const corners of building.skylights||[]){
   m.quad(...corners,0x524e47,47)
   const mid=corners.reduce(([x,y,z],[a,b,c])=>[x+a/4,y+b/4,z+c/4],[0,0,0])
   const glass=corners.map(p=>p.map((w,i)=>w*.82+mid[i]*.18+(i===1?.018:0)))
   m.quad(...glass,0x405765,2)
  }
 }
 function surveyedFront(m,front,bottom){
  const [a,b]=front.edge,d=Math.hypot(b[0]-a[0],b[1]-a[1])
  const u=(b[0]-a[0])/d,v=(b[1]-a[1])/d,yaw=Math.atan2(v,u)
  const box=(along,y,w,h,t,offset,col,mat)=>{
   m.box(a[0]+u*along+v*offset,y,a[1]+v*along-u*offset,w,h,t,col,yaw,mat)
  }
  for(const [t,h,w,H,n] of front.windows){
   box(t,bottom+h,w+.13,H+.11,.12,.02,front.trim,47)
   box(t,bottom+h,w,H,.04,.087,0x405465,2)
   for(let j=1;j<n;j++)
    box(t+w*(j/n-.5),bottom+h,.048,H,.04,.117,front.trim,47)
   box(t,bottom+h-H*.5-.045,w+.16,.066,.21,.076,0xa7a29a,46)
  }
  if(front.balcony){
   const [t,h,w,depth]=front.balcony
   box(t,bottom+h,w,.14,depth,.30,0x674c44,34)
   box(t,bottom+h+.84,w,.091,.073,depth,0x674c44,34)
   for(let j=0;j<=10;j++)box(t-w*.5+j*w/10,bottom+h+.43,.043,.82,.055,depth,0x705048,34)
  }
  if(front.gutter){
   const [Y,...downpipes]=front.gutter
   box(d*.5,Y,d,.102,.127,.069,0x625e58,47)
   for(const t of downpipes){
    const floor=height(a[0]+u*t+v*.08,a[1]+v*t-u*.08)-.04
    if(Y>floor+.2)box(t,(floor+Y)*.5,.088,Y-floor,.086,.099,0x625e58,47)
   }
  }
 }
