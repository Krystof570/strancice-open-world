// Shared cube, twelve floats per sloped panel, post, sleeper or fastening.
let unitCube
function displayModules(mesh){
 if(!mesh.modules)return
 if(!unitCube){
  const m=builder()
  m.box(0,0,0,1,1,1,0xffffff)
  unitCube=m.upload()
 }
 gl.bindBuffer(gl.ARRAY_BUFFER,unitCube.obj)
 gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0)
 gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,16,12)
 gl.bindBuffer(gl.ARRAY_BUFFER,mesh.modules)
 for(const i of [2,3,4]){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,48,16*(i-2));gl.vertexAttribDivisor(i,1)
 }
 gl.drawArraysInstanced(gl.TRIANGLES,0,36,mesh.n)
 for(const i of [2,3,4]){gl.disableVertexAttribArray(i);gl.vertexAttribDivisor(i,0);gl.vertexAttrib4f(i,0,0,0,0)}
}
