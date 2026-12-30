  vec3 ray=normalize(delta);
  float daylight=climate.x,gloss=pow(1.-clamp(abs(dot(normal,ray)),0.,1.),4.);
  vec3 reflected=skyColor(reflect(-ray,normal),false);
  float nl=max(0.,dot(normal,light));
  vec3 col=rgb*((.67+.12*normal.y+.38*nl*(1.-climate.w))*(.32+.68*daylight));
  if(skin<.5)col=mix(col,rgb,.52);
  if(skin>0.){
    float highlight=pow(max(0.,dot(normal,normalize(light+ray))),72.);
    col=mix(col,reflected,.048+.19*gloss)+highlight*.53*daylight;
    col*=.97+.052*texture(fields,vec2(local.x,local.y)*.17).g;
  }
  if(kind==6.)col=rgb*(1.37-.37*daylight);
  if(kind==2.)col=lit>0.?vec3(2.,1.95,1.46):vec3(.21,.23,.22);
  if(kind==3.)col=lit<0.?vec3(1.7,.08,.025):vec3(.26,.06,.04);
  if(glass)col=mix(vec3(.087,.174,.21),reflected,.35+.55*gloss);
  float fog=1.-(1.-smoothstep(.66*span,span+8.,d))*exp(-d*(.00082+.003*climate.z+.021*max(0.,climate.w-.68*climate.z)));
  pixel=vec4(mix(col,horizon(),fog),glass?.42:1.);
 }
