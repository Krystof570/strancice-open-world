const crossings85 = @crossings@;
function crossingPoint(c,along,across){
 const u=Math.cos(c.yaw),v=Math.sin(c.yaw);
 return [c.x+along*u-across*v,0,c.z+along*v+across*u];
}
function stripe85(c,i){
 const across=(i-(c.count-1)/2)*c.spacing;
 const h=c.length/2,w=c.width/2;
 return [[-h,-w],[-h,w],[h,w],[h,-w]].map(([u,v])=>crossingPoint(c,u,v+across));
}
// Render paint only at the intersection with its supporting paved triangle.
function crossingPaint(m,x,z){
 const cell=layers[tileId(x,z)];
 if(!cell)return;
 const marks=crossings85.filter(c=>c.count&&c.x>=x-7&&c.x<=x+39&&c.z>=z-7&&c.z<=z+39);
 if(!marks.length)return;
 const at=i=>[x+sections[i]/500,0,z+sections[i+1]/500];
 for(let i=cell[0];i<cell[0]+7*cell[1];i+=7){
  const k=sections[i];
  if(k>=8)continue;
  const tri=[at(i+1),at(i+3),at(i+5)];
  const det=(a,b,p)=>(b[0]-a[0])*(p[2]-a[2])-(b[2]-a[2])*(p[0]-a[0]);
  const winding=Math.sign(det(...tri));
  if(!winding)continue;
  for(const c of marks){
   if(k>=5&&c.mode!=='zpevneni')continue;
   if(tri.some(a=>Math.abs(a[0]-c.x)>15||Math.abs(a[2]-c.z)>15)&&
      !tri.some(a=>Math.hypot(a[0]-c.x,a[2]-c.z)<10))continue;
   for(let j=0;j<c.count;j++){
    let patch=stripe85(c,j);
    for(let edge=0;edge<3&&patch.length>=3;edge++){
     patch=half(patch,p=>winding*det(tri[edge],tri[(edge+1)%3],p));
    }
    const offset=(u,v)=>{
     const level=k<5?roadTop+cushion(u,v):k===7?.139:roadTop+kerb(u,v);
     return roadBase(u,v)+deckLift(u,v)+level-earth(u,v)+.016;
    };
    if(patch.length>=3)drape(m,patch,offset,0xeae8dc);
   }
  }
 }
}
