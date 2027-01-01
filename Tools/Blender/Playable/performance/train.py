"""Submit only the material group of a coach that the active pass draws."""
def apply(p):
    p.replace("gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(await unzip(unit.raw)),gl.STATIC_DRAW)",
              p.read('train-index.js'))
    p.replace(" const glassQueue=[]", " const glassQueue=[]\n let drawingGlass=false")
    p.replace("  if(seatCar<0)gl.drawArrays(gl.TRIANGLES,offset,count)", """  const ranges=coachRanges.get(mesh)
  if(ranges){
   const [first,indices]=ranges[Number(drawingGlass)]
   if(indices){
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,coachElements);
    gl.drawElements(gl.TRIANGLES,indices,gl.UNSIGNED_INT,4*first)
   }
  }else if(seatCar<0)gl.drawArrays(gl.TRIANGLES,offset,count)""")
    p.replace("  gl.uniform1i(loc('glassPass'),1);", "  drawingGlass=true;gl.uniform1i(loc('glassPass'),1);")
