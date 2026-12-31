 }else if(kind>=43.&&kind<=47.){
  float fine=texture(facets,uv*.64).r-.5;
  float speck=texture(facets,uv*.31).g-.5;
  if(kind==43.){
   base=mix(base,vec3(.30,.303,.294),.36)*(1.+grain*.2+patches*.28+fine*.15);
   rough=.82+speck*.05;relief=.14*grain+.10*fine;
  }else if(kind==44.){
   vec2 slabs=mat2(.866,.5,-.5,.866)*uv/3.2;
   vec2 joint=smoothstep(vec2(.485),vec2(.5),abs(fract(slabs)-.5));
   float cuts=max(joint.x,joint.y)*near*.30;
   base*=.98+grain*.13+patches*.18+speck*.13-cuts*.28;
   rough=.83+speck*.09;relief=.2*fine-cuts*.11;
  }else if(kind==45.||kind==46.){
   vec2 grid=mat2(.81,.586,-.586,.81)*uv*(kind==45.?vec2(8.33,9.09):vec2(5.,10.));
   grid.x+=mod(floor(grid.y),2.)*(kind==45.?.32:.5);
   vec2 aa=fwidth(grid),edge=abs(fract(grid)-.5);
   float grout=max(smoothstep(.472-aa.x,.496+aa.x,edge.x),smoothstep(.455-aa.y,.497+aa.y,edge.y));
   float tone=hash(floor(grid))-.5;
   float detailFade=1.-smoothstep(.23,1.3,max(aa.x,aa.y));
   base*=1.+grain*.12+patches*.19+detailFade*(tone*.17-grout*.24+fine*.10);
   rough=.76+tone*.065+grout*.08;relief=detailFade*(fine*.20-grout*.10);
  }else{
   base*=.96+.43*grain+.33*patches+.16*fine;
   rough=.92;relief=.13*fine+.21*grain;
  }
