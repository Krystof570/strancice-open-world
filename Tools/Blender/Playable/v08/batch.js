function indexed(data,key,low){
 const [offset,stride,count,parts]=spec.batches[key][+low]
 const obj=gl.createBuffer(),elements=gl.createBuffer()
 gl.bindBuffer(gl.ARRAY_BUFFER,obj)
 gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(data,0,offset),gl.STATIC_DRAW)
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,elements)
 gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint8Array(data,offset),gl.STATIC_DRAW)
 return {obj,elements,parts,stride,count,bytes:data.byteLength,type:stride===2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT}
}
function dispose(mesh){
 const obj=mesh.obj
 gl.deleteBuffer(obj)
 gl.deleteBuffer(mesh.elements)
}
function renderTile(key,visible){
 const mesh=resident.get(key)
 if(!mesh?.elements)return
 bind(mesh)
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,mesh.elements)
 if(!visible||mesh.parts.length<2){
  gl.drawElements(gl.TRIANGLES,mesh.count,mesh.type,0)
  return
 }
 let begin=-1,n=0
 function flush(){
  if(n)gl.drawElements(gl.TRIANGLES,n,mesh.type,begin*mesh.stride)
  begin=-1;n=0
 }
 for(const [a,h,b,r,first,count] of mesh.parts){
  if(!visible(a,h,b,r)){flush();continue}
  if(begin<0)begin=first
  n+=count
 }
 flush()
}
