// Seams, aggregate and cobble fans are colour only, never displacement.
if(dist<36.){
 float fade=1.-smoothstep(11.,36.,dist);
 if(kind==25.){
   vec2 st=mat2(.753,-.658,.658,.753)*pos.xz;
   float strip=floor(st.x*.68);
   float across=fract(st.x*.68)-.5;
   vec2 polar=vec2(across,mod(st.y*.74+.5*mod(strip,2.),1.)+.48);
   float radius=length(polar);
   float arc=floor(radius*10.);
   vec2 stone=vec2(atan(polar.x,polar.y)*(arc+.5)*.81,radius*10.);
   vec2 edge=abs(fract(stone)-.5);
   float seam=smoothstep(.413,.49,max(edge.x,edge.y));
   base*=1.+fade*(.22*(random(floor(stone))-.5)-.28*seam+.065*grain);
 }
 if(kind==22.){
   vec2 uv=pos.xz;
   float repair=abs(fract((uv.x+uv.y*.63+sin(uv.y*.73)*.19)*.14)-.5);
   base*=1.-fade*(.054*step(.421,repair)+.095*step(.491,repair));
 }
 if(kind==27.)base*=1.-fade*.21*step(.965,fract(pos.x+pos.z*.77));
 if(kind==26.||kind==1.)base*=1.+fade*(.135*grain+.08*(random(floor(pos.xz*4.))-.5));
 if(kind==2.&&abs(n.y)<.2)base*=1.-fade*.11*step(.76,fract(pos.y*1.12));
 if(!eco&&kind==0.&&n.y>.54&&n.y<.98&&rgb.r>rgb.b*1.31){
   vec2 t=vec2(abs(n.z)>abs(n.x)?pos.x:pos.z,pos.y)*vec2(4.5,6.1);
   base*=1.+fade*(.064*sin(t.x*6.28)-.25*step(.9,fract(t.y)));
 }
}
