uniform highp sampler2DShadow farDark;
uniform float moisture;
in vec3 pos,rgb,sm;
flat in float kind;
uniform vec3 eye;
uniform highp sampler2DShadow dark;
uniform float span;
uniform vec3 lamps[12];
uniform int lampCount;
out vec4 pixel;

float visibility(float nl){
 float edge=max(abs(sm.x-.5),abs(sm.y-.5));
 vec3 farUv=(sm-.5)*vec3(.38,.38,.55)+.5;
 float farLit=tier>=3&&edge<1.3?texture(farDark,farUv-vec3(0.,0.,.0004)):1.;
 if(edge>.497||sm.z<.0||sm.z>1.)return farLit;
 float texel=1./float(textureSize(dark,0).x);
 float bias=(.022+texel*105.*(1.-nl))/330.;
 int taps=tier<2?1:tier==2?5:tier==3?9:16;
 float sum=0.;
 for(int i=0;i<16;++i){
  if(i>=taps)break;
  float a=float(i)*2.399963;
  vec2 q=vec2(cos(a),sin(a))*sqrt(float(i))*texel*.85;
  sum+=texture(dark,vec3(sm.xy+q,sm.z-bias));
 }
 return mix(sum/float(taps),farLit,smoothstep(.409,.497,edge));
}
// GGX normal distribution, Schlick Fresnel, Smith geometry (dielectrics).
vec3 specular(vec3 n,vec3 v,vec3 l,float rough,vec3 f0){
 vec3 h=normalize(l+v);
 float nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),.001);
 float a=rough*rough,a2=a*a,b=nh*nh*(a2-1.)+1.,k=.125*(rough+1.)*(rough+1.);
 vec3 F=f0+(1.-f0)*pow(clamp(1.-dot(v,h),0.,1.),5.);
 return F*min(28.,a2*nl/(12.56637*b*b*(nl*(1.-k)+k)*(nv*(1.-k)+k)+.000001));
}
void main(){
 vec3 dx=dFdx(pos),dy=dFdy(pos),n=normalize(cross(dx,dy));
 vec3 v=normalize(eye-pos),base=rgb;
 float dist=length(pos-eye),day=climate.x,rain=climate.z;
 float near=1.-smoothstep(15.,60.,dist);
 bool grass=kind==1.,leaves=kind==6.,glass=kind==2.||kind==7.,water=kind==3.;
 bool asphalt=kind==22.||kind==4.,paving=kind==23.||kind==5.||kind==25.;
 bool roof=kind==0.&&n.y>.47&&n.y<.985&&rgb.r>rgb.b*1.12;
 bool metal=kind==32.;
 vec2 wall=vec2(abs(n.z)>abs(n.x)?pos.x:pos.z,pos.y);
 vec2 uv=abs(n.y)>.54?pos.xz:wall;
 vec3 field=texture(fields,uv*.104).rgb-.5;
 float patches=texture(fields,uv*.028).r-.5;
 float grain=field.g,relief=.08*grain,rough=.78,mask=1.;
 float wet=moisture*smoothstep(.65,.97,n.y)*clamp(.65+1.9*field.r,.19,1.);
 vec3 emit=vec3(0.);
 if(kind==30.){
  vec2 chain=vec2(pos.x+pos.z,pos.y)*14.;
  if(min(abs(fract(chain.x+chain.y)-.5),abs(fract(chain.x-chain.y)-.5))>.064)discard;
 }
 if(kind==22.&&pos.y<32.45&&abs(pos.x-266.4)<21.&&abs(pos.z-1799.)<17.){
  vec2 p=pos.xz-vec2(266.4,1799.);
  if(abs(dot(p,vec2(.974,.226)))>3.18&&abs(dot(p,vec2(-.383,.924)))<13.4)discard;
 }
 if(kind==7.&&mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),3.)!=0.)discard;
 if(grass){
  base=mix(base,vec3(.345,.456,.215),.46);
  base*=.91+.41*field.r+.69*field.b+.53*patches;
  base+=vec3(.14,.053,-.08)*patches;
  relief=field.b*.55;
 }else if(leaves){
  vec2 leafUV=vec2(pos.x+.71*pos.z,pos.y-.59*pos.z);
  vec3 leaf=texture(fields,leafUV*.29).rgb-.5;
  float tufts=texture(fields,leafUV*.88).r-.5;
  if(leaf.r+.54*tufts+.51*leaf.b<-.36-.28*abs(dot(n,v))&&tier>0)discard;
  base=mix(base,vec3(.285,.404,.164),.32)*(.95+leaf.r*.86+1.02*tufts+.57*leaf.b);
  relief=leaf.r+tufts+.4*leaf.b;
 }else if(asphalt){
  base=mix(base,vec3(.293,.307,.324),.56);
  base*=1.+grain*.39+field.r*.162+patches*.19;
  float joint=abs(fract((uv.x+uv.y*.63+sin(uv.y*.73)*.19+grain*.022)*.14)-.5);
  base*=1.-near*(.067*step(.421,joint)+.157*step(.493,joint));
  relief=.26*grain;
 }else if(paving||kind==28.){
  vec2 st=kind==28.?wall*vec2(3.9,12.):mat2(.753,-.658,.658,.753)*uv*vec2(3.9,7.8);
  st.x+=mod(floor(st.y),2.)*.5;
  if(kind==25.){
    vec2 g=mat2(.753,-.658,.658,.753)*uv*.71;
    vec2 p=vec2(fract(g.x)-.5,fract(g.y+.5*floor(g.x))+.48);
    float r=length(p)*10.;
    st=vec2(atan(p.x,p.y)*(floor(r)+.5)*.81,r);
  }
  float seam=smoothstep(.418,.505,max(abs(fract(st.x)-.5),abs(fract(st.y)-.5)));
  float paver=(hash(floor(st))-.5)*.23-seam*.278;
  base*=.98+near*paver+.18*grain+.15*field.r;
  relief=near*paver+.09*grain;
 }else if(kind==29.||kind==26.){
  float rock=texture(facets,uv*.22).r-.5;
  base*=.95+rock*1.18+grain*.21+field.r*.16;
  relief=rock*1.25;
 }else if(roof){
  float tile=texture(facets,vec2(wall.x*.33,-pos.y*.413)).g-.5;
  base*=.91+.88*tile+.18*field.r;
  relief=tile*.72;
 }else if(water){
  vec2 q=pos.xz*.052;
  relief=texture(facets,q+seconds*.006).b+.43*texture(facets,q.yx*1.8-seconds*.008).b;
  relief+=rain*.17*texture(fields,q*3.+seconds*.075).g;
  base=vec3(.064,.207,.199)+field.r*.059;
  mask=.18;rough=.145;wet=0.;
 }else if(glass){
  float room=hash(floor(vec2(wall.x*.58,pos.y*.31)));
  float blind=.5+.5*cos(wall.x*31.+field.r)*cos(pos.y*3.);
  base=mix(vec3(.077,.127,.167),base,.29)*(.71+.36*blind);
  emit=(1.-day)*step(.58,room)*vec3(1.,.615,.278)*(.32+.69*blind);
  rough=.135;relief=0.;
 }else{
  base*=1.+.112*grain+.078*field.r;
  if(kind==0.&&abs(n.y)<.22)base*=1.+.095*(texture(fields,wall*vec2(.186,.021)).r-.5);
  if(metal)rough=.31;
  if(kind==31.)emit=vec3(1.7,1.31,.76)*(1.-day);
 }
 if(tier>=2||water){
  // Surface-gradient bump mapping. Avoid modifying surveyed heights.
  vec3 a=cross(dy,n),b=cross(n,dx);
  float det=dot(dx,a);
  vec3 grad=(a*dFdx(relief)+b*dFdy(relief))/max(abs(det),.0000001);
  n=normalize(n-clamp(grad*(water?.026:leaves?.048:.014),vec3(-.52),vec3(.52)));
 }
 vec3 refl=reflect(-v,n);
 vec3 env=skyColor(refl,false);
 float fres=pow(1.-clamp(dot(v,n),0.,1.),4.);
 float nl=max(dot(n,light),0.),vis=visibility(nl);
 float direct=vis*(1.-.84*climate.w);
 vec3 sun=mix(vec3(.34,.48,.72),vec3(1.,.955,.86),day);
 sun=mix(sun,vec3(1.,.542,.21),climate.y)*(.079+.73*day);
 vec3 ambient=mix(vec3(.012,.026,.057),vec3(.38,.462,.555),day)*(.76+.24*n.y);
 ambient+=vec3(.042,.03,.021)*day*(1.-n.y);
 if(leaves)nl=.23+.56*nl+.28*max(0.,dot(-n,light));
 vec3 f0=metal?vec3(.36):vec3(.038);
 rough=mix(rough,.185,wet*.93);
 base*=1.-wet*.34;
 vec3 energy=base*base*(ambient+(1.-f0)*nl*sun*direct);
 if(tier>0)energy+=specular(n,v,light,rough,f0)*sun*direct;
 vec3 color=sqrt(max(energy,vec3(0.)));
 if(glass||water){
  float amount=glass?.34+.48*fres:.18+.76*fres;
  color=mix(color,env,amount);
  if(glass)color*=.81+.14*smoothstep(-.05,.08,refl.y);
 }else if(wet>.01){
  color=mix(color,env,wet*(.067+.435*fres));
  if(asphalt||paving)mask=.65;
 }
 vec3 pools=vec3(0.);
 for(int i=0;i<12;i++){
  if(i>=lampCount)break;
  vec3 delta=lamps[i]-pos;
  float d2=dot(delta,delta);
  if(d2>294.)continue;
  vec3 l=normalize(delta);
  float cone=smoothstep(.15,.83,l.y);
  float w=(1.-smoothstep(64.,294.,d2))*cone*44./(7.+d2);
  pools+=vec3(1.,.753,.434)*w*(max(dot(n,l),0.)*base+specular(n,v,l,rough,f0));
 }
 color+=pools*(1.-day)+emit;
 float border=min(min(pos.x,2016.-pos.x),min(pos.z,2016.-pos.z));
 float mist=max(1.-smoothstep(4.,16.,border),smoothstep(.60*span,span,dist));
 float density=.00082+rain*.003+max(climate.w-rain*.68,0.)*.021;
 mist=1.-(1.-mist)*exp(-density*dist);
 pixel=vec4(mix(color,horizon(),mist),mask);
}
