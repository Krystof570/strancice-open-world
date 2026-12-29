// Cubic B-spline, 2 m knots. Continuous tangent even at DEM cell boundaries.
function roadBase(x,z){
 const a=clamp(x*.5,1,1006.99999),b=clamp(z*.5,1,1006.99999)
 const i=a|0,j=b|0
 const spline=(u,A,B,C,D)=>B+(A-2*B+C)/6+u*((C-A)/2+u*((A-2*B+C)/2+u*(D-A+3*(B-C))/6))
 const line=k=>spline(a-i,groundAt(i-1,k),groundAt(i,k),groundAt(i+1,k),groundAt(i+2,k))
 return spline(b-j,line(j-1),line(j),line(j+1),line(j+2))
}
