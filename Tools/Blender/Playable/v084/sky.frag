in vec2 uv;
uniform vec2 lens;
uniform vec3 aim,across,above;
out vec4 pixel;
void main(){
 vec2 p=(uv*2.-1.)/lens;
 pixel=vec4(skyColor(normalize(aim+across*p.x+above*p.y),true),1.);
}
