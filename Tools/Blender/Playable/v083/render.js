const gpu=gl.createBuffer()
gl.bindBuffer(gl.ARRAY_BUFFER,gpu)
gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(await unzip(unit.raw)),gl.STATIC_DRAW)
const cars=[0,1,2].map(i=>({far:limited(i),badge:badges(i)}))
let rowMesh
const rowBuffers=seats.map((rows,i)=>{
 const buffer=gl.createBuffer()
 gl.bindBuffer(gl.ARRAY_BUFFER,buffer)
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(rows.flatMap(([u,l])=>[u,l?2.54:.55,Math.sign(u),i===0&&l?1:0])),gl.STATIC_DRAW)
 return buffer
})
const shader=program(`
 layout(location=0) in vec3 point;
 layout(location=1) in vec4 tint;
 layout(location=2) in vec4 shift;
 layout(location=3) in vec4 move;
 layout(location=4) in vec4 row;
 uniform vec3 eye,forward,right,up;
 uniform vec2 projection;
 uniform float scale;
 uniform float wheel;
 uniform vec3 hinge;
 uniform float skin;
 out vec3 rgb,world,local;
 flat out float kind;
 void main(){
  vec3 q=point*scale;
  if(row.z!=0.)q.xy=vec2(q.x*row.z+row.x,q.y+row.y);
  if(tint.w==4.){
   vec2 offset=vec2(sign(q.x)*1.31,0.454);
   float w=wheel;
   q.xy=offset+mat2(cos(w),-sin(w),sin(w),cos(w))*(q.xy-offset);
  }
  q.x+=move.y;q.z+=move.z;
  local=q;
  float c=cos(shift.w),s=sin(shift.w);
  world=shift.xyz+vec3(c*q.x-s*q.z,q.y+move.x*q.x,s*q.x+c*q.z);
  if(skin==2.)world+=hinge*clamp(q.x*2.5,-.5,.5);
  vec3 ray=world-eye;
  float d=dot(ray,forward);
  gl_Position=vec4(vec2(dot(ray,right),dot(ray,up))*projection,1.00066*d-.192,d);
  rgb=tint.rgb/255.;kind=tint.a;
  if(row.w>.5&&tint.r==31.)rgb=vec3(.48,.22,.22);
 }`,`
 in vec3 rgb,world,local;
 flat in float kind;
 uniform vec3 eye;
 uniform float span,skin,lit,cab;
 uniform vec2 doors;
 out vec4 pixel;
 void main(){
  vec3 normal=normalize(cross(dFdx(world),dFdy(world)));
  vec3 delta=eye-world;
  float d=length(delta);
  bool glass=kind==1.;
  float y=local.y,z=abs(local.z),x=abs(local.x);
  if(skin>0.){
   if(skin==1.){
    bool door=min(abs(local.x-doors.x),abs(local.x-doors.y))<.72;
    if(local.z<-.9&&door&&y>.52&&y<2.48)discard;
    if(z<1.285&&y>.54&&y<4.2&&x<11.38)discard;
    if(z<.51&&y>1.24&&y<3.36&&x>11.36&&local.x*cab<.1)discard;
    if(z<1.04&&y>2.42&&y<3.28&&local.x*cab>11.35&&!glass)discard;
    if(!glass&&z>1.29&&!door&&x<7.12&&((y>1.29&&y<2.05)||(y>3.1&&y<3.83))&&fract(local.x*.52+.48)>.09)discard;
   }else if(z<.51&&y>1.24&&y<3.36)discard;
  }
  float light=.76+.29*max(0.,dot(normal,normalize(vec3(-.54,.93,-.33))))+.08*normal.y;
  vec3 col=rgb*light;
  if(kind==6.)col=rgb;
  if(kind==2.)col=lit>0.?vec3(1.,.98,.77):vec3(.31,.33,.32);
  if(kind==3.)col=lit<0.?vec3(1.,.08,.025):vec3(.36,.09,.07);
  if(glass)col=mix(vec3(.18,.34,.44),vec3(.65,.78,.85),pow(1.-abs(dot(normal,normalize(delta))),2.));
  pixel=vec4(mix(col,vec3(.76,.83,.85),smoothstep(.69*span,span+22.,d)),glass?.42:1.);
 }`)
let gateMesh,gateState
function barrier(){
 const state=Math.round(arms*60)+'/'+(warning?Math.floor(elapsed*3)%2:2)
 if(state!==gateState){
  gateState=state
  const m=builder()
  for(const side of [-1,1]){
   const X=side<0?1267.94:1275.84,Z=881+side*8.6,Y=height(X,Z)+1.15
   const a=ease(arms)*1.565,c=Math.cos(a),q=Math.sin(a)
   const p=(u,v,k)=>[X-side*(u*q+v*c),Y+u*c-v*q,Z+k]
   for(let j=0;j<16;j++){
    const u=j*.47,v=u+.476,col=j%2?0xf9eed5:0xb53128
    for(const k of [-.074,.074]){
     m.quad(p(u,k,k),p(v,k,k),p(v,-k,k),p(u,-k,k),col)
     m.quad(p(u,k,k),p(v,k,k),p(v,k,-k),p(u,k,-k),col)
    }
   }
   if(warning)m.box(X+side*.61+(Math.floor(elapsed*3)%2?-.178:.178),Y+.95,Z,.214,.199,.266,0xff2914)
  }
  gateMesh=m.upload(gateMesh)
 }
 display(gateMesh)
}
function draw(eye,f,r,up,lx,ly,span){
 if(Math.hypot(x-1273,s-881)<span+12)barrier()
 if(Math.hypot(x-poses[1][0],s-poses[1][2])>span+46)return
 gl.useProgram(shader)
 const loc=k=>u(shader,k)
 for(const [name,v] of Object.entries({eye,forward:f,right:r,up}))gl.uniform3fv(loc(name),v)
 gl.uniform2f(loc('projection'),lx,ly)
 gl.uniform1f(loc('span'),span)
 gl.uniform1f(loc('wheel'),t/.454)
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
 for(const a of [2,3])gl.disableVertexAttribArray(a)
 gl.vertexAttrib4f(4,0,0,0,0)
 function issue(mesh,p,skin=0,dx=0,dz=0,seatCar=-1){
  const packed=typeof mesh==='string'
  const [offset,count]=packed?unit.ranges[mesh]:[0,mesh.count]
  gl.bindBuffer(gl.ARRAY_BUFFER,packed?gpu:mesh.obj)
  gl.vertexAttribPointer(0,3,packed?gl.SHORT:gl.FLOAT,false,packed?10:16,0)
  gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,packed?10:16,packed?6:12)
  gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
  gl.vertexAttrib4f(2,p[0],p[1],p[2],p[3])
  gl.vertexAttrib4f(3,p[4],dx,dz,0)
  gl.uniform1f(loc('skin'),skin)
  gl.uniform1f(loc('scale'),packed?.0005:1)
  if(seatCar<0)gl.drawArrays(gl.TRIANGLES,offset,count)
  else{
   gl.bindBuffer(gl.ARRAY_BUFFER,rowBuffers[seatCar])
   gl.enableVertexAttribArray(4);gl.vertexAttribPointer(4,4,gl.FLOAT,false,16,0)
   gl.vertexAttribDivisor(4,1)
   gl.drawArraysInstanced(gl.TRIANGLES,0,count,seats[seatCar].length)
   gl.disableVertexAttribArray(4);gl.vertexAttribDivisor(4,0);gl.vertexAttrib4f(4,0,0,0,0)
  }
 }
 for(let i=0;i<3;i++){
  const p=poses[i],d=Math.hypot(x-p[0],s-p[2])
  if(d>span+16)continue
  if((p[0]-eye[0])*f[0]+(p[1]+2.4-eye[1])*f[1]+(p[2]-eye[2])*f[2]<-14)continue
  const c=cars[i]
  if(d>(profile<2?48:132)){issue(c.far,p);continue}
  const lit=1-i
  gl.uniform1f(loc('lit'),lit*dir)
  gl.uniform1f(loc('cab'),lit)
  gl.uniform2fv(loc('doors'),unit.doors[i])
  if(d<(profile<2?17:30)||rider&&d<42){
   if(!c.inner)c.inner=makeCoach(i)
   issue(c.inner,p)
   if(!rowMesh)rowMesh=makeRow()
   issue(rowMesh,p,0,0,0,i)
  }
  for(const j of [0,1]){
   const dist=[15.78,34.78,-9.5,9.5,-15.78,-34.78][i*2+j]
   issue('bogie'+(2*i+j),pose(t+dist,1.24))
  }
  issue('body'+i,p,1)
  issue(c.badge,p)
  for(const j of [1,2])issue('leaf'+i+j,p,0,(j===1?-1:1)*(i===2?-1:1)*open*.78,-open*.096)
 }
 for(let j=0;j<2;j++){
  const link=coupling(j)
  gl.uniform3fv(loc('hinge'),link.delta)
  issue('joint'+j,link.pose,2)
 }
 gl.disable(gl.BLEND)
 gl.vertexAttrib4f(2,0,0,0,0);gl.vertexAttrib4f(3,0,0,0,0)
 gl.useProgram(view)
}
