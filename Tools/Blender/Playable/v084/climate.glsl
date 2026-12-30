// Display-referred atmosphere. Solar and lunar lighting use the same local sky.
uniform vec4 climate; // day, gold, rain, fog
uniform vec3 light;
uniform float seconds;
uniform int tier;
uniform sampler2D fields,facets;
float hash(vec2 p){
 vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
vec3 horizon(){
 vec3 h=mix(vec3(.085,.124,.196),vec3(.864,.918,.963),climate.x);
 return mix(mix(h,vec3(1.,.616,.343),climate.y),vec3(.69,.75,.79)*(.18+.82*climate.x),climate.w);
}
vec3 skyColor(vec3 ray,bool full){
 float y=max(.0,ray.y),d=max(0.,dot(ray,light));
 float storm=max(climate.z*.8,climate.w);
 vec3 top=mix(vec3(.014,.028,.075),vec3(.115,.394,.69),climate.x);
 top=mix(top,vec3(.24,.26,.427),climate.y*.8);
 vec3 c=mix(horizon(),mix(top,horizon()*.69,storm),1.-exp(-y*3.1));
 float shade=1.;
 if(full && tier>0 && ray.y>0.){
   vec2 q=ray.xz/(y+.08)*.052+seconds*vec2(.00039,-.00015);
   float mass=texture(fields,q).r*.68+texture(fields,q*2.7).r*.32;
   if(tier>=2)mass+=.16*(texture(fields,q*7.).r-.5);
   float cloud=smoothstep(.525-storm*.25,.73-storm*.25,mass)*smoothstep(.0,.08,y);
   vec3 tint=mix(vec3(1.,.992,.98),vec3(1.,.685,.47),climate.y);
   c=mix(c,tint*(.15+.93*climate.x)*(1.08-.32*storm-.29*smoothstep(.61,.95,mass)),cloud*.94);
   shade-=.84*cloud;
   if(climate.x<.3)c+=.55*(1.-cloud)*step(.9991,hash(floor(ray.xz/(y+.52)*720.)))*(.3-climate.x)*3.;
 }
 vec3 sun=mix(vec3(.62,.78,1.),vec3(1.,.964,.86),climate.x);
 sun=mix(sun,vec3(1.,.59,.23),climate.y);
 return c+sun*shade*(1.-storm)*(.136*pow(d,7.)+.24*pow(d,86.)+.36*pow(d,1400.)+smoothstep(.99984,.99995,d));
}
