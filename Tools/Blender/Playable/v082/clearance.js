// Test the padded collision rectangle, including neighbouring paving cells.
// In rectangle coordinates SAT needs 2 box axes and 3 triangle normals.
function overlapsPaving(x,z,u,v,w,d){
 const r=Math.hypot(w,d)
 for(let i=(x-r)>>5;i<=(x+r)>>5;i++)for(let j=(z-r)>>5;j<=(z+r)>>5;j++){
  const g=layers[i+128*j]
  if(!g)continue
  const p=k=>{
   const a=i*32+sections[k]/500-x,b=j*32+sections[k+1]/500-z
   return [a*u+b*v,b*u-a*v]
  }
  for(let t=g[0],end=t+7*g[1];t<end;t+=7){
   if(sections[t]>=8)continue
   const a=p(t+1),b=p(t+3),c=p(t+5)
   const beyond=(k,h)=>Math.min(a[k],b[k],c[k])>h||Math.max(a[k],b[k],c[k])< -h
   if(beyond(0,w)||beyond(1,d))continue
   const apart=(p,q,r)=>{
    const A=p[1]-q[1],B=q[0]-p[0],limit=w*Math.abs(A)+d*Math.abs(B)
    const s=A*p[0]+B*p[1],t=A*r[0]+B*r[1]
    return Math.min(s,t)>limit||Math.max(s,t)< -limit
   }
   if(!apart(a,b,c)&&!apart(b,c,a)&&!apart(c,a,b))return true
  }
 }
 return false
}
