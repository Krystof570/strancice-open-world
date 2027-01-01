const tileRetries=new Map()
function stream(span){
 const wanted=[]
 frontToBack(x,s)
 const now=performance.now()
 const forwardX=Math.sin(yaw), forwardZ=-Math.cos(yaw)
 for(const [a,,b,r,key] of tiles){
   const dx=a-x,dz=b-s,distance=Math.hypot(dx,dz)-r
   const mesh=resident.get(key)
   if(distance>span+44){
     if(mesh){if(mesh.obj)dispose(mesh);resident.delete(key)}
     tileRetries.delete(key)
     continue
   }
   if(distance>span+10||mesh?.loading||(tileRetries.get(key)?.after??0)>now)continue
   const low=distance>[7,15,42,70,115][profile]+(mesh?.low===false?6:0)
   if(!mesh||mesh.low!==low){
     const priority=distance-(distance>36?Math.max(0,Math.min(14,(dx*forwardX+dz*forwardZ)*.10)):0)
     wanted.push({priority,key,mesh,low})
   }
 }
 wanted.sort((a,b)=>a.priority-b.priority)
 for(const {key,mesh,low} of wanted.slice(0,Math.max(0,4-pending))){
   pending++
   const ticket={...mesh,loading:true}
   resident.set(key,ticket)
   unzip(spec.chunks[key][+low]).then(data=>{
     if(gl.isContextLost()||resident.get(key)!==ticket)return
     if(data.byteLength!==spec.batches[key][+low][0]+spec.batches[key][+low][1]*spec.batches[key][+low][2])
       throw Error('Neplatná velikost sektoru')
     const replacement=indexed(data,key,low)
     if(mesh?.obj)dispose(mesh)
     resident.set(key,{...replacement,low})
     tileRetries.delete(key)
     revision++
   }).catch(error=>{
     if(resident.get(key)!==ticket||gl.isContextLost())return
     const attempts=(tileRetries.get(key)?.attempts??0)+1
     tileRetries.set(key,{attempts,after:performance.now()+Math.min(30000,500*2**attempts)})
     if(mesh)resident.set(key,mesh)
     else resident.delete(key)
     if(attempts===1)message('Část mapy se nepodařilo načíst. Hra zkusí sektor načíst znovu.')
     console.warn('Sektor',key,error)
   }).finally(()=>{pending--;dirty=true})
 }
}
