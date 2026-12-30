// Supplemental street lamps are visual estimates, not collision or cadastral data.
for(const [a,b,name,k] of geoData.lines){
 if(!['residential','tertiary'].includes(k))continue
 const angle=Math.atan2(b[1]-a[1],b[0]-a[0]),L=Math.hypot(b[0]-a[0],b[1]-a[1])
 for(let j=0;j<Math.ceil(L/30);j++){
  const t=(j+.5)/Math.ceil(L/30),x=a[0]+t*(b[0]-a[0]),z=a[1]+t*(b[1]-a[1])
  if(lamps84.some(p=>Math.hypot(p[0]-x,p[2]-z)<24))continue
  for(const off of [4.1,-4.1,5.45,-5.45,6.6,-6.6]){
   const X=x+Math.sin(angle)*off,Z=z-Math.cos(angle)*off
   if(!passable(X,Z)||overlapsPaving(X,Z,1,0,.32,.32)||blocked(X,Z)||roadType(X,Z)>=0||railAt(X,Z)[0]<5||Math.abs(height(X,Z)-height(x,z))>1.3)continue
   district(X,Z,7,m=>lamp(m,X,Z,angle+Math.sign(off)*Math.PI/2))
   break
  }
 }
}
