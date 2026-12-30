// Support points of a world-space box against the four camera planes.
function viewTest(eye,f,r,up,lx,ly,span){
 const planes=[f]
 for(const sign of [-1,1]){
  planes.push(f.map((v,i)=>v+sign*lx*r[i]),f.map((v,i)=>v+sign*ly*up[i]))
 }
 return bounds=>{
  if(!bounds)return true
  const dx=bounds[0]-eye[0],dy=bounds[1]-eye[1],dz=bounds[2]-eye[2]
  for(const [a,b,c] of planes){
   if(dx*a+dy*b+dz*c+Math.abs(a)*bounds[3]+Math.abs(b)*bounds[4]+Math.abs(c)*bounds[5]<-.2)return false
  }
  return true
 }
}
