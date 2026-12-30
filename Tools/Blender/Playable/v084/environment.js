const lamps84=[];
const environment=await (async()=>{
 const frameBuffer=gl.createFramebuffer(),color=gl.createTexture(),depthMap=gl.createTexture();
 const floating=!!gl.getExtension('EXT_color_buffer_float')&&!!gl.getExtension('EXT_float_blend');
 const aniso=gl.getExtension('EXT_texture_filter_anisotropic');
 const tex=(slot,texture)=>{gl.activeTexture(gl.TEXTURE0+slot);gl.bindTexture(gl.TEXTURE_2D,texture)};
 const param=(name,value)=>gl.texParameteri(gl.TEXTURE_2D,name,value);
 const maps=[];
 for(const src of ['@terrain@','@stone@']){
  const img=new Image();img.src='data:image/jpeg;base64,'+src;await img.decode();
  const map=gl.createTexture();maps.push(map);tex(maps.length,map);
  param(gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);
 }
 let W=0,H=0,mode=-1,hdr=false,hour=15.6,weather='clear',cycle=true,clock=0,wet=0;
 let atmosphere=[1,0,0,0],angle=-1,lastSky=-1;
 const screen=(slot,texture,format,type,sample)=>{
  tex(slot,texture);
  for(const key of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])param(key,sample);
  for(const key of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])param(key,gl.CLAMP_TO_EDGE);
  gl.texImage2D(gl.TEXTURE_2D,0,format,W,H,0,slot===4?gl.DEPTH_COMPONENT:gl.RGBA,type,null);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,slot===4?gl.DEPTH_ATTACHMENT:gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,texture,0);
 };
 function resize(w,h){
  gl.bindFramebuffer(gl.FRAMEBUFFER,frameBuffer);
  if(W===w&&H===h&&mode===profile)return;
  W=w;H=h;mode=profile;hdr=profile>=3&&floating;
  if(aniso)maps.forEach((map,i)=>{
   tex(i+1,map);gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,Math.min([1,1,2,4,8][mode],gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  });
  screen(4,depthMap,gl.DEPTH_COMPONENT24,gl.UNSIGNED_INT,gl.NEAREST);
  if(hdr){
   screen(3,color,gl.RGBA16F,gl.HALF_FLOAT,gl.LINEAR);
   hdr=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
  }
  if(!hdr)screen(3,color,gl.RGBA8,gl.UNSIGNED_BYTE,gl.LINEAR);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Chyba obrazového bufferu');
  tex(0,shadow);
 }
 function controls(){
  $('hour').value=hour;$('weather').value=weather;$('cycle').checked=cycle;
  const n=Math.floor(hour*60);
  $('clock').value=[Math.floor(n/60),n%60].map(i=>String(i).padStart(2,'0')).join(':');
 }
 function set(h,w,t,r){
  hour=Number.isFinite(h)?clamp(h,0,23.99):15.6;
  weather=['clear','rain','fog','wet','cloud'].includes(w)?w:'clear';cycle=!!t;
  wet=weather==='rain'||weather==='wet'?1:Number.isFinite(r)?clamp(r,0,1):0;
  clock=0;angle=-1;controls();dirty=true;
 }
 $('weather').onchange=e=>set(hour,e.target.value,cycle,weather==='rain'?1:wet);
 $('hour').oninput=e=>set(+e.target.value,weather,cycle,wet);
 $('cycle').onchange=e=>{cycle=e.target.checked;dirty=true};
 controls();
 function tick(dt){
  clock+=dt;
  if(cycle){hour=(hour+dt/60)%24;if(Math.floor(hour*60)!==Math.floor((hour-dt/60)*60))controls()}
  if(weather!=='rain'&&weather!=='wet')wet=Math.max(0,wet-dt/75);
  if(weather==='rain'||clock-lastSky>(profile>1?.05:.22)){dirty=true;lastSky=clock}
 }
 function before(){
  const phase=(hour-6)*Math.PI/12,alt=Math.sin(phase),day=clamp(.51+alt*3.1,0,1);
  atmosphere=[day,Math.max(0,1.-Math.abs(alt-.105)*3.54),+(weather==='rain'),({clear:0,rain:.72,cloud:.66,wet:.21,fog:1})[weather]];
  const key=Math.floor(hour*24);
  if(angle===key)return;
  angle=key;
  light=unit([Math.cos(phase)*(alt<0?-1:1),.115+.92*Math.abs(alt),.42*Math.abs(alt)+.12]);
  right=unit(cross([0,1,0],light));up=cross(light,right);
  for(const p of [view,depth]){
   gl.useProgram(p);
   for(const [name,v] of Object.entries({light,lr:right,lu:up}))gl.uniform3fv(u(p,name),v);
  }
  anchor=[-500,0,-500];
 }
 function uniforms(p,w,h){
  gl.useProgram(p);
  gl.uniform4fv(u(p,'climate'),atmosphere);gl.uniform3fv(u(p,'light'),light);
  gl.uniform1i(u(p,'fields'),1);gl.uniform1i(u(p,'facets'),2);gl.uniform1i(u(p,'tier'),profile);
  gl.uniform1f(u(p,'seconds'),clock);gl.uniform1f(u(p,'moisture'),wet);
  gl.uniform1f(u(p,'breeze'),clock);
  const lens=w/h>1?1.54:1.04;
  gl.uniform2f(u(p,'lens'),lens*h/w,lens);
 }
 function background(w,h){
  uniforms(sky,w,h);
  const f=[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)],r=[Math.cos(yaw),0,Math.sin(yaw)];
  for(const [name,v] of Object.entries({aim:f,across:r,above:cross(r,f)}))gl.uniform3fv(u(sky,name),v);
 }
 function surface(w,h,a,b){
  uniforms(view,w,h);gl.uniform1i(u(view,'farDark'),5);
  const d=p=>(p[0]-a)**2+(p[2]-b)**2;
  const nearest=atmosphere[0]>.999?[]:lamps84.filter(p=>d(p)<140*140).sort((a,b)=>d(a)-d(b)).slice(0,[3,4,6,9,12][profile]);
  gl.uniform1i(u(view,'lampCount'),nearest.length);
  if(nearest.length)gl.uniform3fv(u(view,'lamps[0]'),nearest.flat());
 }
 function finish(f,r,v,lx,ly){
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.DEPTH_TEST);
  uniforms(post,W,H);gl.uniform1i(u(post,'picture'),3);gl.uniform1i(u(post,'zbuffer'),4);
  gl.uniform3f(u(post,'vertical'),r[1],v[1],f[1]);
  const dot=q=>q.reduce((x,k,i)=>x+k*light[i],0),d=dot(f);
  gl.uniform2f(u(post,'sunScreen'),d>.65&&atmosphere[0]>.2?.5+.5*lx*dot(r)/d:-2,.5+.5*ly*dot(v)/Math.max(.01,d));
  gl.drawArrays(gl.TRIANGLES,0,3);
 }
 return {before,resize,background,surface,finish,uniforms,set,tick,state:()=>({hour,weather,cycle,wet,hdr,lamps:lamps84.length,shadowSize})};
})();
