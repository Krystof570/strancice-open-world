in vec2 uv;
out vec4 col;
void main(){
 float a=(uv.x-.5)*6.2831853,b=(uv.y-.5)*3.14159265;
 vec3 dir=vec3(sin(a)*cos(b),sin(b),cos(a)*cos(b));
 vec3 sky=skyColor(dir,true);
 vec3 ground=horizon()*vec3(.39,.42,.29);
 col=vec4(mix(ground,sky,smoothstep(-.21,.025,dir.y)),1.);
}
