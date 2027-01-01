const coachRanges=new Map()
const coachElements=gl.createBuffer()
{
 const packed=new Uint8Array(await unzip(unit.raw))
 gl.bufferData(gl.ARRAY_BUFFER,packed,gl.STATIC_DRAW)
 const indices=[]
 for(const key of ['body0','body1','body2']){
  const [offset,length]=unit.ranges[key]
  const end=offset+length
  if(length%3||end*10>packed.length)throw Error('Chybné rozmezí modelu vozu.')
  const ranges=[]
  for(const windowPass of [false,true]){
   const first=indices.length
   for(let v=offset;v<end;v+=3){
    // WebGL flat interpolation takes the provoking vertex (the last vertex).
    const glass=packed[(v+2)*10+9]===1
    if(glass===windowPass)indices.push(v,v+1,v+2)
   }
   ranges.push([first,indices.length-first])
  }
  coachRanges.set(key,ranges)
 }
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,coachElements)
 gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(indices),gl.STATIC_DRAW)
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,null)
}
