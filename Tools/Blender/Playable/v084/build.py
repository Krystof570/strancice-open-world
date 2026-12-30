"""Compose the offline edition using V083 as the unchanged map and simulation."""
from pathlib import Path
from base64 import b64encode
import subprocess,sys

here=Path(__file__).resolve().parent
def read(name):return (here/name).read_text()
review=Path('Saved/Review')
source=review/'Strancice_V083.html'
if not source.exists():subprocess.run([sys.executable,here.parent/'v083/build.py'],check=True)
raw=source.read_text()
before,rest=raw.split('const spec=',1)
data,rest=rest.split(';',1)
rest,tail=rest.split('const grid=await unzip("',1)
grid,tail=tail.split('"',1)
html=before+'const spec=@spec@;'+rest+'const grid=await unzip("@grid@"'+tail
def edit(a,b):
    global html
    assert a in html,a
    html=html.replace(a,b)
def section(a,b,text):
    global html
    start=html.index(a)
    html=html[:start]+text+html[html.index(b,start):]

edit('0.8.3','0.8.4')
edit('value="1" selected>Low','value="1">Low')
edit('value="2">Medium','value="2" selected>Medium')
edit('value="3">High</option>','value="3">High</option><option value="4">Ultra</option>')
edit('<label>Automaticky',read('weather.html')+'<label>Automaticky')
edit("powerPreference:'low-power'","powerPreference:'high-performance'")
edit('antialias:true','antialias:false')
edit('lastShadow=0,profile=1','lastShadow=0,profile=2')
edit("jump(0);quality(1);","jump(0);quality(2);")
edit('[50,70,112,154],widths=[576,752,1152,1580]','[50,70,112,154,222],widths=[576,752,1152,1920,3840]')
for a,b in [('7,15,42,70',115),('2,3,5,8',8),('2,3,4,6',6)]:
    edit('['+a+'][profile]','['+a+','+str(b)+'][profile]')
edit('saved.profile>3','saved.profile>4')
edit('{version:1,car','{version:1,sky84:environment.state(),car')
edit('quality(saved.profile)','''quality(saved.profile)
       if(saved.sky84){const o=saved.sky84;environment.set(o.hour,o.weather,o.cycle,o.wet)}''')
edit('const light=unit','let light=unit')
edit('vec3 p=world(),dir=p-eye;', '''vec3 p=world();
     if(tint.a==6.&&motion.w<.5)p.xz+=vec2(.064,.037)*sin(breeze*1.61+p.x*.72+p.y*1.7+p.z*.55);
     vec3 dir=p-eye;''')
edit('uniform vec3 eye,forward,right,up;','uniform vec3 eye,forward,right,up;uniform float breeze;')
edit("gl_Position=vec4(shade(world()),1.);}',","gl_Position=vec4(shade(world())*extent,1.);}',")
edit("common+'void main()","common+'uniform vec3 extent;void main()")
screen="""const screenVS=`out vec2 uv;
 void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,1.,1.);}`;
"""
def shader(name):return read('climate.glsl')+read(name+'.frag')
section('   in vec3 pos,rgb,sm;', ' const target=gl.createFramebuffer()',shader('scene')+'`);\n'+screen+
        'const sky=program(screenVS,`'+shader('sky')+'`);\nconst post=program(screenVS,`'+shader('post')+'`);\n')
edit('let eco=false,shadowSize;','''let eco=false,shadowSize,shadowMode;
 const farTarget=gl.createFramebuffer(),farMap=gl.createTexture();
 gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,farMap);
 gl.bindFramebuffer(gl.FRAMEBUFFER,farTarget);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,farMap,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 for(const [key,val]of [[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,key,val);''')
edit('shadowSize=eco?1024:2048;', '''shadowMode=profile;
   shadowSize=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),[768,1024,1536,2048,4096][profile]);
   gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,farMap);
   const side=profile<3?1:shadowSize/2;
   gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,side,side,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
   gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,shadow);''')
edit('if(eco===enabled)return;', 'if(eco===enabled&&shadowMode===profile)return;')
edit(' function cast(){',read('environment.js')+'\n function cast(far=false){')
edit('   anchor=[x,height(x,s),s];','''   if(!far&&profile>=3)cast(true);
   const size=far?shadowSize/2:shadowSize;
   anchor=[x,height(x,s),s];''')
edit('gl.bindFramebuffer(gl.FRAMEBUFFER,target);\n   gl.viewport(0,0,shadowSize,shadowSize);','gl.bindFramebuffer(gl.FRAMEBUFFER,far?farTarget:target);\n   gl.viewport(0,0,size,size);')
edit("gl.useProgram(depth);gl.uniform3fv", "gl.useProgram(depth);gl.uniform3f(u(depth,'extent'),far?.38:1,far?.38:1,far?.55:1);gl.uniform3fv")
edit('<132+radius)renderTile(start);','<(far?295:132)+radius)renderTile(start);')
edit('renderLand(105);renderCentre(105);','renderLand(far?250:105);renderCentre(far?250:105);')
edit('stream(span);streamLand(span)','environment.before();stream(span);streamLand(span)')
edit('gl.viewport(0,0,w,h);gl.clear','environment.resize(w,h);gl.viewport(0,0,w,h);gl.clear')
edit("gl.useProgram(sky);gl.uniform1f(u(sky,'tilt'),pitch);",'environment.background(w,h);')
edit("gl.uniform1i(u(view,'eco'),Number(eco));",'environment.surface(w,h,ex,es);')
edit(';showGate(ex',';environment.finish(f,r,vUp,lensX,lens);showGate(ex')
edit('return}monitor(now);','return}environment.tick(dt);monitor(now);')
edit('window.playStats={id,','window.playStats={id,environment:environment.state(),')
edit('0xffe6aa)','0xffe6aa,0,31);lamps84.push([a,y+2.74,z])')
edit('0xffefbf)','0xffefbf,31);lamps84.push([x+1.09*Math.cos(yaw),y+5.51,z+1.09*Math.sin(yaw)])')
edit('band(a,y,b,y,col)','band(a,y,b,y,col,col===0xc0c0ba?32:0)')
edit('0x695447:0xa9a292,yaw)','0x695447:0xa9a292,yaw,0,33)')
edit('const train=await',read('details.js')+'\nconst train=await')
edit(' in vec3 rgb,world,local;',read('climate.glsl')+'\n in vec3 rgb,world,local;')
section('  float light=.76+.29*','let gateMesh',read('train.frag')+chr(96)+')\n')
edit('gl.useProgram(shader)\n const loc=', 'environment.uniforms(shader,canvas.width,canvas.height)\n const loc=')
folder=review/'materials84'
if not all((folder/(k+'.jpg')).exists() for k in ['terrain','stone']):
    from materials import generate
    generate(folder)
for k in ['terrain','stone']:edit('@'+k+'@',b64encode((folder/(k+'.jpg')).read_bytes()).decode())
edit('@grid@',grid)
edit('@spec@',data)
output=review/'Strancice_V084.html'
output.write_text(html)
print(output,output.stat().st_size)
