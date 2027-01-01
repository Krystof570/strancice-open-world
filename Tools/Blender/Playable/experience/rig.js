/* Reusable local meshes and one interleaved matrix per instance.
   Local axes are u forward, h up, v toward the right. */
const rigCache=new Map(),rigStream=gl.createBuffer()
let rigBytes=0
function rigMesh(key,make){
 if(!rigCache.has(key)){
  const m=builder()
  make(m)
  rigCache.set(key,m.upload())
 }
 return rigCache.get(key)
}
function rigAxes(heading,pitch=0,roll=0){
 const sin=Math.sin(heading),cos=Math.cos(heading)
 const long=[sin,0,-cos],side=[cos,0,sin]
 return [[long[0],pitch,long[2]],[-pitch*long[0]-roll*side[0],1,-pitch*long[2]-roll*side[2]],[side[0],roll,side[2]]]
}
const rigAt=(origin,axes,u,h,v)=>origin.map((n,k)=>n+axes[0][k]*u+axes[1][k]*h+axes[2][k]*v)
function rigPose(origin,axes,color=0){return [...origin,color,...axes[0],0,...axes[1],0,...axes[2],0]}
function rigDraw(mesh,poses,shader=view){
 if(!mesh.count||!poses.length)return
 const data=new Float32Array(poses.length*16)
 for(let i=0;i<poses.length;i++)data.set(poses[i],i*16)
 gl.uniform1i(u(shader,'rigged'),1)
 gl.bindBuffer(gl.ARRAY_BUFFER,mesh.obj)
 gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0)
 gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,16,12)
 gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
 gl.bindBuffer(gl.ARRAY_BUFFER,rigStream)
 if(data.byteLength>rigBytes){
   rigBytes=Math.max(data.byteLength,rigBytes*2,512)
   gl.bufferData(gl.ARRAY_BUFFER,rigBytes,gl.DYNAMIC_DRAW)
 }
 gl.bufferSubData(gl.ARRAY_BUFFER,0,data)
 for(let i=2;i<=5;i++){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,64,(i-2)*16);gl.vertexAttribDivisor(i,1)
 }
 gl.drawArraysInstanced(gl.TRIANGLES,0,mesh.count,poses.length)
 for(let i=2;i<=5;i++){
  gl.vertexAttribDivisor(i,0);gl.disableVertexAttribArray(i);gl.vertexAttrib4f(i,0,0,0,0)
 }
 gl.uniform1i(u(shader,'rigged'),0)
}
function ringSurface(m,rings,color,kind=0){
 for(let i=1;i<rings.length;i++)for(let j=0;j<rings[i].length;j++){
  const k=(j+1)%rings[i].length
  m.quad(rings[i-1][j],rings[i][j],rings[i][k],rings[i-1][k],color,kind)
 }
}
function capRing(m,ring,color,kind=0,flip=false){
 for(let j=2;j<ring.length;j++){
  if(flip)m.tri(ring[0],ring[j],ring[j-1],color,kind)
  else m.tri(ring[0],ring[j-1],ring[j],color,kind)
 }
}
function ovalRings(m,sections,color,kind=0,n=12){
 const rings=sections.map(([y,x,z,rx,rz])=>Array.from({length:n},(_,j)=>{
  const t=j*Math.PI*2/n
  return [x+rx*Math.cos(t),y,z+rz*Math.sin(t)]
 }))
 ringSurface(m,rings,color,kind);capRing(m,rings[0],color,kind);capRing(m,rings.at(-1),color,kind,true)
}
function lensLabel(m,value,u,y,v,w,h,place,color=0xe6eac9){
 const c=document.createElement('canvas'),ctx=c.getContext('2d')
 c.height=12;c.width=Math.ceil(12*w/h)
 ctx.font='bold 10px sans-serif';ctx.textAlign='center'
 ctx.fillText(value,c.width/2,10,c.width-3)
 const {data}=ctx.getImageData(0,0,c.width,c.height)
 const pt=(i,j)=>place(u,y+(0.5-j/c.height)*h,v+(i/c.width-.5)*w)
 for(let j=0;j<c.height;j++)for(let i=0;i<c.width;){
  const first=i
  while(i<c.width&&data[(j*c.width+i)*4+3]>100)i++
  if(i>first)m.quad(pt(first,j),pt(i,j),pt(i,j+1),pt(first,j+1),color,62)
  else i++
 }
}
function withPanes(draw){
 gl.enable(gl.BLEND);gl.blendColor(0,0,0,.26)
 gl.blendFuncSeparate(gl.CONSTANT_ALPHA,gl.ONE_MINUS_CONSTANT_ALPHA,gl.ZERO,gl.ONE)
 gl.depthMask(false)
 draw()
 gl.depthMask(true);gl.disable(gl.BLEND)
}
function rigBeam(m,a,b,width,depth,ink,kind=0){
 const dx=b[0]-a[0],dz=b[1]-a[1],dy=b[2]-a[2]
 const flat=Math.hypot(dx,dz),length=Math.hypot(flat,dy)
 if(length<.00001)return
 const right=flat>.00001?[-dz/flat,0,dx/flat]:[1,0,0]
 const up=[dy*right[2]/length,(dz*right[0]-dx*right[2])/length,-dy*right[0]/length]
 const ends=[a,b].map(([x,z,y])=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>
  [x,y,z].map((v,k)=>v+i*right[k]*width*.5+j*up[k]*depth*.5)))
 m.quad(...ends[0],ink,kind);m.quad(...ends[1],ink,kind)
 for(let i=0;i<4;i++){const j=(i+1)%4;m.quad(ends[0][i],ends[0][j],ends[1][j],ends[1][i],ink,kind)}
}
