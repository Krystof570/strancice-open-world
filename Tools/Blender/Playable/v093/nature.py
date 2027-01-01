from pathlib import Path
import json
HERE=Path(__file__).parent

def apply(spec,page):
    spec['green93']=json.loads((HERE/'green.json').read_text())
    def edit(old,new):
        nonlocal page
        assert page.count(old)==1,old
        page=page.replace(old,new)
    hook='function tileObjects(m,tile,a,b,near){'
    edit(hook,(HERE/'garden.js').read_text()+'\n'+hook+'\n garden93(m,tile,near)')
    edit('m.box(x,y+.22*h,z,.031*h,.48*h,.031*h,0x635043,0,34);shoots84', 'limbs93(m,x,y,z,h,i);shoots84')
    edit('m.box(x,y+h*.23,z,.24,h*.5,.24,0x584838,0,34);shoots84','limbs93(m,x,y,z,h,i);shoots84')
    edit('if((tint.a==6.||tint.a==36.)&&motion.w<.5)p.xz+=vec2(.064,.037)*sin(breeze*1.61+p.x*.72+p.y*1.7+p.z*.55);','''if((tint.a==6.||tint.a==36.||tint.a==55.)&&motion.w<.5){
       float gust=sin(breeze*1.27+dot(p.xz,vec2(.21,.31)));
       float shake=sin(3.21*breeze+.74*p.x+1.6*p.z+2.3*p.y);
       p.xz+=vec2(.067,.038)*(gust+.36*shake)*(tint.a==55.?.45:tint.a==36.?1.25:.84);
     }''')
    edit(' }else if(kind==34.||kind==24.){',''' }else if(kind==54.){
  vec2 bark=wall*vec2(1.72,.135);
  float knot=texture(fields,wall*.45).r;
  float ridge=texture(fields,bark+vec2(.074*knot,0.)).b-.5;
  float crack=1.-smoothstep(.015,.149,abs(ridge-.08));
  base*=.98+.50*ridge-.27*crack*near+.27*patches;
  rough=.91;relief=near*(.48*ridge-.23*crack);
 }else if(kind==55.){
  base*=1.08+field.r*.5;rough=.82;
 }else if(kind==34.||kind==24.){''')
    edit('  relief=leaf.r+tufts+.4*leaf.b;', '''  float translucency=pow(max(0.,dot(-v,light)),3.);
  base*=.91+.26*smoothstep(-.4,.4,leaf.g)+.12*n.y;
  emit+=vec3(.09,.125,.027)*day*translucency*(1.-climate.w);
  rough=.79;relief=leaf.r+tufts+.4*leaf.b;''')
    edit('  relief=.26*grain;', '''  if(tier>=2&&dist<34.){
   vec2 q=uv*.38;
   if(tier>=3&&v.y>.09&&dist<11.){
    vec2 shift=v.xz*.00034/max(.28,v.y);
    float h=1.;
    for(int i=0;i<7;i++){
     if(textureLod(facets,q,0.).g>h)break;
     h-=.143;q-=shift;
    }
   }
   vec3 grains=texture(facets,q).rgb-.5;
   float fade=1.-smoothstep(8.,34.,dist);
   float binder=smoothstep(-.29,.19,patches+field.r*.55);
   base*=1.+fade*(.41*grains.g+.18*grains.b-.14*binder);
   relief+=fade*(.33*grains.g+.14*grains.r);
   rough=.82+.17*grains.g-.13*binder;
   wet*=.76+.24*binder;
  }
  relief+=.26*grain;''')
    edit('  if(kind==36.&&leaf.r+tufts+.68*leaf.b<.025)discard;', '''  if(tier>=2){
   vec3 N=abs(normalize(cross(dx,dy)));
   vec2 st=N.y>max(N.x,N.z)?pos.xz:(N.x>N.z?pos.zy:pos.xy);
   leaf=mix(leaf,texture(fields,st*.32).rgb-.5,.82);
   tufts=texture(fields,st*.81).b-.5;
   if(kind==6.&&leaf.r+.53*tufts+.36*leaf.b<-.218)discard;
  }
  if(kind==36.&&leaf.r+tufts+.68*leaf.b<-.026)discard;''')
    return page
