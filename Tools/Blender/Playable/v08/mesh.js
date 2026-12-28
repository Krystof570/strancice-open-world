// A vertex uses absolute metric coordinates. A negative motion flag selects
// this format without changing the existing packed terrain/actor formats.
function builder(){
 const a=[]
 function vertex(p,c,k){a.push(...p,(c>>16)&255,(c>>8)&255,c&255,k)}
 function tri(p,q,r,c,k=0){vertex(p,c,k);vertex(q,c,k);vertex(r,c,k)}
 function quad(p,q,r,t,c,k=0){tri(p,q,r,c,k);tri(p,r,t,c,k)}
 function box(x,y,z,w,h,d,c,rot=0,k=0){
  const co=Math.cos(rot),si=Math.sin(rot),pt=(i,j,l)=>[x+i*w*co/2-l*d*si/2,y+j*h/2,z+i*w*si/2+l*d*co/2]
  const bottom=[pt(-1,-1,-1),pt(1,-1,-1),pt(1,-1,1),pt(-1,-1,1)]
  const top=bottom.map(([x,y,z])=>[x,y+h,z])
  quad(...bottom,c,k);quad(...top.reverse(),c,k);top.reverse()
  for(let i=0;i<4;i++){const j=(i+1)%4;quad(bottom[i],top[i],top[j],bottom[j],c,k)}
 }
 function beam(a,b,w,h,c,k=0){
  const dx=b[0]-a[0],dz=b[1]-a[1]
  box((a[0]+b[0])/2,(a[2]+b[2])/2,(a[1]+b[1])/2,Math.hypot(dx,dz),h,w,c,Math.atan2(dz,dx),k)
 }
 function upload(reuse){
  const obj=reuse?.obj||gl.createBuffer()
  gl.bindBuffer(gl.ARRAY_BUFFER,obj)
  const data=new Uint8Array(a.length/7*16),xyz=new Float32Array(data.buffer)
  for(let i=0,j=0;i<a.length;i+=7,j+=4){
   xyz[j]=a[i];xyz[j+1]=a[i+1];xyz[j+2]=a[i+2]
   const k=j*4+12
   data[k]=a[i+3];data[k+1]=a[i+4];data[k+2]=a[i+5];data[k+3]=a[i+6]
  }
  gl.bufferData(gl.ARRAY_BUFFER,data,reuse?gl.DYNAMIC_DRAW:gl.STATIC_DRAW)
  return {obj,count:data.length/16,bytes:data.byteLength}
 }
 return {box,beam,tri,quad,upload}
}
function display(m){
 if(!m?.count)return
 gl.bindBuffer(gl.ARRAY_BUFFER,m.obj)
 gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0)
 gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,16,12)
 gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
 gl.vertexAttrib4f(3,0,0,0,-1)
 gl.drawArrays(gl.TRIANGLES,0,m.count)
 gl.vertexAttrib4f(3,0,0,0,0)
}
