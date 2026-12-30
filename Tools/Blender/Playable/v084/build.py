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
edit("uniform vec2 projection;","uniform vec2 projection,jitter;")
edit("1.00066*d-.192,d);","1.00066*d-.192,d);gl_Position.xy+=jitter*d;")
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
        'const probePass=program(screenVS,`'+shader('probe')+'`);const sky=program(screenVS,`'+shader('sky')+'`);\nconst post=program(screenVS,`'+shader('post')+'`);\n')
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
edit(';showGate(ex',';environment.finish(f,r,vUp,lensX,lens,[ex,ey,es]);showGate(ex')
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
edit('function tree(m,x,z,h,i){',read('foliage.js')+'\nfunction tree(m,x,z,h,i){')
edit('m.box(x,y+h*.23,z,.24,h*.5,.24,0x584838)','m.box(x,y+h*.23,z,.24,h*.5,.24,0x584838,0,34);shoots84(m,x,z,h,i)')
edit('0x635043)','0x635043,0,34);shoots84(m,x,z,h,i)')
edit('if(tint.a==6.&&motion.w<.5)', 'if((tint.a==6.||tint.a==36.)&&motion.w<.5)')
edit('kind=tint.a;\n     if(motion.w>1.5)', '''kind=tint.a;
     if(motion.w==1.&&kind==0.){
       if(tint.r==211.||tint.r==239.)kind=37.;
       if(tint.r==151.)kind=38.;
     }
     if(motion.w>1.5)''')
edit('along(.5,base+.145,d,.52,.11,0x92867c)', '''along(.5,base+.145,d,.52,.11,0x92867c,35)
  along(.5,base+.412,d,.048,.155,0xaea697)
  along(.5,eave-.238,d,.059,.237,0xbab4a5)
  for(let j=.76;j<d;j+=2.31)along(j/d,eave-.156,.059,.183,.344,0x505150,32)''')
edit('along(f,h-.76,w+.22,.079,.32,0xc2bcb2)', '''along(f,h-.76,w+.22,.079,.32,0xc2bcb2)
   along(f,h-.715,w+.25,.027,.384,0x898c8b,32)
   for(const side of [-1,1])along(f+side*(w*.5-.026)/d,h,.045,1.39,.191,modern?0x515557:0xe8e5dc)''')
edit('0x414e45][seed%4])','0x414e45][seed%4],34)')
edit('.071,color)', '.071,color,kind===2?32:34)')
edit('.12,color)', '.12,color,kind===7?32:35)')
edit('kind===4?29:kind===1?7:24','kind===4?29:kind===1?7:kind===5?35:24')
edit('0x676768,yaw)','0x676768,yaw,32)')
edit('0x696768)','0x696768,32)')
edit('0x98633e,yaw)','0x98633e,yaw,34)')
edit('0x976440,yaw)','0x976440,yaw,34)')
edit('col===0xc0c0ba?32:0','col===0xc0c0ba||col===0x373a38?32:0')
edit('const materials=[22,22,23,25,26,23,27,23,0,26]','const materials=[22,39,40,25,26,23,27,23,0,41]')
from world import world
mask,crowns=world(data)
edit('@crowns@',crowns)
edit('@mask@',mask)
if not all((folder/(k+'.jpg')).exists() for k in ['terrain','stone']):
    from materials import generate
    generate(folder)
for k in ['terrain','stone']:edit('@'+k+'@',b64encode((folder/(k+'.jpg')).read_bytes()).decode())
edit('@grid@',grid)
edit('@spec@',data)
output=review/'Strancice_V084.html'
output.write_text(html)
print(output,output.stat().st_size)
