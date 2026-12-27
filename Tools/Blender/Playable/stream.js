const models=spec.models,tiles=spec.tiles
const resident=new Map(),moving=gl.createBuffer()
let pending=0,revision=0,shadowRev=-1,lastShadow=0,profile=1
const ranges=[56,78,112,154],widths=[640,840,1152,1580]
function buffer(bytes){
 const obj=gl.createBuffer()
 gl.bindBuffer(gl.ARRAY_BUFFER,obj)
 gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW)
 return {obj,count:bytes.byteLength/10}
}
function bind(mesh){
 gl.bindBuffer(gl.ARRAY_BUFFER,mesh.obj)
 gl.vertexAttribPointer(0,3,gl.UNSIGNED_SHORT,false,10,0)
 gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,10,6)
 gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
}
function renderTile(key){
 const mesh=resident.get(key)
 if(mesh?.obj){bind(mesh);gl.drawArrays(gl.TRIANGLES,0,mesh.count)}
}
function stream(span){
 const wanted=[]
 for(const [a,,b,r,key] of tiles){
   const distance=Math.hypot(a-x,b-s)-r
   const mesh=resident.get(key)
   if(distance>span+28){
     if(mesh?.obj){gl.deleteBuffer(mesh.obj);resident.delete(key)}
     continue
   }
   if(distance>span+10||mesh?.loading)continue
   const low=distance>[12,22,42,70][profile]+(mesh?.low===false?6:0)
   if(!mesh||mesh.low!==low)wanted.push({distance,key,mesh,low})
 }
 for(const {key,mesh,low} of wanted.sort((a,b)=>a.distance-b.distance).slice(0,Math.max(0,4-pending))){
   pending++
   resident.set(key,{...mesh,loading:true})
   unzip(spec.chunks[key][+low]).then(data=>{
     if(mesh?.obj)gl.deleteBuffer(mesh.obj)
     resident.set(key,{...buffer(data),low})
     revision++
   }).catch(()=>{resident.delete(key);message('Chyba načítání mapy')}).finally(()=>{pending--;dirty=true})
 }
}
const carMesh=buffer(await unzip(models.car)),personMesh=buffer(await unzip(models.person))
function instances(mesh,actors){
 if(!actors.length)return
 bind(mesh)
 gl.bindBuffer(gl.ARRAY_BUFFER,moving)
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(actors.flat()),gl.DYNAMIC_DRAW)
 for(const i of [2,3]){
   gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,32,(i-2)*16);gl.vertexAttribDivisor(i,1)
 }
 gl.drawArraysInstanced(gl.TRIANGLES,0,mesh.count,actors.length)
 for(const i of [2,3]){gl.disableVertexAttribArray(i);gl.vertexAttribDivisor(i,0);gl.vertexAttrib4f(i,0,0,0,0)}
}
gl.vertexAttrib4f(3,0,0,0,0)
