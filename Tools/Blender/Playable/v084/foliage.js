function spray84(m,x,y,z,size,i){
 const a=i*2.39996,u=Math.cos(a)*size,v=Math.sin(a)*size;
 const c=[0x648638,0x537336,0x4a692b,0x809844,0x385c27][i%5];
 m.quad([x-u,y-.71*size,z-v],[x+u,y-.49*size,z+v],[x+u*.48,y+size,z+v*.48],[x-u*.6,y+size*.81,z-v*.6],c,36)
 m.tri([x-v,y-.56*size,z+u],[x+v,y-.73*size,z-u],[x,y+size,z],c,36)
}
function shoots84(m,x,z,h,i){
 for(let j=0;j<20;j++){
  const t=(j+.5)/20,p=j*2.4+i,r=h*.295*Math.sin(Math.PI*t)
  spray84(m,x+r*Math.cos(p),height(x,z)+(.34+t*.63)*h,z+r*Math.sin(p),h*.097,j+i)
 }
}
