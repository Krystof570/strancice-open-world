in vec2 uv;
out vec4 pixel;
uniform highp sampler2D picture,zbuffer;
uniform vec2 lens;
uniform vec3 vertical;
uniform vec2 sunScreen;
float linearZ(vec2 v){return .096/max(.00033,1.00033-texture(zbuffer,v).r);}
vec3 aces(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float contact(float z,vec2 offset,float r){
 float a=z-linearZ(uv+offset),b=z-linearZ(uv-offset);
 // Opposed samples cancel continuous plane slopes.
 return max(0.,min(a,b)+.48*abs(a-b)-.05*r)*(1.-smoothstep(.48*r,2.1*r,max(abs(a),abs(b))))/r;
}
vec3 reflected(vec3 c,vec3 point,float mask,float wet){
 vec3 ray=reflect(normalize(point),vertical);
 float ripple=texture(facets,uv*1.6+seconds*.005).b-.5;
 ray.xy+=vec2(.02,.081)*ripple;
 float distance=.21;
 for(int i=0;i<24;i++){
  if(i>=14&&tier<4)break;
  vec3 q=point+distance*ray;
  if(q.z<=.1)break;
  vec2 p=.5+.5*q.xy*lens/q.z;
  float edge=max(abs(p.x-.5),abs(p.y-.5));
  if(edge>=.5)break;
  float gap=q.z-linearZ(p);
  if(gap>0.&&gap<.36+distance*.22&&texture(picture,p).a>.92){
    float gloss=(mask<.35?.64:.43*wet)*(1.-smoothstep(.33,.51,edge));
    return mix(c,texture(picture,p).rgb,gloss);
  }
  distance=distance*1.22+.25;
 }
 return c;
}
float streak(vec2 st,float scale,float speed){
 st.x+=st.y*.125;
 st=st*vec2(scale,scale*.066);
 float cell=hash(vec2(floor(st.x),.65));
 st.y+=seconds*speed*(.65+.54*cell)+cell*68.;
 vec2 f=abs(fract(st)-.5);
 return step(.76,hash(floor(st)))*(1.-smoothstep(.0,.081,f.x))*(1.-smoothstep(.05,.46,f.y));
}
uniform float moisture;
uniform sampler2D history;
uniform bool hasPrev;
uniform vec3 oldF,oldU,oldR,deltaEye,dirF,dirR,dirU;
uniform vec2 jitter,prevShift;
void main(){
 vec2 px=1./vec2(textureSize(picture,0));
 vec4 src=texture(picture,uv);
 vec3 c=src.rgb;
 float z=linearZ(uv);
 vec2 slope=(uv*2.-1.-jitter)/lens;
 if(tier>=1){
  vec3 a=texture(picture,uv+vec2(px.x,0)).rgb,b=texture(picture,uv-vec2(px.x,0)).rgb;
  vec3 d=texture(picture,uv+vec2(0,px.y)).rgb,e=texture(picture,uv-vec2(0,px.y)).rgb;
  vec2 grad=vec2(lum(a-b),lum(d-e));
  float contrast=length(grad);
  vec2 tangent=vec2(-grad.y,grad.x)*px/(contrast+.001);
  vec3 blur=.5*(texture(picture,uv+tangent*.88).rgb+texture(picture,uv-tangent*.88).rgb);
  c=mix(c,mix(blur,(a+b+d+e)*.25,.44),.62*smoothstep(.04,.31,contrast));
 }
 if(z<235.&&tier>=2){
  float occ=0.,r=clamp(.06*z,.22,1.55);
  int steps=tier==4?10:tier==3?6:4;
  for(int i=0;i<10;i++){
   if(i>=steps)break;
   float t=(float(i)+1.)/float(steps);
   vec2 axis=vec2(cos(float(i)*2.4),sin(float(i)*2.4));
   occ+=contact(z,axis*lens*.5*r*t/z,r*t);
  }
  c*=1.-min(.42,occ*1.84/float(steps))*exp(-z*.016*step(.95,climate.w));
  if(src.a<.73&&tier>=3)c=reflected(c,vec3(slope,1.)*z,src.a,moisture);
 }
 if(tier>=3){
  vec3 glow=vec3(0.);
  for(int j=0;j<12;j++){
    float a=float(j)*2.4;
    vec2 delta=px*vec2(cos(a),sin(a))*(1.9+float(j)*.89);
    glow+=max(vec3(0.),texture(picture,uv+delta).rgb-.96);
  }
  c+=glow*.043;
  if(sunScreen.x>-1.){
    float rays=0.;
    for(int j=1;j<=12;j++){
      vec2 p=mix(uv,sunScreen,float(j)*.038);
      rays+=step(280.,linearZ(p));
    }
    c+=vec3(1.,.817,.62)*rays*.009*(1.-climate.w)*exp(-length(uv-sunScreen)*3.);
  }
 }
 if(tier>=2)c=mix(c,sqrt(aces(c*c*1.04)),.62);
 if(climate.z>.0){
  float rain=streak(uv,175.,9.)+.52*streak(uv,313.,13.);
  c+=vec3(.67,.81,1.)*rain*(.12+.13*climate.x)*smoothstep(.7,4.,z);
 }
 c*=1.-.139*dot(uv-.5,uv-.5);
 if(hasPrev){
  vec3 q=deltaEye+z*(dirF+slope.x*dirR+slope.y*dirU);
  vec2 p=.5+.5*(prevShift+lens*vec2(dot(q,oldR),dot(q,oldU))/max(dot(q,oldF),.05));
  if(all(lessThan(abs(p-.5),vec2(.497)))){
   vec3 prev=texture(history,p).rgb;
   float error=length(c-prev);
   float blend=.69*(1.-smoothstep(.067,.37,error))*(1.-.78*climate.z);
   c=mix(c,clamp(prev,c-.119,c+.119),blend);
  }
 }
 pixel=vec4(c,1.);
}
