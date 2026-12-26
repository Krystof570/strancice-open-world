'use strict';
const $=id=>document.getElementById(id);
const spec=/*SCENE*/null;
const places=[
 ['Náměstí Emila Kolbena',928.5,972.2,963.6,996.2,0.07],
 ['Podloubí',925,977,939,963,.10],
 ['Nádraží',888.8,909.4,880.9,897.6,.15],
 ['Sokolská',864.7,904,881,897,.12],
 ['Škola od Revoluční',688.16,1108.85,694.9,1121.8,.035],
 ['Tělocvična',729.54,1105.9,716,1119.25,.17],
 ['Pivovarská',720.31,1100.04,736,1124,-.01],
 ['Pivovarský rybník',828,1163,813,1127,-.04],
 ['Revoluční',826,999.4,793,983,.07],
 ['Výlohy na náměstí',943.7,976.8,937,987,.065]
];
const extraPlaces=[
 ['Krytá lávka',906.5,881.05,923.3157,859.2341,0,-7.55],
 ['Nástupiště 1',945,875.1,914,873,.07],
 ['Dvůr u pošty',907.1,916.97,914.7,918.4,0],
 ['Obecní průchod',923.45,926.95,915,918.5,0],
 ['Náves',891,1006,893,1015,-.05],
 ['Dětské hřiště',980.4,778.9,972.5,768.3,-.08],
 ['Za kolejemi',881.4,850.7,868,817,-.54,null,39]
];
if(spec.photo)places.push(...extraPlaces);
const canvas=$('scene'),keys=new Set(),clamp=(x,l,h)=>Math.max(l,Math.min(x,h));
const unit=p=>{let l=Math.hypot(...p);return p.map(v=>v/l)};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
async function unzip(data){
 const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
function message(text){
 $('msg').textContent=text;$('msg').style.display='block';
 clearTimeout(message.timer);message.timer=setTimeout(()=>$('msg').style.display='none',1900)
}
async function start(){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false,powerPreference:'low-power'});
 if(!gl)throw Error('Pro 3D prohlídku je potřeba WebGL 2. Zkus aktuální Chrome nebo Edge, případně otevři galerii 14 pohledů.');
 const [geo,grid]=await Promise.all([unzip('__GEOMETRY__'),unzip('__GRID__')]);
 const W=853,north=spec.north??804,H=(1216-north)*2+1,heights=new Int16Array(grid,0,W*H),block=new Uint8Array(grid,W*H*2);
 const mask=spec.barrier_grid;
 if(geo.byteLength!==spec.triangles*30||block.length!==mask.width*mask.height)throw Error('Model není kompletní.');
 const obstacle=(x,s)=>block[Math.round((s-north)*mask.per_m)*mask.width+Math.round((x-630)*mask.per_m)];
 const cell=(x,s)=>Math.round((s-north)*2)*W+Math.round((x-630)*2);
 function height(x,s){
   let u=(x-630)*2,v=(s-north)*2,a=Math.floor(u),b=Math.floor(v),i=b*W+a;
   u-=a;v-=b;
   return ((1-v)*((1-u)*heights[i]+u*heights[i+1])+v*((1-u)*heights[i+W]+u*heights[i+W+1]))*.001;
 }
 function program(vs,fs){
   const p=gl.createProgram();
   for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
     const sh=gl.createShader(type);
     gl.shaderSource(sh,'#version 300 es\nprecision highp float;\n'+src);gl.compileShader(sh);
     if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
     gl.attachShader(p,sh)
   }
   gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
   return p;
 }
 const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.bufferData(gl.ARRAY_BUFFER,geo,gl.STATIC_DRAW);
 gl.vertexAttribPointer(0,3,gl.UNSIGNED_SHORT,false,10,0);gl.enableVertexAttribArray(0);
 gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,10,6);gl.enableVertexAttribArray(1);
 const light=unit([-.54,.93,-.33]),right=unit(cross([0,1,0],light)),up=cross(light,right);
 const common=`
   layout(location=0) in vec3 point;
   uniform vec3 light,lr,lu,anchor;
   vec3 world(){return point/vec3(128.,512.,128.)+vec3(600.,-45.,${spec.bias??770}.);}
   vec3 shade(vec3 p){
     vec3 rel=p-anchor;
     return vec3(dot(rel,lr)/92.,dot(rel,lu)/92.,-dot(rel,light)/165.);
   }`;
 const depth=program(common+'void main(){gl_Position=vec4(shade(world()),1.);}', 'void main(){}');
 const view=program(common+`
   layout(location=1) in vec4 tint;
   uniform vec3 eye,forward,right,up;
   uniform vec2 projection;
   out vec3 pos,rgb,sm;
   flat out float kind;
   void main(){
     vec3 p=world(),dir=p-eye;
     float d=dot(dir,forward);
     gl_Position=vec4(vec2(dot(dir,right),dot(dir,up))*projection,1.00066*d-.192,d);
     rgb=tint.rgb/255.;kind=tint.a;pos=p;sm=shade(p)*.5+.5;
   }`,`
   in vec3 pos,rgb,sm;
   flat in float kind;
   uniform vec3 light,eye;
   uniform highp sampler2DShadow dark;
   uniform float span;
   uniform bool eco;
   out vec4 pixel;
   float random(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
   float sampleLight(float dotL){
     if(any(greaterThan(abs(sm.xy-.5),vec2(.497))))return 1.;
     float bias=(.009+.021*(1.-dotL))/330.;
     if(eco)return mix(texture(dark,vec3(sm.xy,sm.z-1.85*bias)),1.,smoothstep(.41,.498,max(abs(sm.x-.5),abs(sm.y-.5))));
     float s=0.;
     for(int i=0;i<4;i++){
       vec2 q=vec2(float(i%2)-.5,float(i/2)-.5)/2048.;
       s+=texture(dark,vec3(sm.xy+q,sm.z-bias));
     }
     return mix(s*.25,1.,smoothstep(.41,.498,max(abs(sm.x-.5),abs(sm.y-.5))));
   }
   void main(){
     vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
     float sun=max(0.,dot(n,light));
     vec3 base=rgb;
     float grain=random(floor(pos.xz*32.+vec2(pos.y*47.,pos.y*19.)))-.5;
     float dist=length(pos-eye);
     if(!eco && kind==5. && dist<16.){
       vec2 q=pos.xz*vec2(4.,8.);q.x+=.5*mod(floor(q.y),2.);
       vec2 edge=min(fract(q),1.-fract(q));
       base*=1.-.135*(1.-smoothstep(.0,.053,min(edge.x,edge.y)))*(1.-smoothstep(4.,16.,dist));
     }
     if(kind==7. && mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),3.)!=0.)discard;
     if(kind==2.)base=mix(base,vec3(.69,.80,.85),.09+.35*pow(1.-abs(dot(n,normalize(eye-pos))),2.));
     if(kind==3.){
       float edge=1.-abs(normalize(eye-pos).y);
       float ripple=sin(pos.z*13.+sin(pos.x*3.1))*.026+sin(pos.x*4.+.3*pos.z)*.029;
       base=mix(vec3(.13,.31,.33),vec3(.55,.74,.83),clamp(pow(edge,4.)*.83+ripple+grain*.057,0.,1.));
     }
     if(kind==4.)base=mix(base,vec3(.32,.33,.34),.28);
     if(kind==1.)base=mix(base,vec3(.40,.51,.245),.18);
     float occlusion=sampleLight(sun);
     vec3 illum=vec3(.645,.684,.739)+.098*n.y+sun*occlusion*vec3(.486,.439,.36);
     if(kind==6.){
       float foliage=random(floor(pos.xz*7.+pos.y*13.));
       base*=.87+.28*foliage;
       illum+=.07;
     }
     base*=illum+grain*(kind==1.?.10:.046)*(1.-smoothstep(8.,45.,dist));
     vec3 mist=vec3(.816,.878,.902);
     // Fade the bounded terrain into sky before the last row of terrain triangles.
     float border=min(min(pos.x-630.,1056.-pos.x),min(pos.z-${north}.,1216.-pos.z));
     float fog=max(1.-smoothstep(4.,16.,border),smoothstep(span*.22,span,dist)*.94);
     pixel=vec4(mix(base,mist,fog),1.);
   }`);
 const sky=program(`
    out float y;
    void main(){vec2 q=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2))*2.-1.;y=q.y;gl_Position=vec4(q,1.,1.);}`,
   `in float y;uniform float tilt;out vec4 col;
    void main(){col=vec4(mix(vec3(.816,.878,.902),vec3(.34,.61,.81),smoothstep(.0,1.4,y+1.6*tilt)),1.);}`);
 const target=gl.createFramebuffer(),shadow=gl.createTexture();
 gl.bindTexture(gl.TEXTURE_2D,shadow);
 for(const [key,val]of [[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,key,val);
 gl.bindFramebuffer(gl.FRAMEBUFFER,target);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadow,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 let eco=false,shadowSize;
 function resizeShadow(){
   shadowSize=eco?1024:2048;
   gl.bindFramebuffer(gl.FRAMEBUFFER,target);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,shadowSize,shadowSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Zařízení nepodporuje stínovou mapu.');
   gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 }
 resizeShadow();
 const locations=new Map();
 function u(program,name){
   if(!locations.has(program))locations.set(program,new Map());
   const uniforms=locations.get(program);
   if(!uniforms.has(name))uniforms.set(name,gl.getUniformLocation(program,name));
   return uniforms.get(name);
 }
 for(let p of [view,depth]){
   gl.useProgram(p);
   for(let [name,v]of Object.entries({light,lr:right,lu:up}))gl.uniform3fv(u(p,name),v);
 }
 let x=0,s=0,yaw=0,pitch=0,flight=0,id=0,anchor=[-1,0,-1],dirty=true;
 let sticks=[0,0],hold=false,time=0;
 const mapDialog=$('map-dialog'),destination=$('destination'),trip=$('trip');
 const saveKey=spec.photo?'strancice-walk-v076-save':'strancice-walk-v075-save';
 let waypoint=null,mapBackground;
 function paintMap(){
   const map=$('map-view'),ctx=map.getContext('2d');
   if(!mapBackground){
     mapBackground=ctx.createImageData(map.width,map.height);
     for(let row=0;row<map.height;row++){
       for(let col=0;col<map.width;col++){
         const a=630+col,b=north+row,i=(row*map.width+col)*4;
         const inside=a>641&&a<1045&&b>north+12&&b<1204;
         const shade=inside&&!obstacle(a,b)?clamp(Math.round(112+height(a,b)*1.5),82,158):43;
         mapBackground.data.set([shade-23,shade,shade-12,255],i);
       }
     }
   }
   ctx.putImageData(mapBackground,0,0);
   function marker(a,b,color,radius){
     ctx.fillStyle=color;
     ctx.beginPath();
     ctx.arc(a-630,b-north,radius,0,Math.PI*2);
     ctx.fill();
   }
   const goal=places[waypoint];
   places.forEach(([,a,b])=>marker(a,b,'#f3f5e5',2));
   if(goal)marker(goal[1],goal[2],'#ffc85e',6);
   ctx.save();
   ctx.translate(x-630,s-north);
   ctx.rotate(yaw);
   ctx.fillStyle='#d6fb8b';
   ctx.strokeStyle='#182b24';
   ctx.beginPath();
   ctx.moveTo(0,-10);
   ctx.lineTo(6,5);
   ctx.lineTo(0,2);
   ctx.lineTo(-6,5);
   ctx.closePath();
   ctx.fill();
   ctx.stroke();
   ctx.restore();
   map.setAttribute('aria-label','Mapa centra Strančic. Cíl: '+(goal?goal[0]:'nevybrán'));
 }
 function updateTrip(){
   const goal=places[waypoint];
   trip.hidden=!goal;
   const distance=goal?Math.hypot(goal[1]-x,goal[2]-s):0;
   const label=goal?goal[0]+' · '+(!flight&&distance<=5?'v cíli':Math.round(distance)+' m vzdušnou čarou'):'';
   if(trip.textContent!==label)trip.textContent=label;
 }
 function showMap(){
   reset();
   $('save-status').textContent='';
   paintMap();
   mapDialog.showModal();
 }
 function validIndex(i){return Number.isInteger(i)&&i>=0&&i<places.length}
 function saveWalk(){
   if(flight){
     $('save-status').textContent='Před uložením se vrať na zem.';
     return;
   }
   try{
     localStorage.setItem(saveKey,JSON.stringify({version:1,deck,x,s,yaw,pitch,id,waypoint,eco}));
     $('save-status').textContent='Procházka uložena v tomto prohlížeči.';
   }catch{
     $('save-status').textContent='Prohlížeč místní uložení nepovolil.';
   }
 }
 function loadWalk(){
   const status=$('save-status');
   let saved;
   try{saved=JSON.parse(localStorage.getItem(saveKey))}
   catch{
     status.textContent='Uloženou procházku nelze přečíst.';
     return;
   }
   if(!saved){
     status.textContent='Zatím není uložena žádná procházka.';
     return;
   }
   if(saved.version!==1||![saved.x,saved.s,saved.yaw,saved.pitch].every(Number.isFinite)||
      !validIndex(saved.id)||(saved.waypoint!==null&&!validIndex(saved.waypoint))||
      typeof saved.eco!=='boolean'||!safe(saved.x,saved.s,saved.deck)){
     status.textContent='Uložená poloha není pro tuto mapu platná.';
     return;
   }
   jump(saved.id);
   flight=0;x=saved.x;s=saved.s;yaw=saved.yaw;pitch=clamp(saved.pitch,-1.47,1.3);
   deck=saved.deck??null;waypoint=saved.waypoint;
   destination.value=waypoint===null?'':String(waypoint);
   setQuality(saved.eco);
   paintMap();
   updateTrip();
   status.textContent='Procházka načtena.';
 }
 function cast(){
   anchor=[x,height(x,s),s];
   gl.bindFramebuffer(gl.FRAMEBUFFER,target);
   gl.viewport(0,0,shadowSize,shadowSize);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);
   gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(eco?1.32:1.98,3);
   gl.useProgram(depth);gl.uniform3fv(u(depth,'anchor'),anchor);
   for(const [a,,b,radius,start,count]of spec.tiles)if(Math.hypot(x-a,s-b)<132+radius)gl.drawArrays(gl.TRIANGLES,start,count);
   gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 }
 function draw(){
   if(Math.hypot(x-anchor[0],s-anchor[2])>39)cast();
   const ratio=eco?Math.min(.85,devicePixelRatio,840/innerWidth,540/innerHeight):
       Math.min(1.45,devicePixelRatio,1390/innerWidth,990/innerHeight);
   let w=Math.max(2,Math.round(innerWidth*ratio)),h=Math.max(2,Math.round(innerHeight*ratio));
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   gl.viewport(0,0,w,h);gl.clear(gl.DEPTH_BUFFER_BIT);
   gl.disable(gl.DEPTH_TEST);gl.useProgram(sky);gl.uniform1f(u(sky,'tilt'),pitch);
   gl.drawArrays(gl.TRIANGLES,0,3);
   gl.enable(gl.DEPTH_TEST);gl.useProgram(view);
   const sin=Math.sin(yaw),cos=Math.cos(yaw),cp=Math.cos(pitch);
   const f=[sin*cp,Math.sin(pitch),-cos*cp],r=[cos,0,sin],alt=(deck??height(x,s))+1.72+flight;
   const vUp=cross(r,f);
   for(let [name,v]of Object.entries({eye:[x,alt,s],forward:f,right:r,up:vUp,anchor}))gl.uniform3fv(u(view,name),v);
   const lens=w/h>1?1.54:1.04,lensX=lens*h/w,span=flight?(eco?180:250):(eco?98:152);
   gl.uniform2f(u(view,'projection'),lensX,lens);gl.uniform1f(u(view,'span'),span);
   gl.uniform1i(u(view,'eco'),Number(eco));
   // Sphere vs. the four side planes. Include tiles which intersect a plane at any angle.
   const normX=Math.hypot(lensX,1),normY=Math.hypot(lens,1);
   for(const [a,mid,b,radius,start,count]of spec.tiles){
      let dx=a-x,dy=mid-alt,ds=b-s;
      if(Math.hypot(dx,dy,ds)>span+radius)continue;
      const dot=v=>dx*v[0]+dy*v[1]+ds*v[2],d=dot(f);
      if(d+radius<.09 || Math.abs(dot(r))*lensX>d+radius*normX || Math.abs(dot(vUp))*lens>d+radius*normY)continue;
      gl.drawArrays(gl.TRIANGLES,start,count);
   }
   $('needle').style.transform='rotate('+(-yaw)+'rad)';
   $('status').textContent=(flight?'Nadhled · '+Math.round(flight)+' m':(deck===null?'Terén · ':'Lávka · ')+Math.round((deck??height(x,s))+425)+' m n. m.');
   $('mode').textContent=flight?'Na zem':'Nadhled';
   $('mode').setAttribute('aria-pressed',String(!!flight));
   updateTrip();
   dirty=false;
 }

 const clear=(a,b)=>a>641&&a<1045&&b>north+12&&b<1204&&heights[cell(a,b)]>-30000&&!obstacle(a,b);
 // Separate height layer for the bridge. Do not snap walkers underneath to the deck.
 let deck=null;
 function upper(a,b,from,enter=false){
   let best=Infinity,result=null;
   for(const [p,q,r] of spec.photo||[]){
     const dx=q[0]-p[0],ds=q[1]-p[1],u=a-p[0],v=b-p[1];
     const t=clamp((dx*u+ds*v)/(dx*dx+ds*ds),0,1);
     if(enter&&(p[2]<=q[2]||t<.84||t>=1))continue;
     const dist=Math.hypot(u-dx*t,v-ds*t),z=p[2]+(q[2]-p[2])*t;
     const dz=Math.abs(z-from);
     if(dist>r||dz>(enter?.31:.21))continue;
     if(dist+dz*.15<best){best=dist+dz*.15;result=z}
   }
   return result;
 }
 function safe(a,b,z){
   if(z==null)return clear(a,b);
   const p=Number.isFinite(z)?upper(a,b,z):null;
   return p!==null&&Math.abs(z-p)<.015;
 }
 function step(a,b){
   if(!flight){
     const h=height(a,b);
     if(deck!==null){
       const z=upper(a,b,deck);
       if(z===null&&(Math.abs(h-deck)>.32||!clear(a,b)))return false;
       deck=z;
     }else{
       if(!clear(a,b))return false;
       if(spec.photo)deck=upper(a,b,h,true);
     }
   }
   x=a;s=b;return true;
 }
 function jump(i){
   id=(i+places.length)%places.length;
   let [name,a,b,c,d,tilt]=places[id];x=a;s=b;flight=places[id][7]??0;yaw=Math.atan2(c-a,b-d);pitch=tilt;
   deck=places[id][6]??null;
   if(!safe(x,s,deck))throw Error('Chybné umístění výchozího bodu – '+name);
   $('place').value=id;
   $('count').textContent='MÍSTO '+String(id+1).padStart(2,'0')+' / '+places.length;
   dirty=true
 }
 function fly(){
   if(!flight){deck=null;flight=35;pitch=-.78}
   else if(!clear(x,s)){message('Přesuň se nad volné prostranství.');return}
   else{flight=0;pitch=.03}
   dirty=true;
 }
 places.forEach(([name,a,b],i)=>{
    if(!safe(a,b,places[i][6]))throw Error('Pohled uvnitř překážky – '+name);
    $('place').add(new Option(name,i))
 });
 $('place').onchange=e=>jump(Number(e.target.value));
 // Some touch browsers suppress a compatibility click immediately after a pan.
 // Respond to a short release as well, without toggling twice on a synthetic click.
 function button(name,action){
   const el=$(name);
   let start=null,last=-1000;
   el.onpointerdown=e=>{
     if(e.pointerType==='touch')start=[e.pointerId,e.clientX,e.clientY];
   };
   el.onpointercancel=()=>{start=null};
   el.onpointerup=e=>{
     if(!start||start[0]!==e.pointerId)return;
     let d=Math.hypot(start[1]-e.clientX,start[2]-e.clientY);start=null;
     last=performance.now();if(d<14)action()
   };
   el.onclick=e=>{if(e.detail===0||performance.now()-last>600)action()};
 }
 button('prev',()=>jump(id-1));button('next',()=>jump(id+1));
 button('home',()=>jump(id));button('info',()=>{reset();$('help').showModal()});
 button('compass',()=>{yaw=0;dirty=true});button('mode',fly);
 function setQuality(enabled){
    if(eco===enabled)return;
    eco=enabled;
    $('quality').setAttribute('aria-pressed',String(eco));
    resizeShadow();anchor=[-1,0,-1];dirty=true;
 }
 button('quality',()=>{
   setQuality(!eco);
   message(eco?'Úsporný režim zapnutý':'Plná kvalita');
 });
 button('map-open',showMap);
 $('save').onclick=saveWalk;
 $('load').onclick=loadWalk;
 destination.add(new Option('Bez cíle',''));
 places.forEach(([name],i)=>destination.add(new Option(name,i)));
 function selectWaypoint(value){
   waypoint=value;
   destination.value=value===null?'':String(value);
   paintMap();
   updateTrip();
 }
 destination.onchange=()=>selectWaypoint(destination.value===''?null:Number(destination.value));
 $('map-view').onclick=event=>{
   const rect=event.currentTarget.getBoundingClientRect();
   const a=630+(event.clientX-rect.left)*event.currentTarget.width/rect.width;
   const b=north+(event.clientY-rect.top)*event.currentTarget.height/rect.height;
   let nearest=null,radius=12;
   places.forEach(([,east,south],index)=>{
     const distance=Math.hypot(east-a,south-b);
     if(distance>=radius)return;
     nearest=index;
     radius=distance;
   });
   if(nearest!==null)selectWaypoint(nearest);
 };
 mapDialog.addEventListener('close',reset);
 const touches=new Map();
 function distance(){
   let [a,b]=touches.values();
   return Math.hypot(a.x-b.x,a.y-b.y)
 }
 canvas.onpointerdown=e=>{
    canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(document.activeElement instanceof HTMLElement)document.activeElement.blur()
 };
 canvas.onpointermove=e=>{
   let t=touches.get(e.pointerId);if(!t)return;
   let a=e.clientX,b=e.clientY;
   if(touches.size===2&&flight){
      const old=distance();t.x=a;t.y=b;flight=clamp(flight+(.16*(old-distance())),8,88)
   }else{
      yaw-=(a-t.x)*.0046;pitch=clamp(pitch+(b-t.y)*.0046,-1.47,1.3);t.x=a;t.y=b;
   }
   dirty=true
 };
 canvas.onpointercancel=canvas.onlostpointercapture=canvas.onpointerup=e=>touches.delete(e.pointerId);
 canvas.onwheel=e=>{if(flight){flight=clamp(flight+e.deltaY*.052,8,88);dirty=true}e.preventDefault()};
 const pad=$('pad');
 function joystick(e){
    if(!hold)return;
    const rect=pad.getBoundingClientRect(),a=e.clientX-rect.x-rect.width/2,b=e.clientY-rect.y-rect.height/2;
    const m=Math.max(32,Math.hypot(a,b));sticks=[a/m,-b/m];
    $('stick').style.transform='translate('+a/m*32+'px,'+b/m*32+'px)';
 }
 pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);hold=true;joystick(e)};
 pad.onpointermove=joystick;
 function reset(){keys.clear();hold=false;sticks=[0,0];touches.clear();$('stick').style.transform=''}
 pad.onpointerup=pad.onlostpointercapture=pad.onpointercancel=reset;
 window.onblur=reset;window.onresize=()=>{dirty=true};
 window.onkeydown=e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||$('help').open)return;
    if(e.code==='KeyM'&&!e.repeat){
      if(mapDialog.open)mapDialog.close();
      else showMap();
      return;
    }
    if(mapDialog.open)return;
    if(e.target.tagName==='SELECT'&&e.key.startsWith('Arrow'))return;
    if(e.code==='KeyR'){jump(id);return}
    if(e.code==='KeyF'&&!e.repeat){fly();return}
    if(e.code.startsWith('Arrow'))e.preventDefault();
    keys.add(e.code)
 };
 window.onkeyup=e=>keys.delete(e.code);
 function frame(now){
   let dt=clamp((now-time)/1000,0,.098);time=now;
   requestAnimationFrame(frame);
   if(mapDialog.open||$('help').open)return;
   const hit=(...codes)=>Number(codes.some(c=>keys.has(c)));
   const a=hit('KeyW','ArrowUp')-hit('KeyS','ArrowDown')+sticks[1];
   const b=hit('KeyD','ArrowRight')-hit('KeyA','ArrowLeft')+sticks[0];
   const rate=(flight?14:2.55)*(hit('ShiftLeft','ShiftRight')?2.45:1)*dt/Math.max(1,Math.hypot(a,b));
   let lift=hit('KeyE')-hit('KeyQ');
   if(flight&&lift){flight=clamp(flight+lift*dt*24,8,88);dirty=true}
   if(a||b){
     let dx=(a*Math.sin(yaw)+b*Math.cos(yaw))*rate,ds=(-a*Math.cos(yaw)+b*Math.sin(yaw))*rate;
     let steps=flight?1:Math.max(1,Math.ceil(Math.hypot(dx,ds)*mask.per_m*1.1));
     for(let j=0;j<steps;j++){
       let nx=clamp(x+dx/steps,641.1,1044.9),ns=clamp(s+ds/steps,north+12.1,1203.9);
       step(nx,s);
       step(x,ns);
     }
     dirty=true;
   }
   if(dirty)draw();
 }
 jump(0);draw();
 if(gl.getError()!==gl.NO_ERROR)throw Error('Grafický ovladač nepřijal model.');
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();$('loader').style.display='grid';$('loader').textContent='Prohlížeč uvolnil grafickou paměť. Obnov stránku.'});
 $('loader').style.display='none';requestAnimationFrame(frame)
}
start().catch(e=>{console.error(e);$('loader').textContent=e.message||String(e)});
