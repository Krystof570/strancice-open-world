// Orthophoto-measured paint, projected into the visible parking apron.
// Evaluate inside the surface shader so inherited setts and the new apron
// share the marking without competing for depth.
float squareParkingStripe(vec3 p, vec3 n, float material){
  if(abs(p.x-925.69)>6.||abs(p.z-953.25)>6.||p.y<-12.4||p.y>-11.65||n.y<.56)return 0.;
  if(material!=0.&&material!=4.&&material!=5.&&material!=22.&&material!=23.&&material!=25.&&material!=27.&&material!=39.&&material!=40.)return 0.;
  vec2 q=p.xz-vec2(925.69,953.25);
  vec2 forward=vec2(.724836,-.688921);
  float along=dot(q,forward);
  float across=dot(q,vec2(-forward.y,forward.x));
  float stripe=abs(fract(across/1.05)-.5)*1.05;
  float a=max(.008,fwidth(along)),b=max(.008,fwidth(across));
  return (1.-smoothstep(2.025-a,2.025+a,abs(along)))*
         (1.-smoothstep(3.94-b,3.94+b,abs(across)))*
         (1.-smoothstep(.265-b,.265+b,stripe));
}
