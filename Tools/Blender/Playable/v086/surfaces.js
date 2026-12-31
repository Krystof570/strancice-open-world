// One metre triangle grid. The GPU top, paint and tyre/foot heights use
// exactly the same interpolant inside each polygon.
function pavingCategory(kind){
 return kind===10?0:kind>10?7:kind;
}
function planar86(x,z,node){
 const a=Math.floor(x),b=Math.floor(z),u=x-a,v=z-b;
 const low=node(a,b),high=node(a+1,b+1);
 return u<v?low*(1-v)+node(a,b+1)*(v-u)+high*u:low*(1-u)+node(a+1,b)*(u-v)+high*v;
}
const anchors86=@anchors@;
function topNode86(x,z,k){
 let level=roadBase(x,z)+deckLift(x,z)+roadTop;
 for(const [a,b,y,offset] of anchors86){
  const r=clamp(1-Math.hypot(a-x,b-z)/3.5,0,1);
  if(r)level+=(y-offset)*r*r*(3-2*r);
 }
 if(k===5||k===6)return level+kerb(x,z);
 if(k===8)return level+.009;
 if(k===9)return level+Math.max(earth(x,z,1009)+.012,spec.lake[4]+.004)-earth(x,z);
 return level+cushion(x,z);
}
function surfaceY86(x,z,k){
 return planar86(x,z,(a,b)=>topNode86(a,b,k));
}
const groundHas86=(x,z)=>x>=0&&z>=0&&x<2016&&z<2016&&Boolean(groundCells86[2016*z+x]);
function groundNode86(x,z){
 const y=earth(x,z,1009);
 if(!(groundHas86(x,z)||groundHas86(x-1,z)||groundHas86(x,z-1)||groundHas86(x-1,z-1)))return y;
 return Math.min(y,topNode86(x,z,7)-.033);
}
function groundY86(x,z){
 // Outside the altered grid the parent terrain is exactly planar here too.
 return planar86(x,z,groundNode86);
}
function surfaceDrape86(m,poly,k,color,material,lift=0,cache){
 const node=(a,b)=>{
  if(!cache)return topNode86(a,b,k);
  const key=a+2017*b;
  let y=cache.get(key);
  if(y===undefined){y=topNode86(a,b,k);cache.set(key,y)}
  return y;
 };
 const [lo,hi]=[Math.min(...poly.map(p=>p[0])),Math.max(...poly.map(p=>p[0]))];
 for(let a=Math.floor(lo);a<hi;a++){
  const col=half(half(poly,p=>p[0]-a),p=>a+1-p[0]);
  if(col.length<3)continue;
  const minZ=Math.min(...col.map(p=>p[2])),maxZ=Math.max(...col.map(p=>p[2]));
  for(let b=Math.floor(minZ);b<maxZ;b++){
   const cell=half(half(col,p=>p[2]-b),p=>b+1-p[2]);
   if(cell.length<3)continue;
   const diag=p=>p[2]-b-p[0]+a;
   const h=node(a,b)+lift,top=node(a+1,b+1)+lift;
   function emit(slice,mid,swap){
    const pts=slice.map(([x,,z])=>{
     const dx=x-a,dz=z-b,u=swap?dx:dz,v=swap?dz:dx;
     return [x,h+(mid-h)*u+(top-mid)*v,z];
    });
    for(let i=2;i<pts.length;i++){
     const [A,B,C]=[pts[0],pts[i-1],pts[i]];
     const signed=(B[0]-A[0])*(C[2]-A[2])-(B[2]-A[2])*(C[0]-A[0]);
     if(Math.abs(signed)>1e-12)m.tri(A,B,C,color,material);
    }
   }
   emit(half(cell,diag),node(a,b+1)+lift,false);
   emit(half(cell,p=>-diag(p)),node(a+1,b)+lift,true);
  }
 }
}
function pave(m,x,z){
 const g=layers[tileId(x,z)];
 if(!g)return;
 const xyz=j=>[x+sections[j]/500,0,z+sections[j+1]/500];
 const cache=[new Map(),new Map(),new Map(),new Map()];
 const edges=new Map();
 for(let j=g[0],end=j+7*g[1];j<end;j+=7){
  const kind=sections[j],k=pavingCategory(kind),tri=[xyz(j+1),xyz(j+3),xyz(j+5)];
  const walk=k===5||k===6;
  surfaceDrape86(m,tri,k,paveColors[kind],materials[kind],0,cache[k===8?2:k===9?3:walk?1:0]);
  if(k===8||k===9)continue;
  for(let i=0;i<3;i++){
   const a=tri[i],b=tri[(i+1)%3];
   const p=Math.round(a[0]*500)*1100000+Math.round(a[2]*500);
   const q=Math.round(b[0]*500)*1100000+Math.round(b[2]*500);
   const id=Math.min(p,q)+'/'+Math.max(p,q)+'/'+Number(walk);
   if(edges.has(id))edges.delete(id);
   else edges.set(id,[a,b,k]);
  }
 }
 for(const [A,B,k] of edges.values()){
  const dx=B[0]-A[0],dz=B[2]-A[2],L=Math.hypot(dx,dz);
  if(L<.004)continue;
  const n=Math.ceil(L/.65), nx=.006*dz/L,nz=-.006*dx/L;
  for(let j=0;j<n;j++){
   const u=(j+.5)/n,a=A[0]+u*dx,b=A[2]+u*dz;
   const l=roadType(a+nx,b+nz),r=roadType(a-nx,b-nz);
   if(l===r||l>=0&&r>=0&&(l===5||l===6)===(r===5||r===6))continue;
   const other=l===k?r:l;
   const sample=t=>{
    const a=A[0]+t*dx,b=A[2]+t*dz,top=surfaceY86(a,b,k);
    const low=other>=0?surfaceY86(a,b,other):Math.min(top,core(a,b)?originalGround(a,b):groundY86(a,b))-.018;
    return [[a,top,b],[a,Math.min(low,top),b]];
   };
   const [p,d]=sample(j/n),[q,e]=sample((j+1)/n);
   if(p[1]-d[1]>.005||q[1]-e[1]>.005)m.quad(p,q,e,d,0x848078,44);
  }
 }
}
