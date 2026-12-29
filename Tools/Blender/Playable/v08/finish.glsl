// Tangent-plane grain, weathered shop glazing and tactile edges.
float nearMask=1.-smoothstep(10.,48.,dist);
bool station=pos.x>855.&&pos.x<986.&&pos.z>830.&&pos.z<902.;
bool square=pos.x>893.&&pos.x<975.&&pos.z>940.&&pos.z<1012.;
if(kind==7.){
 base=mix(base,vec3(.39,.66,.64),.33);
}
if(kind==21.)base*=.94+.08*random(floor(pos.xy*vec2(270.,3.)));
if(kind==2.){
 vec3 ray=reflect(normalize(pos-eye),n);
 float f=smoothstep(-.28,.19,ray.y);
 base=mix(base,mix(vec3(.12,.17,.18),vec3(.55,.7,.79),f),.46);
 base+=.045*step(.91,fract(pos.y*3.4))*nearMask;
}
if(eco){
 if(kind==22.||kind==4.)base*=.985+.148*grain;
 if(kind==24.)base*=1.-.19*step(.89,fract((pos.x+pos.z*.37)*9.));
 if((kind==5.||kind==23.)&&abs(n.y)>.88){
   vec2 cell=mat2(.826,-.564,.564,.826)*pos.xz*vec2(3.35,6.7);
   cell.x+=.5*mod(floor(cell.y),2.);
   vec2 sep=abs(fract(cell)-.5);
   if(square)base=mix(base,vec3(.697,.612,.516),.53);
   base*=1.-.21*nearMask*smoothstep(.43,.5,max(sep.x,sep.y));
 }
 if(station&&pos.y> -8.1&&pos.y< -7.38&&abs(n.y)>.93&&base.r>base.b*1.26)base=mix(base,vec3(.32,.288,.253),.44);
}else if(dist<50.){
 vec2 uv=abs(n.y)>.68?pos.xz:vec2(abs(n.z)>abs(n.x)?pos.x:pos.z,pos.y);
 float variation=random(floor(uv*1.7))-.5;
 if(kind==24.)base*=1.-nearMask*(.22*step(.88,fract(uv.x*9.))+.07*variation);
 if(kind==4.||kind==22.){
   base*=.98+grain*.14+variation*.048;
   vec2 joint=fract(uv*vec2(.26,.35)+.022*sin(uv.yx*2.35));
   base*=1.-.085*step(min(joint.x,joint.y),.009)*nearMask;
 }
 if((kind==5.||kind==23.||(square&&abs(n.y)>.93&&rgb.r>rgb.b*1.23))&&abs(n.y)>.88){
   vec2 cell=mat2(.826,-.564,.564,.826)*uv*vec2(3.35,6.7);
   cell.x+=.5*mod(floor(cell.y),2.);
   vec2 sep=abs(fract(cell)-.5);
   float crack=smoothstep(.43,.5,max(sep.x,sep.y));
   if(square)base=mix(base,vec3(.697,.612,.516),.53);
   base*=1.+nearMask*((random(floor(cell))-.5)*.136-.24*crack);
 }
 if(station&&pos.y> -8.1&&pos.y< -7.38&&abs(n.y)>.93&&base.r>base.b*1.26){
   base=mix(base,vec3(.32,.288,.253),.44);
   base+=.033*(random(floor(vec2(dot(uv,vec2(.61,-.79))*7.,dot(uv,vec2(.79,.61))*53.)))-.5);
 }
 if(kind==0.&&abs(n.y)<.2&&square){
   base=mix(base,vec3(dot(base,vec3(.333))),.16);
   base*=1.+nearMask*(.052*grain+.03*variation);
 }
 if(kind==6.)base*=.89+.18*random(floor(pos.xz*1.5+pos.y));
 if(kind==1.)base+=vec3(.049,.062,.025)*variation;
}
