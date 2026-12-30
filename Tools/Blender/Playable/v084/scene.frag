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
uniform sampler2D landMask,radiance;
vec3 probeColor(vec3 ray,float lod){
 vec2 st=vec2(atan(ray.x,ray.z)*.15915494,asin(clamp(ray.y,-1.,1.))*.31830989)+.5;
 return textureLod(radiance,st,lod).rgb;
}
uniform vec4 headlights;
// Bilinear blend between independently translated, overlapping metre-space patches.
vec3 tiled(vec2 q){
 vec2 a=floor(q),p=smoothstep(vec2(.0),vec2(1.),fract(q));
 vec2 dx=dFdx(q),dy=dFdy(q);
 vec3 col=vec3(0.);
 for(int i=0;i<4;i++){
   vec2 offset=vec2(i&1,i>>1);
   vec2 seed=a+offset;
   vec2 weight=mix(1.-p,p,offset);
   col+=textureGrad(fields,q+vec2(hash(seed),hash(seed+14.)),dx,dy).rgb*weight.x*weight.y;
 }
 return col;
}
float ballast(vec2 uv,vec3 look){
 vec2 q=uv*.22;
 if(tier>=3&&look.y>.075&&length(pos-eye)<14.){
  float h=1.;vec2 stepUV=look.xz*.00072/max(.25,look.y);
  for(int i=0;i<8;i++){
   if(textureLod(facets,q,0.).r>=h)break;
   q-=stepUV;h-=.125;
  }
 }
 return texture(facets,q).r-.5;
}
float decals(vec2 xy){
 // Service cover with recessed rings and anti-slip ridges.
 vec2 p=mod(xy+9.,18.)-9.;
 float r=length(p);
 float grooves=step(.51,fract((p.x+p.y)*31.));
 float iron=.74-.35*step(.274,r)+.077*grooves+.108*step(.223,r);
 return mix(iron,1.,smoothstep(.306,.322,r));
}

void main(){
 vec3 dx=dFdx(pos),dy=dFdy(pos),n=normalize(cross(dx,dy));
 vec3 v=normalize(eye-pos),base=rgb;
 float dist=length(pos-eye),day=climate.x,rain=climate.z;
 float near=1.-smoothstep(15.,60.,dist);
 bool grass=kind==1.,leaves=kind==6.||kind==36.,glass=kind==2.||kind==7.,water=kind==3.;
 bool asphalt=kind==22.||kind==4.||kind==39.,paving=kind==23.||kind==5.||kind==25.;
 bool roof=kind==0.&&n.y>.47&&n.y<.985&&rgb.r>rgb.b*1.12;
 bool plaster=kind==42.,tileRoof=kind==43.,sheetRoof=kind==44.;
 bool brick=kind==45.,concrete=kind==46.,coated=kind==47.;
 bool architecture=kind>=42.&&kind<=47.;
 bool metal=kind==32.||kind==30.;
 vec3 geo=texture(landMask,(pos.xz+.5)/2048.).rgb;
 vec2 wall=vec2(abs(n.z)>abs(n.x)?pos.x:pos.z,pos.y);
 vec2 uv=abs(n.y)>.54?pos.xz:wall;
 vec3 field=texture(fields,uv*.104).rgb-.5;
 if(tier>=3){
  vec3 w=pow(abs(n),vec3(4.));w/=max(.001,w.x+w.y+w.z);
  field=mix(field,w.x*texture(fields,pos.zy*.104).rgb+w.y*texture(fields,pos.xz*.104).rgb+w.z*texture(fields,pos.xy*.104).rgb-.5,.55);
  field=mix(field,tiled(uv*.083)-.5,.4);
 }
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
  base*=1.-geo.g*.4;
  base=mix(base,vec3(.54,.51,.245)*(.89+.41*field.r+.27*field.g+.079*sin(pos.x*8.+pos.z*2.7)),geo.b*.78);
  relief=field.b*.55;
 }else if(leaves){
  vec2 leafUV=vec2(pos.x+.71*pos.z,pos.y-.59*pos.z);
  vec3 leaf=texture(fields,leafUV*.29).rgb-.5;
  float tufts=texture(fields,leafUV*.88).r-.5;
  if(kind==36.&&leaf.r+tufts+.68*leaf.b<.025)discard;
  if(leaf.r+.54*tufts+.51*leaf.b<-.36-.28*abs(dot(n,v))&&tier>0)discard;
  base=mix(base,vec3(.285,.404,.164),.32)*(.95+leaf.r*.86+1.02*tufts+.57*leaf.b);
  relief=leaf.r+tufts+.4*leaf.b;
 }else if(asphalt){
  base=mix(base,kind==39.?vec3(.217,.233,.251):vec3(.293,.307,.324),.56);
  float old=smoothstep(-.26,.15,patches);
  vec2 crack=texture(fields,uv*.033).rg;
  float fissure=1.-smoothstep(.006,.022,abs(sin(uv.x*1.72+uv.y*.8+crack.x*2.+field.r*.39)));
  base*=1.-.39*fissure*old*near*smoothstep(.57,.74,crack.y);
  if(kind==22.)base*=mix(1.,decals(pos.xz),near);
  base*=1.-.125*smoothstep(.25,.29,field.r+patches*.68);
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
  float rock=ballast(uv,v);
  base*=.95+rock*1.18+grain*.21+field.r*.16;
  relief=rock*1.25;
 }else if(kind==34.||kind==24.){
  float wood=texture(fields,wall*vec2(.81,.057)).r-.5;
  float streak=.36*wood+.07*sin(164.*wall.x+wood*18.);
  base*=1.+streak*near+.18*field.r;relief=wood*.6;
 }else if(kind==35.||kind==40.||kind==33.||kind==41.||kind==27.){
  float speck=texture(facets,uv*.29).r-.5;
  base*=.98+.26*grain+field.r*.27+speck*(kind==41.?.72:.22);
  if(kind==35.)base*=1.-.18*step(.947,fract(pos.y*3.1));
  if(kind==33.)base*=.94+.34*patches;
  relief=.23*speck;
 }else if(architecture){
  // The world position is measured in metres. Derivatives fade patterns
  // once the projected joint becomes too narrow to sample reliably.
  vec2 fw=max(fwidth(uv),vec2(.0001));
  float surface=texture(facets,uv*.42).r-.5;
  float fine=texture(fields,uv*1.73).g-.5;
  float wear=smoothstep(.02,.36,patches+.37*field.r);
  if(plaster){
   rough=.82;
   base*=.98+.11*field.r+.13*surface-.065*wear;
   relief=.15*surface+.078*fine;
  }else if(tileRoof||brick){
   vec2 tiles=uv*(tileRoof?vec2(4.05,3.55):vec2(4.,12.8));
   tiles.x+=mod(floor(tiles.y),2.)*.5;
   vec2 gap=abs(fract(tiles)-.5);
   float aa=clamp(max(fwidth(tiles.x),fwidth(tiles.y))*.65,.014,.15);
   float grid=smoothstep(.455-aa,.455+aa,max(gap.x,gap.y))*(1.-smoothstep(.15,.55,max(fwidth(tiles.x),fwidth(tiles.y))));
   float variation=hash(floor(tiles))-.5;
   base*=1.+.14*surface+.13*variation*near-(tileRoof?.28:.34)*grid*near;
   relief=(tileRoof?.24:.12)*surface-.34*grid*near;
   rough=tileRoof?.66:.83;
  }else if(sheetRoof){
   float repeat=fract((abs(n.z)>abs(n.x)?pos.x:pos.z)/.61);
   float aa=clamp(max(fw.x,fw.y)*.65,.011,.14);
   float seam=smoothstep(.016+aa,.026+aa,min(repeat,1.-repeat));
   base*=.95+.075*surface+.13*near*seam;
   relief=.065*surface-.14*seam*near;
   rough=.43;
  }else if(coated){
   base*=.98+.069*surface+.044*grain;
   relief=.03*surface;
   rough=.47;
  }else if(concrete){
   base*=.91+.22*surface+.11*field.b+.12*grain;
   relief=.21*surface+.091*fine;
   rough=.79;
  }
  float exposure=smoothstep(.06,.68,n.y);
  float sheeting=(sheetRoof||coated)?.5:.26;
  wet=max(wet,moisture*(tileRoof||sheetRoof?.72:.38)*(exposure+sheeting*(1.-exposure))*(.62+.31*field.r));
 }else if(roof){
  float tile=texture(facets,vec2(wall.x*.33,-pos.y*.413)).g-.5;
  base*=.91+.88*tile+.18*field.r;
  relief=tile*.72;
 }else if(water){
  vec2 q=pos.xz*.052;
  relief=texture(facets,q+seconds*.006).b+.43*texture(facets,q.yx*1.8-seconds*.008).b;
  relief+=rain*.17*texture(fields,q*3.+seconds*.075).g;
  base=mix(vec3(.228,.317,.196),vec3(.048,.182,.183),smoothstep(.0,.85,geo.r))+field.r*.059;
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
  if(kind==37.)emit=vec3(1.7,1.53,1.21)*(1.-day);
  if(kind==38.)emit=vec3(1.,.04,.01)*(1.-day);
  if(kind==0.&&n.y>.46&&n.y<.979&&rgb.r<rgb.b*1.12){
   float seam=smoothstep(.42,.49,abs(fract(wall.x*1.74)-.5));
   base*=1.-.18*seam*near;rough=.43;
  }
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
 vec3 env=tier>=2?probeColor(refl,rough*3.4):skyColor(refl,false);
 float fres=pow(1.-clamp(dot(v,n),0.,1.),4.);
 float nl=max(dot(n,light),0.),vis=visibility(nl);
 float direct=vis*(1.-.84*climate.w);
 vec3 sun=mix(vec3(.34,.48,.72),vec3(1.,.955,.86),day);
 sun=mix(sun,vec3(1.,.542,.21),climate.y)*(.079+.73*day);
 vec3 ambient=mix(vec3(.012,.026,.057),vec3(.38,.462,.555),day)*(.76+.24*n.y);
 if(tier>=2)ambient=mix(ambient,probeColor(n,5.6)*(.11+.83*day),.18);
 ambient+=vec3(.042,.03,.021)*day*(1.-n.y);
 if(leaves)nl=.23+.56*nl+.28*max(0.,dot(-n,light));
 vec3 f0=metal?vec3(.36):vec3(.038);
 rough=mix(rough,.185,wet*.93);
 base*=1.-wet*.34;
 rough=clamp(rough+.142*grain,.097,.96);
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
 vec2 rel=pos.xz-headlights.xy;
 float along=dot(rel,headlights.zw);
 float side=dot(rel,vec2(headlights.w,-headlights.z));
 float cone=(1.-smoothstep(.12,.42,abs(side)/(max(along,0.)+1.)))*smoothstep(1.6,3.,along)*(1.-smoothstep(5.,29.,along));
 pools+=base*vec3(1.3,1.24,1.14)*cone;
 color+=pools*(1.-day)+emit;
 float border=min(min(pos.x,2016.-pos.x),min(pos.z,2016.-pos.z));
 float mist=max(1.-smoothstep(4.,16.,border),smoothstep(.60*span,span,dist));
 float density=.00082+rain*.003+step(.95,climate.w)*.009;
 float h=(pos.y-eye.y)*.044;
 float depthFactor=abs(h)>.01?(1.-exp(-h))/h:1.;
 density*=mix(1.,clamp(depthFactor,.43,2.1),climate.w)*(1.-.39*step(.95,climate.w)*max(0.,v.y));
 mist=1.-(1.-mist)*exp(-density*dist);
 pixel=vec4(mix(color,horizon(),mist),mask);
}
