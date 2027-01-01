// Street-side details use physical metres in the coordinate frame of each
// surveyed edge. Only the shell and roof are needed at distant LOD.
function streetHouse92(m,p,floors,o,near){
 const levels=p.slice(1).map(([x,z])=>height(x,z)).sort((a,b)=>a-b)
 const base=levels[Math.floor(levels.length/2)],bottom=levels[0]-.48
 const garage=o.feature==='garage',shed=o.feature==='shed'
 const eave=base+(garage?2.68:shed?2.52:.37+floors*2.88)
 const metal=0x5e6363,stone=0x989287,cream=0xe7e4da,glass=0x445667
 for(const raw of o.faces){
  const wall=raw.at(-1)==='wall',corners=(wall?raw.slice(0,-1):raw).map(([x,h,z])=>[x,h+eave,z])
  const draw=corners.length===3?m.tri:m.quad
  draw(...corners,wall?o.wall:o.cover,wall?42:o.rise>1.8?43:44)
 }
 for(let i=1;i<p.length;i++){
  const [x,z]=p[i-1],[X,Z]=p[i],u=X-x,v=Z-z,L=Math.hypot(u,v)
  if(L<.01)continue
  const yaw=Math.atan2(v,u),front=i===o.edge
  const at=(t,r=0)=>[x+(u*t-v*r*o.sign)/L,z+(v*t+u*r*o.sign)/L]
  const box=(t,y,r,w,h,d,c,k=47,slope=0)=>{
   const [a,b]=at(t,r)
   m.box(a,y,b,w,h,d,c,yaw,k,slope)
  }
  m.quad([x,bottom,z],[X,bottom,Z],[X,eave,Z],[x,eave,z],o.wall,42)
  if(!near)continue
  // Party walls on the twins do not have exterior windows.
  if((o.feature==='sharedE'&&(i===5||i===6))||(o.feature==='sharedW'&&(i===2||i===3)))continue
  const y0=height(x,z),y1=height(X,Z),mid=(y0+y1)/2
  box(L/2,mid+.045,.014,L,.58,.066,stone,46,(y1-y0)/L)
  box(L/2,eave-.065,.062,L,.135,.16,o.trim)
  if(o.roof==='flat'){
   box(L/2,eave+.105,0,L,.25,.19,o.wall,42)
   box(L/2,eave+.25,0,L+.06,.047,.234,metal)
  }
  if(L<2.2)continue
  if(front||L>6){
   box(L/2,eave-.167,.13,L,.086,.118,metal)
   box(.23,(y0+eave)/2,.115,.084,eave-y0,.084,metal)
   for(let h=y0+.36;h<eave-.33;h+=1.55)box(.23,h,.119,.125,.042,.125,o.trim)
  }
  if(garage||shed){
   if(!front)continue
   const w=Math.min(L-.61,garage?4.7:1.55)
   box(L/2,mid+1.085,.06,w,2.17,.09,o.trim)
   for(let j=1;j<=7;j++)box(L/2,mid+j*.272,.118,w,.023,.03,metal)
   box(L/2,mid+.78,.158,.36,.065,.09,cream)
   continue
  }
  const count=front?o.bays:Math.max(1,Math.floor(L/3.32))
  const span=L/count,frame=o.feature==='terrace'?o.trim:cream
  for(let j=0;j<count;j++){
   const t=span*(j+.5),w=Math.min(span-.56,front?1.64:1.24)
   for(let floor=0;floor<floors;floor++){
    const H=base+floor*2.88
    if(front&&!floor&&j===o.entry){
     const y=height(...at(t,.22))
     const W=Math.min(1.14,span-.36)
     box(t,y+1.1,.04,W+.17,2.28,.136,cream,42)
     box(t,y+1.075,.115,W,2.15,.095,o.trim)
     box(t,y+1.51,.173,W*.64,.91,.025,glass,2)
     box(t+W*.36,y+1.07,.2,.04,.32,.073,metal)
     box(t,y+.017,.26,W+.25,.13,.55,stone,46)
     const depth=o.feature==='canopy'?1.06:.68
     box(t,y+2.36,depth*.5,W+.45,.095,depth,metal)
     for(const side of [-1,1])box(t+side*(W/2+.11),y+2.21,.2,.055,.27,.39,o.trim)
     continue
    }
    const balcony=front&&floor===1&&(o.feature==='loggia'||o.feature==='terrace')
    const h=balcony?2.13:1.43,y=H+(balcony?1.42:1.86)
    box(t,y,.052,w+.16,h+.16,.135,frame)
    box(t,y,.129,w,h,.032,glass,2)
    box(t,y,.153,.064,h,.042,frame)
    if(front&&w>1.3)box(t,y+.29,.153,w,.052,.04,frame)
    box(t,y-.5*h-.08,.13,w+.27,.075,.32,stone,46)
   }
  }
  if(!front)continue
  if(o.feature==='loggia'||o.feature==='terrace'){
   const y=base+3.16
   box(L/2,y,.57,L-.55,.185,1.22,stone,46)
   for(const H of [.24,1.02])box(L/2,y+H,1.11,L-.61,.049,.057,o.trim)
   for(let j=.36;j<L-.29;j+=.145)box(j,y+.57,1.11,.025,.91,.025,o.trim)
   for(const d of [.326,L-.326])box(d,y+.61,.59,.056,.97,1.09,o.trim)
  }
  if(o.feature==='solar'){
   const bays=Math.floor((L-1)/1.07)
   for(let k=0;k<bays;k++)for(let row=0;row<2;row++){
    const t=L/2+(k-(bays-1)/2)*1.07,r=.86+1.23*row
    const point=(a,b)=>{const [X,Z]=at(t+a,-r-b);return [X,eave+.114+(r+b)*o.pitch,Z]}
    m.quad(point(-.51,-.59),point(.51,-.59),point(.51,.59),point(-.51,.59),0x293d53,47)
   }
  }else if(o.feature==='dormer'){
   box(L*.51,eave+.73,-1.34,2.18,1.51,2.39,o.wall,42)
   box(L*.51,eave+1.52,-1.32,2.38,.115,2.68,o.trim,44)
   box(L*.51,eave+.88,-.11,1.58,.89,.12,cream)
   box(L*.51,eave+.88,-.034,1.42,.78,.045,glass,2)
   box(L*.51,eave+.88,.014,.055,.8,.05,cream)
  }
  if(o.rise>=1.8&&L>5.5){
   const t=L*.74,r=-1.52
   if(contains(p,...at(t,r))){
    box(t,eave+.91,r,.52,2.11,.47,0x95614c,45)
    box(t,eave+2.01,r,.64,.109,.58,metal)
   }
  }
 }
}
