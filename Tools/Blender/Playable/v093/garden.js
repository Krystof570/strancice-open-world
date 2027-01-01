// Orthophoto crown centres, with modelled heights. Reject occupied ground.
for(const plant of spec.green93){
 const tile=bucket(plant[0],plant[1])
 ;(tile.orchard??=[]).push(plant)
}
function garden93(m,tile,near){
 for(const [x,z,h] of tile.orchard||[]){
  if(!passable(x,z)||blocked(x,z)||overlapsPaving(x,z,1,0,.42,.42))continue
  const i=(x*19+z*13)%127
  broadleaf(m,x,z,h,i)
  if(!near)continue
  for(let k=0;k<8;k++){
   const t=k*2.4+i,r=1.35+.63*Math.sin(i+k*7.7)
   const a=x+r*Math.cos(t),b=z+r*Math.sin(t)
   if(!passable(a,b)||blocked(a,b)||overlapsPaving(a,b,1,0,.36,.36))continue
   const y=height(a,b)
   if(k===1||k===4)spray84(m,a,y+.4,b,.55,i+k)
   for(let j=0;j<6;j++){
    const v=t+j*1.04,c=Math.cos(v),s=Math.sin(v),u=a+.12*c,w=b+.12*s
    const l=.16+.093*Math.sin(v*8.9)
    m.tri([u-.035*s,y-.04,w+.035*c],[u+.035*s,y-.04,w-.035*c],[u+.078*c,y+l,w+.078*s],j%2?0x72803e:0x5c732e,55)
   }
  }
 }
}
function limbs93(m,x,y,z,h,i){
 // Tapered cylinder branches with an oblique, irregular fork.
 function branch(a,b,r,t){
  const [u,v,w]=a,[U,V,W]=b
  const L=Math.hypot(U-u,V-v,W-w)
  const dx=(U-u)/L,dy=(V-v)/L,dz=(W-w)/L
  const len=Math.hypot(dy,dx)
  const p=(a,r,j)=>{
   const A=Math.PI*j/3,c=r*Math.cos(A),s=r*Math.sin(A)
   return [a[0]+(c*dy+s*dx*dz)/len,a[1]+(-c*dx+s*dy*dz)/len,a[2]-s*len]
  }
  for(let k=0;k<6;k++)m.quad(p(a,r,k),p(b,t,k),p(b,t,k+1),p(a,r,k+1),k%2?0x574837:0x605140,54)
 }
 const root=[x,y-.13,z],fork=[x+.019*h*Math.sin(i),y+.38*h,z+.03*h*Math.cos(i)]
 branch(root,fork,.024*h,.014*h)
 for(let j=0;j<5;j++){
  const t=i+j*2.4,reach=h*(.12+.043*Math.sin(i+3*j))
  const tip=[fork[0]+Math.cos(t)*reach,y+h*(.53+.053*j),fork[2]+Math.sin(t)*reach]
  branch(fork,tip,.0105*h,.0035*h)
  for(let k=0;k<3;k++){
   const a=t+2.39996*k
   spray84(m,tip[0]+h*.13*Math.cos(a),tip[1]+.065*h*k,tip[2]+h*.13*Math.sin(a),h*.128,i+j+k)
  }
 }
}
