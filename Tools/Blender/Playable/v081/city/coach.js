// A separate coach interior is created only for nearby cars. All geometry is
// specified in the same car-local metres used by the walking controller.
const floorAt=u=>.55+.72*clamp((Math.abs(u)-7.35)/1.62,0,1)
const seats=unit.doors.map((doors,i)=>{
 const rows=[]
 for(let j=0;j<12;j++){
  const u=(j-5.5)*.969
  for(let l=0;l<=1;l++)if(l||doors.every(d=>Math.abs(u-d)>1.21))rows.push([u,l])
 }
 return rows
})
function cabLabel(m,txt,u,h,v,rot,w,ht,ink=0xffc247){
 const c=document.createElement('canvas'),ctx=c.getContext('2d')
 c.width=Math.floor(14*w/ht);c.height=14
 ctx.font='bold 11px Arial';ctx.textAlign='center';ctx.fillText(txt,c.width*.5,11,c.width-3)
 const rgba=ctx.getImageData(0,0,c.width,14).data
 const pt=(i,j)=>[u+Math.cos(rot)*w*(i/c.width-.5),h+ht*(.5-j/14),v+Math.sin(rot)*w*(i/c.width-.5)]
 for(let j=0;j<14;j++)for(let i=0;i<c.width;i++){
  const filled=q=>q<c.width&&rgba[(j*c.width+q)*4+3]>90
  if(!filled(i))continue
  const left=i
  while(filled(i))i++
  m.quad(pt(left,j),pt(i,j),pt(i,j+1),pt(left,j+1),ink,6)
 }
}
function makeCoach(i){
 const m=builder(),{box}=m,doors=unit.doors[i]
 const metal=0xa7acb2,liner=0xe6e4da,trim=0x37536b,rubber=0x4c565f
 const floor=(u,y,v,w,d)=>box(u,y-.049,v,w,.098,d,0x646e77)
 floor(0,.55,0,14.74,2.7)
 floor(0,2.54,0,12.76,2.57)
 box(0,4.36,0,20,.11,2.02,liner)
 for(const side of [-1,1]){
  const back=side*1.319
  for(const [a,b] of [[.5,1.22],[2.12,2.95],[4.05,4.43]]){
   const spans=b<3?[[-12.7,doors[0]-.75],[doors[0]+.75,doors[1]-.75],[doors[1]+.75,12.7]]:[[-12.7,12.7]]
   for(const [p,q] of spans)box((p+q)/2,(a+b)*.5,back,q-p,b-a,.055,liner)
  }
  for(const y of [2.41,4.28]){
   box(0,y,-.47*side,12,.052,.15,0xfff8d3,0,6)
   box(0,y-.036,1.06*side,11.98,.044,.33,metal)
   box(0,y-.058,.894*side,11.95,.045,.036,trim)
  }
  for(const d of doors){
   for(const sign of [-1,1]){
    box(d+sign*.775,1.53,side*1.24,.088,1.99,.16,0x3e6685)
    box(d+sign*.725,1.48,side*1.07,.043,1.78,.043,0xf6b826)
   }
   box(d,.56,side*1.19,1.46,.04,.32,0xd3c654)
  }
  // Common landing at the ends. One flight hugs each side of the corridor.
  floor(side*11.06,1.27,0,4.24,2.57)
  box(side*8.15,.496,.78,1.72,.126,1.115,0x4c555b)
  box(side*8.14,.86,.27,1.7,.75,.098,0x65727c)
  box(side*10.94,3.98,0,4.42,.098,2.26,liner)
  box(side*10.92,3.896,0,3.34,.043,.19,0xfff7ce,0,6)
  for(let j=-3;j<=3;j++){
   const a=j*1.923-.84
   for(const h of [1.672,3.456]){
    if(h<2&&doors.some(d=>Math.abs(a-d)<1))continue
    box(a,h,side*1.29,.108,.976,.081,0x445464)
    box(a,h,side*1.225,.061,.966,.036,0xe9e9df)
   }
  }
  for(const h of [1.224,2.09,3.018,3.874]){
   for(const [a,b] of h<2.8?[[-7.42,doors[0]-.77],[doors[0]+.77,doors[1]-.77],[doors[1]+.77,7.42]]:[[-7.42,7.42]]){
    box((a+b)/2,h,back,b-a,.082,.182,0x404f5e)
   }
  }
  for(let j=0;j<5;j++){
   const u=side*(7.35+.324*(j+.5)),h=.55+.144*(j+1)
   box(u,h-.083,-.42,.325,.166,1.66,rubber)
   box(u-side*.149,h,-.42,.026,.014,1.65,0xffd675)
  }
  for(let j=0;j<9;j++){
   const u=side*(8.98-.29*(j+.5)),h=1.27+1.27*(j+1)/9
   box(u,h-.081,.736,.30,.162,1.085,rubber)
   box(u+side*.13,h,.736,.031,.013,1.085,0xffdf8a)
   box(u,h+.85,.215,.312,.063,.056,0xe3aa29)
   if(j%2===0)box(u,h+.41,.22,.034,.84,.034,metal)
  }
  for(const y of [2.343,4.247]){
   box(6.32*side,y,0,.068,.176,1.12,0x131e26)
   cabLabel(m,'S9  STRANČICE',6.28*side,y,0,side*Math.PI/2,1.068,.15)
   cabLabel(m,'S9  STRANČICE',6.36*side,y,0,-side*Math.PI/2,1.068,.15)
  }
  const cab=i===0&&side===1||i===2&&side===-1
  if(cab){
   box(side*11.53,2.01,0,.56,.47,1.97,0x475462)
   for(let j=-1;j<=1;j++){
    box(side*11.41,2.32,j*.51,.145,.27,.39,0x1e2b34)
    box(side*11.32,2.32,j*.51,.015,.21,.33,j?0x45698a:0x639990,0,6)
   }
   box(10.47*side,1.75,0,.48,.12,.58,trim)
   box(10.21*side,2.11,0,.1,.76,.58,trim)
   box(11.13*side,2.3,.77,.062,.36,.065,0x1d2121)
  }else{
   floor(side*13.04,1.27,0,.56,1.06)
   for(const k of [-1,1])box(side*12.69,2.36,k*.88,.09,2.27,.77,liner)
   box(side*12.69,3.54,0,.13,.23,1.37,trim)
  }
 }
 for(const [u,l] of seats[i]){
  const h=l?2.54:.55,sign=u<0?-1:1
  for(const side of [-1,1]){
   const v=side*.82,blue=i===0&&l?0x773b40:0x1f517c
   if(side===1&&Math.abs(u+2.42)<.06||side===-1&&Math.abs(u-1.45)<.06){
    box(u,h+.811,v+.23*side,.271,.675,.336,i===1?0x993c25:0x525b50)
    box(u-sign*.235,h+.482,v+.23*side,.24,.174,.35,0x2d3948)
    for(const k of [-1,1]){
     box(u-sign*.075,h+.845,v+.23*side+k*.189,.201,.305,.088,0x555451)
     box(u-sign*.196,h+.715,v+.23*side+k*.17,.084,.093,.092,0xd1a385)
    }
    box(u,h+1.239,v+.23*side,.22,.257,.206,0xd1a385)
    box(u,h+1.356,v+.23*side,.244,.092,.225,0x392a24)
   }
  }
 }
 return m.upload()
}
function makeRow(){
 const m=builder(),{box}=m,u=0,h=0,sign=1,blue=0x1f517c
 for(const side of [-1,1]){
   const v=side*.82
   box(u,h+.23,v,.25,.46,.18,0x4f565a)
   box(u,h+.415,v,.49,.136,.948,blue)
   box(u+sign*.218,h+.805,v,.117,.83,.94,blue)
   for(const k of [-1,1]){
    const z=v+k*.239
    box(u+sign*.219,h+1.237,z,.151,.166,.427,0x35485f)
    box(u+sign*.284,h+.81,z,.037,.58,.444,0x374858)
    box(u+sign*.31,h+.823,z,.037,.34,.371,0x89959f)
    box(u+sign*.331,h+.971,z,.024,.044,.098,0x384651)
    box(u+sign*.307,h+1.14,z,.044,.064,.372,0xb5babe)
    box(u+sign*.145,h+1.197,z,.028,.147,.311,0xe3e5e3)
   }
   for(const d of [-.47,0,.47])box(u,h+.656,v+d,.39,.066,.049,0x7d8b99)
 }
 return m.upload()
}
function badges(i){
 const m=builder()
 for(const side of [-1,1]){
  const face=side*1.452
  m.box(0,2.404,face,2.06,.233,.056,0x091929)
  cabLabel(m,'S9   STRANČICE',0,2.40,face+.033*side,side>0?0:Math.PI,1.85,.19)
  cabLabel(m,['471','071','971'][i],0,.876,face,side>0?0:Math.PI,.72,.24,0xffffff)
 }
 return m.upload()
}
function limited(i){
 const m=builder()
 m.box(0,2.6,0,25.9,3.84,2.8,0xe5e8ec)
 for(const k of [-1,1]){
  m.box(0,1.59,k*1.41,25,.86,.06,0x173766)
  m.box(0,3.46,k*1.405,25,.96,.06,0x214878)
  m.box(0,2.85,k*1.406,25,.21,.06,0x318acc)
  m.box(9.5*k,.44,0,3.2,.8,2.31,0x353c40)
  m.box(k*12.97,2.41,0,.13,2.65,2.6,0x194572)
 }
 return m.upload()
}
